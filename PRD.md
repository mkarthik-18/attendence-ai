# Product Requirements Document — AttendAI

[Project home](README.md) · [Architecture](ARCHITECTURE.md) · [Rules](RULES.md) · [Design](DESIGN.md) · [Task tracker](TASK.md)

| Field | Value |
| --- | --- |
| Product | AttendAI — AI-assisted classroom attendance |
| Version | MVP 1.0 |
| Product type | Educational AI/ML full-stack application |
| Status | Core prototype implemented and API-tested; real ML and browser verification pending |
| Last documented | 27 December 2026 |

## 1. Problem and vision

Teachers spend classroom time on roll calls and may have difficulty keeping consistent records. Students need a clear view of their own attendance. AttendAI provides subject enrollment, a teacher-reviewed attendance checklist, optional local face/voice matching, and auditable class records in one application.

**Goal:** Reduce administrative work without replacing a teacher's judgment or requiring biometric participation.

## 2. Users and jobs to be done

| User | Needs | Success outcome |
| --- | --- | --- |
| Teacher | Create subjects, invite students, view roster, verify attendance, export records | Save one correct attendance record per session |
| Student | Join subjects, check history, optionally enroll recognition samples | Understand personal attendance and control optional biometric templates |
| Maintainer | Configure, test, deploy, protect data, troubleshoot | Reproducible installation and documented system limitations |

## 3. Product scope

### MVP functional requirements

**Status:** Implemented = code present; verification is tracked separately in [TASK.md](TASK.md). P0 = required for core demo; P1 = desirable for an enhanced prototype; P2 = future.

| ID | Priority | Requirement | Acceptance criteria |
| --- | --- | --- | --- |
| FR-01 | P0 | Landing page | Visitors can reach teacher/student registration or sign-in |
| FR-02 | P0 | Account registration and login | Valid credentials create an authenticated session; invalid credentials fail |
| FR-03 | P0 | Role-based access | Students cannot use teacher-only endpoints; teachers cannot access another teacher's courses |
| FR-04 | P0 | Subject creation | Teacher creates a named subject and section; unique join code is generated |
| FR-05 | P0 | Subject membership | Student joins by code/link; no duplicate membership; leaving preserves history |
| FR-06 | P0 | Teacher roster | Teacher sees current enrolled students and recognition eligibility |
| FR-07 | P0 | Manual attendance | Teacher selects present students, verifies date/session label and saves reviewed roster |
| FR-08 | P0 | Duplicate protection | Reusing course/date/label is rejected without partial writes |
| FR-09 | P0 | Student analytics | Students see only their own subject attendance and class history |
| FR-10 | P0 | Session history / CSV | Owning teacher retrieves session summaries, detail rows and export |
| FR-11 | P1 | Face template enrollment | Consenting student may enroll or replace a single-person image template |
| FR-12 | P1 | Voice template enrollment | Consenting student may enroll or replace a single-speaker PCM WAV template |
| FR-13 | P1 | AI suggestion | Media is compared only against opted-in subject members; uncertain matches are rejected |
| FR-14 | P0 | Human confirmation | AI suggestions never automatically create attendance; teacher reviews all statuses |
| FR-15 | P0 | Biometric deletion | Student can remove each template; later matching omits that template |
| FR-16 | P1 | Responsive UI | Main flows work on desktop and mobile without obscured actions |
| FR-17 | P1 | Local setup | Core app launches without an external API key or ML installation |

### Not in MVP

- Live continuous surveillance, liveness detection, automatic punishment or implied secure biometric login.
- Institutional SSO, verified teacher onboarding, timetable integration, mobile native app.
- Multi-tenant administration, distributed inference, cloud-scale operations.
- Measured production accuracy, model training from scratch or verified fairness results.

## 4. Primary user journeys

### Teacher
Register/sign in → create subject → share invite code/link → students join → select subject → mark manually or analyze approved media → review roster → save session → view history or export CSV.

### Student
Register/sign in → enter invite code → view enrolled subjects → optionally consent to face/voice enrollment → view saved attendance → replace/delete sample when wanted.

### Failure and recovery
- Invalid credentials: allow retry; do not disclose private account information.
- Unknown/ambiguous match or missing model: show helpful feedback; manual marking remains available.
- Changed roster: reload roster and review before saving.
- Duplicate session: report conflict and preserve existing class.
- No courses or attendance: provide clear empty state and next action.

## 5. Non-functional requirements

| Area | Requirement | Verification |
| --- | --- | --- |
| Security | Server-side role/ownership checks, salted hashes, expiring sessions; no committed secrets | Automated API tests and security review |
| Privacy | Optional, explicit consent; local processing; no retained raw media; template deletion | Consent flow tests and deployment review |
| Reliability | Transactional saves, foreign keys, unique membership/session constraints | Integration tests |
| Usability | Clear navigation, accessible forms, responsive layouts and feedback | Desktop/mobile browser test pending |
| Availability | Core workflows available without optional ML packages | Core test suite |
| Performance | Measure response latency and ML CPU/memory under expected load before setting targets | Pending benchmark |
| Model quality | Measure precision, recall, false accept/reject and ambiguity on consented held-out samples | Pending real evaluation; [protocol](docs/MODEL_EVALUATION.md) |

## 6. Release criteria

**Portfolio demo:**
- [ ] Core tests rerun on target environment.
- [ ] Desktop/mobile journeys manually verified.
- [ ] Real face and voice inference checked.
- [ ] README setup reproduced.
- [ ] Demo and known limitations documented.
- [ ] Safe deployment with synthetic or consented demo data.

**Real institutional use:** All above plus verified teacher access, rate limits, encrypted biometric storage, retention/deletion and backup procedures, institutional permissions, spoofing/fairness evaluation, and independent security/privacy review. The current prototype is not approved for this use.

## 7. Success measures

- Teachers can record and retrieve a correct reviewed session from start to finish.
- Manual fallback works for every student, even without biometric enrollment.
- Unauthorized access and duplicate saves are rejected.
- Measured ML performance and demo latency are documented honestly; no unmeasured accuracy claim is published.

See [TASK.md](TASK.md) for the actionable work queue.
