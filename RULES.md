# Development & Security Standards — AttendAI

[Project home](README.md) · [PRD](PRD.md) · [Architecture](ARCHITECTURE.md) · [Design](DESIGN.md) · [Task tracker](TASK.md)

These rules guide all human and AI contributors. Distinguish existing safeguards from required future controls; do not call the prototype production-ready.

## 1. Project boundaries

- Keep AttendAI's independently implemented code and original visual identity. Credit coursework references and third-party models in [project origins](docs/PROJECT_ORIGINS.md).
- Do not fabricate model performance, commit history, test outcomes, credentials or features.
- Do not add services, public data collection or proprietary assets without a documented reason and permission.
- Treat the PRD as the product contract. Record behavior changes in the PRD, architecture, design and task tracker.

## 2. Workflow

1. Read README, PRD, ARCHITECTURE, RULES, DESIGN and TASK before a substantial change.
2. Select task IDs and define acceptance criteria.
3. Inspect code and tests before editing; keep changes small and preserve functional behavior.
4. Use focused commits and descriptive messages: `feat:`, `fix:`, `test:`, `docs:`, `refactor:`.
5. Add or update tests for changed behavior; run the suite and relevant browser/ML verification.
6. Review diffs for accidental data exposure and regressions.
7. Update TASK.md with evidence, blocked work and next actions. Do not check a task off only because code was written when verification is required.

## 3. Code standards

### Python / API
- Use descriptive snake_case names, small focused functions, explicit validation and appropriate type hints. Separate persistence, inference and route logic.
- Use Pydantic models for request validation; respond with useful 4xx status codes for invalid or conflicting requests.
- Keep model imports lazy so manual attendance stays available.
- Parameterize SQL. Never interpolate request-controlled values into SQL strings.
- Use transactions for multi-row attendance records. Preserve uniqueness and foreign-key constraints.
- Do not return password hashes, session tokens, templates or internal stack traces to clients.

### Frontend
- Use semantic HTML, native controls, accessibility labels and appropriate status announcements.
- Escape all database/user-supplied values before inserting markup; prefer textContent for simple content.
- Reuse CSS design tokens and components; maintain keyboard usability and responsive behavior.
- Keep same-origin API requests and the required mutation header. Show explicit loading, empty, error and success states. Do not present model suggestions as verified outcomes.

### Configuration
- Use virtual environments and the appropriate requirements file.
- Document new dependencies and configuration. Never commit `.env`, local databases, credentials, logs, raw recordings or student records.
- Provide dummy values in `.env.example` only. Keep optional ML installations separate from core dependencies.

## 4. Security controls

| Control | Current baseline | Required improvement before real deployment |
| --- | --- | --- |
| Authentication | Salted scrypt hashes, expiring hashed server-side sessions | Verified account provisioning, rate limiting, abuse detection |
| Cookies | HttpOnly, SameSite strict; configurable Secure | HTTPS and Secure cookie mandatory |
| Request protection | Custom mutation header, no cross-origin API policy enabled | Thorough CSRF, origin and proxy review |
| Authorization | Role validation; course ownership and student scope | Comprehensive negative-access tests |
| Input handling | Field, media and roster validation; parameterized SQL | Fuzzing, stricter resource limits at proxy and app |
| Data storage | SQLite, unique constraints, foreign keys, transactions | Encrypted storage, controlled disk access, backups |
| Headers | CSP, frame denial, nosniff, no-referrer, no-store for API | Validate against target deployment |
| Monitoring | Basic app behavior | Sanitized operational logs, incident response, dependency review |

**Do not** trust role, student ID, subject ID, present flags or matching scores received from the client without enforcing server-side permissions. The browser is not an authorization boundary.

## 5. AI/ML and biometric privacy

- Biometric enrollment is voluntary. Explain purpose and allow manual attendance and deletion.
- Process only approved images or single-speaker WAV inputs. Never add surveillance, covert identification or automatic punitive decisions.
- Scope recognition to opted-in members of the selected teacher-owned course.
- Reject low-quality, distant or ambiguous candidates; do not force a match. Scores are similarity/distance, not probabilities.
- Keep all inference results provisional until a teacher verifies and saves the complete roster.
- Do not persist raw media or include templates or personally identifying evaluation data in logs, commits or public screenshots.
- Treat derived embeddings as sensitive data. Establish authorization, encryption, retention and deletion policy before real institutional processing.
- Report actual held-out evaluation metrics and limitations per [MODEL_EVALUATION.md](docs/MODEL_EVALUATION.md). No accuracy claims without data; do not imply spoof resistance or liveness.

## 6. Test and release checklist

```bash
pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
node --check web/app.js
```

- Core API tests: signup/login/logout, wrong-role/cross-course access, enrollment, reviewed roster, duplicate save, export.
- ML unit tests: known/unknown, ambiguous match, invalid input and consent. Run real extraction tests separately when optional models exist.
- Browser tests: teacher and student workflows, mobile layouts, errors, keyboard navigation and CSV download.
- Security tests: malformed/oversized media, stale sessions, direct unauthorized requests, injection and deployment headers.
- Any skipped checks must be disclosed with reason in TASK.md and release notes.

## 7. Definition of done

A change is done when it meets its acceptance criteria, relevant tests pass, documentation is current, security and privacy impact are reviewed, and any missing validation is recorded. A demo release also needs working target-machine setup and verified UI; an institutional release needs all safeguards listed in the PRD.
