# Project Tracker — AttendAI

[Project home](README.md) · [PRD](PRD.md) · [Architecture](ARCHITECTURE.md) · [Rules](RULES.md) · [Design](DESIGN.md)

**Updated:** 27 December 2026  
**Current milestone:** Verify the portfolio-ready MVP on the target machine.

## Status at a glance

| Area | Status | Evidence / next step |
| --- | --- | --- |
| Product and repository setup | Complete | Standalone main branch |
| Core API and database | Implemented; tested | 7 automated tests passed during initial build |
| Landing, teacher/student UI | Implemented; browser test pending | JS syntax check passed; browser executable unavailable |
| Face/voice ML | Pipeline implemented; live inference unverified | Stubbed extraction + synthetic matcher tests passed |
| Documentation | Complete | README, PRD, architecture, rules, design, evaluation, provenance |
| Deployment | Pending | Set up host, persistent disk and HTTPS |
| Portfolio readiness | Pending final verification | Complete P0 tasks below |
| Real institutional use | Not ready | Privacy, security and model evaluation gate |

**Tracking convention:** Checked tasks have the stated deliverable/evidence. Unchecked tasks require execution or verification. P0 = portfolio release blocker; P1 = quality enhancement; P2 = later/institutional work. Status does not imply production certification.

## Immediate next actions

| Order | Task | Outcome |
| --- | --- | --- |
| 1 | ENV-03 | Run app locally and rerun tests |
| 2 | ML-05, ML-06 | Install and verify actual facial/voice models separately |
| 3 | UI-06, UI-07 | Complete desktop/mobile end-to-end walkthrough |
| 4 | SEC-05 | Confirm demo deployment privacy and account configuration |
| 5 | DEP-01–DEP-04 | Deploy a safe demo and smoke-test it |
| 6 | PORT-01–PORT-03 | Publish accurate project demo and resume description |

## Phase 1 — Foundation

- [x] ENV-01 Create standalone repository and project layout.
- [x] ENV-02 Define core, face, voice and development dependency files and .env.example.
- [ ] ENV-03 **P0** Clone on target system, create venv, install core requirements, start server, confirm /health and run tests.
- [ ] ENV-04 **P1** Reproduce optional ML installation in a clean Python 3.11 environment; capture installed versions and troubleshooting notes.

## Phase 2 — Backend and data

- [x] BE-01 Implement SQLite account, session, course, membership, template, class and attendance tables.
- [x] BE-02 Implement teacher/student registration, login, logout and role checks.
- [x] BE-03 Implement subject creation, invite links/codes, join/leave and authorized roster.
- [x] BE-04 Implement roster-validated, transactional class recording and duplicate rejection.
- [x] BE-05 Implement course summaries, session details, student history and CSV export.
- [ ] BE-06 **P1** Add tests for stale session, invalid class dates, concurrent saves, larger rosters and CSV edge cases.
- [ ] BE-07 **P2** Add verified teacher provisioning and an institution-specific correction/audit policy.

## Phase 3 — Frontend and UX

- [x] UI-01 Implement responsive landing and auth pages.
- [x] UI-02 Implement teacher overview, subjects, attendance, history and export screens.
- [x] UI-03 Implement student dashboard, join flow, attendance history and recognition settings.
- [x] UI-04 Implement roster review, manual fallback, consent controls and optional ML results.
- [x] UI-05 Verify JavaScript syntax with node --check.
- [ ] UI-06 **P0** Browser E2E: register teacher → create subject → register student → join → mark → save → CSV → student history.
- [ ] UI-07 **P0** Inspect desktop and mobile screenshots, test file uploads, empty/error states and keyboard navigation; fix any issues.
- [ ] UI-08 **P1** Verify WCAG contrast/focus, text scaling and tablet layouts; record results.

## Phase 4 — AI/ML

- [x] ML-01 Implement media decoding, validation, size checks and lazy face extraction.
- [x] ML-02 Implement lazy voice extraction and single-speaker WAV processing.
- [x] ML-03 Implement subject-scoped distance/similarity matching with threshold and margin rejection.
- [x] ML-04 Implement opt-in enrollment/deletion; test matching with synthetic/stubbed embeddings.
- [ ] ML-05 **P0** Install requirements-face.txt; run one-person enrollment and classroom photo inference with consented or suitable test media; record real outcomes and failures.
- [ ] ML-06 **P0** Install requirements-voice.txt; run enrollment and matching on known/unknown single-speaker WAV samples; record real outcomes and failures.
- [ ] ML-07 **P1** Evaluate thresholds, unknown rejection, precision/recall and latency on separate validation/test samples following docs/MODEL_EVALUATION.md.
- [ ] ML-08 **P2** Conduct fairness, spoofing and liveness-risk review; document that liveness detection is absent.

## Phase 5 — Security, privacy and testing

- [x] SEC-01 Implement salted scrypt password hashes and expiring HTTP-only sessions with configurable Secure.
- [x] SEC-02 Implement server-side role/ownership checks, mandatory mutation header, security headers and parameterized queries.
- [x] SEC-03 Enforce biometric consent and scoped matching; use no retained raw media in app logic.
- [x] SEC-04 Run initial unittest suite: 7/7 passed, with ML extraction stubbed.
- [ ] SEC-05 **P0** Use only approved demo data, disable unrestricted teacher signup for hosted demo, verify HTTPS and Secure cookie configuration and avoid sensitive logs.
- [ ] SEC-06 **P1** Expand malformed-upload, authorization, CSRF/origin, expiry and rate-limit tests.
- [ ] SEC-07 **P2** Encrypt sensitive templates at rest, implement verified onboarding, retention and deletion process, audit logs, backups and incident response.
- [ ] SEC-08 **P2** Obtain independent security/privacy review and institutional permission before processing real student data.

## Phase 6 — Documentation

- [x] DOC-01 Add README setup, feature overview, demo flow, tests and project origin notes.
- [x] DOC-02 Add PRD.md with prioritized requirements and acceptance criteria.
- [x] DOC-03 Add ARCHITECTURE.md with architecture, API, ERD and sequence diagrams.
- [x] DOC-04 Add RULES.md with contributing and security requirements.
- [x] DOC-05 Add DESIGN.md with existing tokens, screen structure and accessibility checklist.
- [x] DOC-06 Add TASK.md with release gates and evidence.
- [ ] DOC-07 **P0** Update actual setup troubleshooting, test results and known limitations after target-machine verification.
- [ ] DOC-08 **P1** Create a short technical interview walkthrough based on verified features.

## Phase 7 — Deployment

- [ ] DEP-01 **P0** Select host and persistent volume; estimate optional model installation and hosting resource requirements.
- [ ] DEP-02 **P0** Configure application command, environment variables, HTTPS, secure cookie and restricted teacher signup.
- [ ] DEP-03 **P0** Deploy with dummy or appropriate consented demo accounts; verify /health, persistence, sign-in and attendance flow.
- [ ] DEP-04 **P0** Test manual fallback, errors, restart retention and CSV export; document deployment URL and limitations only after successful verification.
- [ ] DEP-05 **P1** Add automated CI for core tests (optional ML smoke tests on suitable runner).
- [ ] DEP-06 **P2** Add monitored backups, recovery drills, rate limits and ongoing vulnerability updates before institutional deployment.

## Phase 8 — Portfolio

- [ ] PORT-01 **P0** Capture verified screenshots of landing, both dashboards and reviewed roster using demo data.
- [ ] PORT-02 **P0** Record short demo or document walkthrough, including manual fallback and current model limitations.
- [ ] PORT-03 **P0** Prepare honest resume bullets: coursework-inspired independent reimplementation, AI-assisted development, pretrained matching, tested API; disclose actual verification and avoid fabricated accuracy.
- [ ] PORT-04 **P1** Practice explaining DB schema, auth, model thresholds, system architecture and possible production improvements.

## Test evidence

| Test | Initial result |
| --- | --- |
| test_landing_and_auth | Passed |
| test_attendance_flow_and_scope | Passed |
| test_biometric_consent_scoped_suggestions_and_deletion | Passed (stubbed extraction) |
| test_post_requires_header | Passed |
| test_face_accept_reject_and_ambiguity | Passed (synthetic vectors) |
| test_voice_accept_reject | Passed (synthetic vectors) |
| test_bad_media | Passed |

Run `python -m unittest discover -s tests -v` on each relevant change. Browser execution could not start in the initial environment; real optional model dependencies were unavailable. No end-to-end recognition accuracy or production benchmark has been verified.

## Release gate

- [ ] All P0 tasks complete and recorded with evidence.
- [ ] Desktop/mobile verification and target-machine model smoke tests passed.
- [ ] Demo hosted without exposing real student data; environment secrets protected.
- [ ] README and portfolio materials reflect verified capabilities and limitations.

Keep TASK.md current after each development session. The portfolio gate is separate from the institutional production gate described in [PRD.md](PRD.md).
