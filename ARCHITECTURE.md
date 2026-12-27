# System Architecture — AttendAI

[Project home](README.md) · [Product requirements](PRD.md) · [Rules](RULES.md) · [Design](DESIGN.md) · [Task tracker](TASK.md)

## 1. Overview

AttendAI is a same-origin monolithic web application. FastAPI serves the HTML/CSS/JavaScript client and JSON API, while SQLite stores account, course, template and attendance data. Optional local pretrained ML models provide suggestions; a teacher confirms the roster before it is persisted. The core workflow does not need ML packages or an external service.

```mermaid
flowchart LR
    subgraph Client["Browser"]
        LP["Landing and auth"]
        T["Teacher workspace"]
        S["Student workspace"]
    end
    subgraph Service["FastAPI / Uvicorn"]
        API["REST API"]
        AUTH["Session and role checks"]
        LOGIC["Course and attendance logic"]
        ML["Optional recognition pipeline"]
        MATCH["Roster-scoped matching"]
    end
    DB[("SQLite")]
    LP --> API
    T --> API
    S --> API
    API --> AUTH --> LOGIC
    LOGIC --> DB
    AUTH --> ML --> MATCH
    MATCH --> DB
    MATCH -->|"Suggestions only"| T
    T -->|"Reviewed roster"| API
```

## 2. Technology and responsibilities

| Layer | Technology | Code |
| --- | --- | --- |
| Presentation | HTML/CSS/vanilla JavaScript | `web/index.html`, `web/style.css`, `web/app.js` |
| Routing and business logic | FastAPI and Pydantic | `attendai/main.py` |
| Persistence and credential hashing | SQLite and Python standard library | `attendai/db.py` |
| Inference and matching | Optional face-recognition/dlib, Resemblyzer, NumPy, Pillow | `attendai/ml.py` |
| Test suite | unittest, FastAPI TestClient | `tests/test_app.py` |
| Server | Uvicorn | `python -m uvicorn attendai.main:app` |

## 3. Repository layout

```text
attendence-ai/
├── README.md                 Setup and project overview
├── PRD.md                    Product requirements
├── ARCHITECTURE.md           System architecture (this file)
├── RULES.md                  Engineering and security standards
├── DESIGN.md                 UI/UX conventions
├── TASK.md                   Work tracker and release gates
├── attendai/
│   ├── __init__.py
│   ├── main.py               REST endpoints and security middleware
│   ├── db.py                 Schema, transactions, account security
│   └── ml.py                 Media processing, embeddings, matching
├── web/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── tests/test_app.py
├── docs/
│   ├── ARCHITECTURE.md       Additional data/deployment notes
│   ├── MODEL_EVALUATION.md
│   └── PROJECT_ORIGINS.md
├── requirements*.txt
└── .env.example
```

The runtime `data/` directory and `.env` are ignored by Git.

## 4. Entity relationship diagram

```mermaid
erDiagram
    ACCOUNTS ||--o{ AUTH_SESSIONS : owns
    ACCOUNTS ||--o{ COURSES : teaches
    ACCOUNTS ||--o{ MEMBERSHIPS : enrolls
    COURSES ||--o{ MEMBERSHIPS : includes
    ACCOUNTS ||--o{ BIOMETRICS : consents
    COURSES ||--o{ CLASSES : schedules
    CLASSES ||--o{ ATTENDANCE : records
    ACCOUNTS ||--o{ ATTENDANCE : receives
    ACCOUNTS {
        int id PK
        string role
        string name
        string email UK
        string password_hash
        string roll
    }
    AUTH_SESSIONS {
        string token_hash PK
        int user_id FK
        int expires
    }
    COURSES {
        int id PK
        int teacher_id FK
        string title
        string section
        string code UK
    }
    MEMBERSHIPS {
        int course_id PK,FK
        int student_id PK,FK
        string joined_at
    }
    BIOMETRICS {
        int student_id PK,FK
        string kind PK
        string vector
    }
    CLASSES {
        int id PK
        int course_id FK
        string date
        string label
        string method
    }
    ATTENDANCE {
        int class_id PK,FK
        int student_id PK,FK
        int present
    }
```

**Integrity rules:** unique email and invite code; composite membership and template keys; class uniqueness on course/date/label; one attendance row per class/student. A save runs in a transaction and checks the submitted roster against current enrollments. Foreign keys are enabled on each connection.

## 5. Attendance flow

```mermaid
sequenceDiagram
    actor T as Teacher
    participant UI as Browser
    participant API as FastAPI
    participant DB as SQLite
    participant ML as Optional ML
    T->>UI: Select subject
    UI->>API: GET course roster
    API->>DB: Verify ownership and read memberships
    DB-->>API: Authorized roster
    API-->>UI: Roster
    opt Media-assisted suggestions
        T->>UI: Upload permitted media
        UI->>API: POST analyze with consent
        API->>DB: Fetch only eligible subject templates
        API->>ML: Validate media and extract vectors
        ML-->>API: Suggested matches or rejection
        API-->>UI: Review suggestions
    end
    T->>UI: Confirm present students and session
    UI->>API: POST class record
    API->>DB: Verify roster and commit class + attendance
    DB-->>API: Saved transaction
    API-->>UI: Confirmation or conflict
```

## 6. Recognition pipeline

```mermaid
flowchart TD
    A["Consented media in memory"] --> B{"Media kind"}
    B -->|Photo| C["Validate image and detect faces"]
    B -->|WAV| D["Validate PCM audio and preprocess speech"]
    C --> E["Pretrained face descriptors"]
    D --> F["Pretrained speaker embedding"]
    E --> G["Euclidean distance"]
    F --> H["Cosine similarity"]
    G --> I["Threshold + runner-up margin"]
    H --> I
    I -->|"Confident enough"| J["Candidate present"]
    I -->|"Weak / ambiguous"| K["Unknown / unresolved"]
    J --> L["Teacher verification"]
    K --> L
    L --> M["Explicit save only"]
```

Default thresholds: face distance ≤ 0.52, runner-up margin 0.06; voice similarity ≥ 0.75, runner-up margin 0.05. Values are initial heuristics, not calibrated probabilities or verified operating points. The [evaluation protocol](docs/MODEL_EVALUATION.md) describes the required tests.

## 7. REST API map

| Endpoint | Method | Access |
| --- | --- | --- |
| /, /health | GET | Public |
| /api/register, /api/login, /api/logout | POST | Account/session |
| /api/me | GET | Signed-in user |
| /api/courses | GET | Signed-in user's courses |
| /api/courses | POST | Teacher |
| /api/join | POST | Student |
| /api/courses/{course_id}/membership | DELETE | Student |
| /api/courses/{course_id}/roster | GET | Owning teacher |
| /api/biometrics | GET, POST | Student, own templates |
| /api/biometrics/{kind} | DELETE | Student, own template |
| /api/courses/{course_id}/analyze | POST | Owning teacher |
| /api/courses/{course_id}/classes | GET, POST | Owning teacher |
| /api/courses/{course_id}/classes/{class_id} | GET | Owning teacher |
| /api/student/history | GET | Student, own records |
| /api/courses/{course_id}/export | GET | Owning teacher |

Mutation requests require `X-AttendAI: 1`. Authentication uses an opaque token in an HTTP-only cookie; the token's hash and expiry are stored server side. Use HTTPS and secure cookies in deployments.

## 8. Deployment design

```mermaid
flowchart LR
    User["Browser"] -->|"HTTPS"| Proxy["Reverse proxy / host"]
    Proxy --> App["Uvicorn + FastAPI"]
    App --> Disk[("Persistent volume: data/")]
    App --> Models["Optional local CPU models"]
```

Prototype: single process, persistent SQLite, no separate API service. Future production changes may introduce managed database, inference workers and verified identity provisioning. Those changes are not yet implemented.

## 9. Architectural limitations and decisions

- Local SQLite enables a simple offline-friendly demo; distributed concurrency has not been benchmarked.
- Browser authentication is password based, not biometric.
- Templates are personal data. They are not encrypted at rest in the current prototype.
- No raw media retention by application logic; infrastructure logging and retention must be reviewed separately.
- Real ML model installation, accuracy, liveness and browser compatibility are pending.
- For complementary notes see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
