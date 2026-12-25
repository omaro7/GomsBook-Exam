# Stage 03-B — Study Mode UI/UX v0.4.2

UI preview only. The admin, API, Worker and database remain at Stage 03 (v0.4.0). The public learning UI uses six static samples from the previously converted 2026 A PDF (19, 37, 51, 99, 100, 112), all marked provisional. Explanations and terms are illustrative, not approved AI or DB content. Do not treat as commercial learning content.

- Home > Study, subject list, Favorites launch the study setup.
- Choose subject and all/unanswered/incorrect/favorites. Counts are sample counts, not DB counts.
- Choose one option, confirm, see answer and explanation, expand option explanations. Terms are available before grading as study aids.
- Use the problem grid to jump, previous/next to move, and font +/- to adjust text. Star toggles favorite. Final screen reports answers submitted in the current session (unanswered excluded from accuracy). The last submitted answer per question and favorites persist in localStorage `gomsbook-auditor-study-preview-v1`. They do not sync to the server or another device; no user account or mock exam security is implemented.
- Mobile dialog opens at bottom; on desktop it opens centrally. Native dialog supports focus and Escape. Layout supports keyboard focus and safe-area insets.
- Existing DB, Compose configuration and K8s namespace/volumes remain unchanged; only web image tag updated to 0.4.2.

## Run on Windows
Extract into `D:\08.GomsBook-Exam` (overlay the existing Auditor folder; back up local customizations). Run from Auditor `./scripts/Start-Auditor.ps1` or `./scripts/Start-Auditor-K8s.ps1` followed by `./scripts/Open-Auditor-K8s.ps1` in another terminal. Web: `/auditor/` ports 18080 or 18081.

## Acceptance checks (manual, not executed here)
1. Home > Study > System Structure > All shows two sample questions.
2. Choose question 99 option 2 and confirm: provisional correct, explanation visible.
3. Open term LoRA before/after grading; close with button/Escape.
4. Star question 99, reload, home > favorites: question is available.
5. Answer question 100 incorrectly, finish, choose incorrect filter: question 100 is available.
6. Navigate by question numbers, verify progress and saved answer in same session.
7. Check viewport widths 320/390/768/1280 and keyboard navigation; verify sticky bottom actions do not overlap nav.
8. Verify administrator routes and existing APIs unchanged.

Validation performed: TypeScript transpile syntax checks on three added/changed TS/TSX files, sample comparison with converted JSON, archive integrity. No dependency install, full TS typecheck/build, browser interaction, Docker, K8s, or MySQL runtime test performed in this environment. Public API and production data integration are deferred to Stage 05; mock exam controls to Stage 07.
