# Architecture and data model

FastAPI exposes JSON endpoints under /api and serves the same-origin frontend. The application stores account and attendance records in a local SQLite database. Scrypt derives password hashes with random salts. Session cookies contain a random opaque token; the database holds only its hash with an expiration. SameSite strict cookies, no CORS, a mandatory custom header for mutations, and role/ownership checks provide baseline separation.

## Data relationships

- accounts (teacher or student) → auth_sessions
- teacher account → courses
- student account ↔ courses through memberships (unique per pair)
- student account → biometrics (one face and/or one voice template)
- course → classes (unique date and session label per subject)
- class → attendance (one row per student in that class's reviewed roster)

A class record is saved in a transaction. Saving validates the exact roster snapshot against current memberships and rejects duplicates. Historical attendance remains after leaving a course. Only the owning teacher can read rosters, save sessions, inspect class details or export a course. Students see their own course history. Recognition queries load only enrolled students with the relevant template.

## Deployment checklist

- Set up a persistent disk and restrict database filesystem permissions.
- Use HTTPS and enable secure cookies. Do not expose the database or media outside the API.
- Disable teacher registration after setting up approved demo accounts; for production add verified invitations and rate limiting.
- Use one application process for local model memory and SQLite simplicity. Check concurrency, model memory, timeouts and proxy upload limits under realistic load.
- Add encrypted biometric storage, backup/restore tests, institutional consent and retention processes before handling real classroom data.
- Attendance analytics are derived from saved snapshots; no automatic decisions or background monitoring occur.
