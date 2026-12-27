# ML evaluation protocol

## Pipeline

Photo: decode image → validate resolution → convert RGB → detect faces → compute pretrained 128-dimensional face descriptors → compare nearest opted-in enrolled subject member → reject distant or ambiguous candidates.

Voice: validate PCM WAV → mono float signal → reject recordings with little signal → preprocess speech → pretrained speaker embedding → cosine similarity against opted-in roster templates → reject weak or ambiguous candidates.

The default face distance threshold is 0.52, with a 0.06 nearest/runner-up distance margin. The default voice threshold is cosine similarity 0.75, with 0.05 runner-up margin. These are heuristic configuration defaults, not measured operating points. Scores are not calibrated probabilities.

## Evaluation plan

1. Obtain informed consent for a small evaluation set, use non-sensitive IDs, and separate enrollment samples from test samples by recording session.
2. Evaluate known and unknown individuals, including changes in lighting, pose, background noise and recording equipment. Do not include evaluation media in the public repository.
3. Report precision/recall for suggested matches and false acceptance/rejection rates; separately report unresolved samples and inference latency. For group images count visible opted-in faces and unmatched/unknown faces rather than claiming absence from an image.
4. Tune thresholds using a validation split; measure final results on a held-out test set. Compare face and voice modes separately.
5. Review subgroup performance and limitations. Test spoofing with consent and document that liveness detection is absent.
6. Confirm user deletion, teacher-review workflows and fallback manual marking.

## Current verification

Unit tests validate synthetic vector matches, unknown rejection and ambiguity rejection. The integration test stubs the embedding extractor and verifies that consent and roster authorization gate the suggestions. The optional model dependencies were not installed in the execution environment; model extraction, real-world performance, fairness and latency remain unverified. Do not present synthetic tests as ML accuracy results.
