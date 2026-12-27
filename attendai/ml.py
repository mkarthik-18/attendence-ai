"""Optional local ML inference. Raw media is never stored in the database."""
import base64
import binascii
import io
import math
from functools import lru_cache
from threading import Lock

MAX_MEDIA_BYTES = 8 * 1024 * 1024
FACE_DISTANCE = 0.52
FACE_MARGIN = 0.06
VOICE_SIMILARITY = 0.75
VOICE_MARGIN = 0.05

class ModelUnavailable(RuntimeError):
    pass

def decode_media(encoded):
    if not isinstance(encoded, str) or len(encoded) > (MAX_MEDIA_BYTES * 4 // 3 + 8):
        raise ValueError("Media must be no larger than 8 MB.")
    try:
        result = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error) as exc:
        raise ValueError("Invalid uploaded media.") from exc
    if not result:
        raise ValueError("Empty media.")
    return result

@lru_cache(maxsize=1)
def _face_model():
    try:
        import face_recognition
    except ImportError as exc:
        raise ModelUnavailable("Install the optional face requirements before using photo analysis.") from exc
    return face_recognition

@lru_cache(maxsize=1)
def _voice_model():
    try:
        from resemblyzer import VoiceEncoder
    except ImportError as exc:
        raise ModelUnavailable("Install the optional voice requirements before using audio analysis.") from exc
    return VoiceEncoder(device="cpu")

_voice_lock = Lock()

def face_vectors(raw):
    import numpy as np
    from PIL import Image, ImageOps, UnidentifiedImageError
    try:
        with Image.open(io.BytesIO(raw)) as im:
            if im.width * im.height > 20_000_000:
                raise ValueError("Image exceeds 20 megapixels.")
            image = ImageOps.exif_transpose(im).convert("RGB")
            image.thumbnail((1920, 1920))
            arr = np.asarray(image)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise ValueError("Upload a valid JPEG or PNG image.") from exc
    model = _face_model()
    locations = model.face_locations(arr, model="hog")
    return [v.tolist() for v in model.face_encodings(arr, locations)]

def voice_vectors(raw):
    """Return one embedding per WAV clip; each clip must contain one speaker."""
    import numpy as np
    import wave
    try:
        with wave.open(io.BytesIO(raw), "rb") as wav:
            rate, channels, width, frames = wav.getframerate(), wav.getnchannels(), wav.getsampwidth(), wav.getnframes()
            if width != 2 or channels not in (1, 2) or not 8000 <= rate <= 48000:
                raise ValueError("Use a 16-bit PCM WAV recording (mono or stereo).")
            if not 1.5 <= frames / rate <= 30:
                raise ValueError("Record one speaker for 1.5–30 seconds.")
            signal = np.frombuffer(wav.readframes(frames), dtype="<i2").astype("float32") / 32768
    except (wave.Error, EOFError) as exc:
        raise ValueError("Upload a 16-bit PCM WAV recording.") from exc
    if channels == 2:
        signal = signal.reshape(-1, 2).mean(axis=1)
    if not signal.size or float(np.std(signal)) < 0.005:
        raise ValueError("Recording is too quiet. Please try again.")
    encoder = _voice_model()
    from resemblyzer import preprocess_wav
    cleaned = preprocess_wav(signal, source_sr=rate)
    if len(cleaned) < 8000:
        raise ValueError("Not enough speech was detected.")
    with _voice_lock:
        vector = encoder.embed_utterance(cleaned)
    return [vector.tolist()]

def vectors_for(kind, raw):
    if kind == "face":
        return face_vectors(raw)
    if kind == "voice":
        return voice_vectors(raw)
    raise ValueError("Unknown recognition mode.")

def match_vector(vector, candidates, kind):
    """Nearest enrolled identity with rejection and ambiguity margin.

    A returned score is distance (face) or cosine similarity (voice), not a
    probability. A suggestion always requires a human review.
    """
    if kind not in {"face", "voice"}:
        raise ValueError("Unknown recognition mode")
    def valid(v):
        return bool(v) and all(math.isfinite(x) for x in v)
    if not valid(vector):
        return None
    ranked = []
    for student_id, candidate in candidates.items():
        if len(candidate) != len(vector) or not valid(candidate):
            continue
        if kind == "face":
            distance = math.dist(vector, candidate)
        else:
            norm = math.sqrt(sum(x*x for x in vector) * sum(x*x for x in candidate))
            if norm <= 0:
                continue
            distance = 1 - sum(x*y for x,y in zip(vector,candidate)) / norm
        ranked.append((distance, student_id))
    ranked.sort()
    threshold = FACE_DISTANCE if kind == "face" else 1 - VOICE_SIMILARITY
    margin = FACE_MARGIN if kind == "face" else VOICE_MARGIN
    if not ranked or ranked[0][0] > threshold:
        return None
    distance, student_id = ranked[0]
    if len(ranked) > 1 and ranked[1][0] - distance < margin:
        return None
    score = distance if kind == "face" else 1 - distance
    return {"student_id": student_id, "score": round(score, 4)}
