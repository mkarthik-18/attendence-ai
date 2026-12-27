# AttendAI

A classroom attendance application with teacher-reviewed face and voice matching, subject enrollment, attendance history and CSV reporting.

AttendAI combines a responsive landing page and an authenticated teacher/student workspace in one FastAPI service. It is a coursework-inspired reimplementation with a fresh codebase, interface, database design and tests. See [project origins](docs/PROJECT_ORIGINS.md).

## Project documentation

Start with the PRD for scope, then review the architecture and task tracker before development.

| Document | Purpose |
| --- | --- |
| [PRD.md](PRD.md) | Product requirements, features and acceptance criteria |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System architecture, API, data model and diagrams |
| [RULES.md](RULES.md) | Development workflow, security and privacy standards |
| [DESIGN.md](DESIGN.md) | UI/UX system, screen structure and visual guidelines |
| [TASK.md](TASK.md) | Complete checklist, priorities, test evidence and release gates |
| [ML evaluation protocol](docs/MODEL_EVALUATION.md) | Threshold validation and honest reporting |

## Features

| Teacher workspace | Student workspace |
| --- | --- |
| Create subjects and share invitation links/codes | Create an account and enroll in subjects |
| View enrolled students | View per-subject attendance and session history |
| Mark attendance manually or review AI suggestions | Opt in to face and/or voice embedding enrollment |
| Record one reviewed attendance snapshot per class | Replace or delete enrolled biometric samples |
| View session details and download CSV | Leave subjects without erasing historical records |

### AI/ML

- **Face:** HOG face detection and pretrained dlib face embeddings via `face-recognition`. Compare detected face vectors with embeddings from the selected subject using Euclidean distance.
- **Voice:** pretrained Resemblyzer speaker embeddings from one speaker's WAV recording; match against opted-in subject members using cosine similarity.
- **Unknown rejection:** threshold plus runner-up margin; ambiguous matches are rejected.
- **Human review:** model results suggest present students. Teachers must verify every roster before saving. A recording with no recognized student is not proof of absence.

These are pretrained model integrations, not custom-trained neural networks. Thresholds are starting values; no measured model accuracy is claimed.

## Stack

- Frontend: HTML, CSS, JavaScript (responsive, no Node build step)
- Backend: Python, FastAPI, Uvicorn
- Database: SQLite with foreign keys, transactions and uniqueness constraints
- Authentication: salted scrypt password hashes and expiring server-side cookie sessions
- Optional ML: dlib/face-recognition, Resemblyzer, NumPy and Pillow
- Tests: Python unittest + FastAPI TestClient

## Quick start

Python **3.11** is recommended for optional ML dependencies. The core application and automated tests were exercised with Python 3.12.

### macOS / Linux

```bash
git clone https://github.com/mkarthik-18/attendence-ai.git
cd attendence-ai
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
python -m uvicorn attendai.main:app --reload
```

### Windows PowerShell

```powershell
git clone https://github.com/mkarthik-18/attendence-ai.git
cd attendence-ai
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn attendai.main:app --reload
```

Open **http://127.0.0.1:8000**. The database is created automatically. No API key or external database account is required for manual attendance.

### Enable optional ML

Install either or both model stacks in the activated virtual environment:

```bash
pip install -r requirements-face.txt
pip install -r requirements-voice.txt
```

dlib may require CMake and a C++ compiler. On macOS, install the Xcode command-line tools and CMake (for example, with Homebrew). On Windows, install CMake and the Microsoft C++ build tools if dlib needs to build. Resemblyzer requires PyTorch and can be a large download. The first inference can take time on CPU. Actual package/model installation and inference must be checked on the target machine; the optional stacks were unavailable in the build environment.

## Demo walkthrough

1. Register as a teacher, create a subject and copy its invite link or code.
2. In another browser profile or private tab, register as a student and join that subject.
3. (Optional) The student visits **Recognition settings** and explicitly consents to enrolling a face photo or their own 16-bit PCM WAV voice sample.
4. The teacher opens **Take attendance**, selects the subject, and marks students manually or uploads a classroom JPEG/PNG photo or a single-speaker WAV clip. Multiple uploads can be reviewed one after another in one session.
5. Confirm the date, session name and roster. Save attendance.
6. View **History & export** and download a CSV. The student can see their own results.

## Architecture

```mermaid
flowchart LR
    UI["Landing + teacher/student UI"] --> API["FastAPI REST API"]
    API --> Auth["Account & session security"]
    API --> DB[("SQLite")]
    API --> ML["Optional local face / voice inference"]
    ML --> Match["Scoped vector matching"]
    Match --> Review["Teacher review"]
    Review --> API
```

```text
attendai/
  main.py               REST routes, permissions, attendance workflow
  db.py                 SQLite schema, connection helpers, password hashing
  ml.py                 Lazy-loaded pretrained models and matching
web/
  index.html            HTML entrypoint
  style.css             Responsive UI
  app.js                Landing, portals, forms and API client
tests/
  test_app.py           API integration and matching tests
docs/
  ARCHITECTURE.md      Supplementary data model and deployment notes
  MODEL_EVALUATION.md  ML validation plan and limitations
  PROJECT_ORIGINS.md   Reference projects and provenance
.env.example            Safe configuration template
```

## Tests

```bash
pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Seven tests exercise authentication, role and course authorization, enrollment, record integrity, CSV export, biometric consent/deletion, validation and threshold rejection. The biometric route test uses stubbed embeddings, not real biometric data.

## Deployment and privacy

Use a persistent volume for `data/` and HTTPS (`ATTENDAI_SECURE_COOKIE=true`). Run `python -m uvicorn attendai.main:app --host 0.0.0.0 --port 8000` behind a reverse proxy. For real institutional deployment, add an authorized teacher invitation/verification flow, distributed rate limits, backups, encryption at rest for biometric templates, retention policies, abuse monitoring and an independent security/privacy review. This is an educational prototype, not a production-ready institutional biometric system.

Only process media from consenting participants. Raw media is not stored by the application; stored embeddings are still sensitive personal data. Face and voice matching can make mistakes and can be spoofed. Students can use manual attendance without enrolling biometrics. Do not deploy the prototype with real student data until appropriate institutional safeguards and evaluations are in place.
