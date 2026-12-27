# UI/UX Design System — AttendAI

[Project home](README.md) · [PRD](PRD.md) · [Architecture](ARCHITECTURE.md) · [Rules](RULES.md) · [Task tracker](TASK.md)

## 1. Design direction

A calm, modern academic workspace. Dark evergreen accents, light neutral surfaces, strong hierarchy, simple navigation and clear attendance status. Prioritize usability rather than decorative complexity. Do not copy the source course application's branding or screenshots.

The implementation is a responsive vanilla HTML/CSS/JavaScript client. The following tokens reflect the current stylesheet; accessibility and rendered browser checks remain pending.

## 2. Color tokens

| Token | Hex | Role |
| --- | --- | --- |
| --bg | #F6F7F5 | Page canvas |
| --card | #FFFFFF | Cards, forms and tables |
| --ink | #172A24 | Main text |
| --muted | #68766F | Secondary text |
| --line | #DCE4DF | Borders and dividers |
| --green | #146A4B | Primary buttons and positive state |
| --dark | #102E24 | Dark preview/background |
| --pale | #E9F3ED | Selected navigation and subtle status surface |
| --red | #A53B3D | Error and destructive actions |

Use text labels alongside color (Present, Absent, Not enrolled, Error). Never communicate attendance status solely via hue. Verify contrast with WCAG AA targets before release; do not claim conformance until tested.

## 3. Typography and geometry

| Element | Current style |
| --- | --- |
| Font | System UI, Apple system, Segoe UI, sans-serif |
| Body | 15px / 1.55 line height |
| Landing H1 | Responsive clamp from 32px to 62px; compact line height |
| H2 | 24px default |
| H3 | 17px default |
| Cards | 16px radius, subtle border and shadow |
| Primary buttons | Rounded 9px, semibold, minimum height 42px |
| Spacing | Consistent small internal gaps; generous spacing between sections |

Design at a 4px spacing rhythm where practical; retain existing CSS until visual checks justify changes. Avoid tiny text for essential instructions and ambiguous button labels.

## 4. Information architecture

```mermaid
flowchart TD
    Home["Landing"] --> Auth["Sign in / register"]
    Auth --> T["Teacher"]
    Auth --> S["Student"]
    T --> T1["Overview"]
    T --> T2["Subjects"]
    T --> T3["Take attendance"]
    T --> T4["History and export"]
    S --> S1["My dashboard"]
    S --> S2["Recognition settings"]
    S --> S3["Attendance history"]
```

## 5. Screen blueprints

### Landing and authentication

| Screen | Layout | Primary action |
| --- | --- | --- |
| Landing | Brand/navigation, two-column hero with illustrative product preview, feature summary | Teacher or student portal |
| Register | Centered form; role, name, email, password and student roll | Create account |
| Sign in | Simple email/password form | Sign in |

The landing preview is illustrative example data, not evidence of real users.

### Teacher workspace

- **Overview:** sidebar, subject count, enrollment count, saved sessions, subject cards.
- **Subjects:** current subject list, creation form, readable join code and invite-copy action.
- **Take attendance:** session details, selected subject, roster checklist, optional photo/voice analysis panel, explicit save and review count.
- **History & export:** subject selection, saved session table, per-session roster details and CSV link.

```text
+-----------------------------------------------------------+
| AttendAI                                  Profile / logout |
+--------------+--------------------------------------------+
| Overview     | Take attendance                            |
| Subjects     | +--------------------+ +-----------------+ |
| Attendance   | | Subject/date/name  | | Analyze media   | |
| History      | +--------------------+ | Consent + file  | |
|              | | Reviewed roster    | | Suggestions    | |
|              | | Name      Present  | +-----------------+ |
|              | | Student   [x]      |                     |
|              | | Student   [ ]      |                     |
|              | +--------------------+                     |
|              | 1 / 2 present             Save session     |
+--------------+--------------------------------------------+
```

### Student workspace

- **Dashboard:** subject count, attended classes, overall attendance, join-by-code form, per-subject cards.
- **Recognition settings:** face and voice cards with clear descriptions, consent checkbox, upload, replace/delete action; no biometric sign-in.
- **History:** simple date, subject, session and status table.

## 6. Components and states

| Component | Behavior |
| --- | --- |
| Primary button | Clearly labels next action; disabled during submission |
| Secondary button | Less prominent navigation or alternative action |
| Destructive button | Label the consequence; require confirmation for relevant destructive actions |
| Subject card | Title, section, attendance/session context, invite or relevant action |
| Metric card | One meaningful value and concise label |
| Form | Persistent labels, input validation, keyboard access, useful failure feedback |
| Roster table | Individual present checkboxes, student and enrollment information, AI metric when available |
| Status pill | Label and contrast; no reliance on color alone |
| Notice | Contextual instructions, errors and privacy cautions |
| Toast | Non-blocking response confirmation or error |

For AI-assisted attendance: show detected/matched/unmatched counts, distinguish distance from similarity, never label scores as confidence percentages, and provide manual fallback.

## 7. Responsive and accessibility behavior

Current CSS breakpoints:
- **Above 900px:** full sidebar and multi-column workspace.
- **900px and below:** narrower navigation, stacked hero/panels and reduced grids.
- **620px and below:** horizontal scrolling navigation, single-column content, two-column metrics where appropriate, responsive padding and scrollable tables.

Test common desktop/tablet/mobile widths and browser zoom. Use semantic headings, associated labels, keyboard focus indicators, accessible names and live announcements. Ensure no core workflow requires hover, camera access, or biometric participation. Check table scrolling and confirm dialog behavior on mobile.

## 8. Design acceptance checklist

- [ ] Desktop teacher and student screen screenshots inspected.
- [ ] Mobile and tablet layouts checked for clipping and overflow.
- [ ] Keyboard-only registration, course creation, roster review and export usable.
- [ ] Contrast, focus states and text scaling verified.
- [ ] Empty, loading, error, success and absent/unknown states checked.
- [ ] Upload errors and consent/deletion flows understandable.
- [ ] No fake accuracy, decorative badges or misleading production-readiness claims.

No design file or screenshots are currently supplied; the HTML/CSS implementation is the source of truth. Follow [TASK.md](TASK.md) for verification.
