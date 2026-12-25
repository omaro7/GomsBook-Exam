# Stage 03-F — Learning Analytics UI/UX v0.4.6

## Scope and metric definitions
- Home summary and Learning Analytics page, accessible via home tile, PC sidebar and mobile More menu. Study/Exam/Flashcards/Review behavior retained.
- Cumulative progress = unique sample questions graded in Study Mode / sample question count (6). Accuracy = latest Study Mode correct / graded questions; no grades displays an em dash. Subject metrics use the same definition. Wrong-note count uses the existing deduplicated union of latest study wrong and latest submitted exam wrong (not unanswered). Study and exam results remain separate. Subject action opens study or the matching subject's wrong-note list.
- Card reviewed count and rating distribution come from the existing latest card ratings (16 sample cards). Easy percentage = easy ratings / all available sample cards, not a measured recall accuracy.
- New activity key `gomsbook-auditor-activity-v1`: each successful study grading action, card rating action (including changed ratings), and exam submission (including automatic expiry) appends an event. Exam event includes scope, total, correct, wrong and unanswered; score = correct / total × 100. The existing per-question latest exam review storage remains unchanged. Scores are grouped by scope, last 8 displayed; no comparison of full vs single-subject exams.
- Today / trailing 7 / trailing 30 calendar days, monthly calendar, consecutive active days ending today or yesterday. Activity counts are actions, not unique questions, study minutes or official exam performance. Dates use current browser local timezone. Prior undated study/card snapshots and partial latest exam snapshots are not reconstructed into invented historical events. History starts in this release. Max 5,000 most recent events; truncation explicitly shown. No cross-tab write synchronization or cloud sync. Local storage exceptions are reported; snapshot and event writes are independent, not transactional.
- Personal score goal (`gomsbook-auditor-goal-v1`, 10–100 integer, initial 80), compared only to most recent full-sample mock exam, not a pass prediction. All data remain preview-only, no MySQL learner integration. Existing API/worker/admin/backend versions untouched.

## Run
Extract the ZIP into `D:\08.GomsBook-Exam` (archive contains Auditor folder); back up existing files and keep .env, volumes, PVC and secrets. Run `scripts\Start-Auditor.ps1` or `scripts\Start-Auditor-K8s.ps1`, then `scripts\Open-Auditor-K8s.ps1` for port forwarding. Open `http://localhost:18080/auditor/` (Compose) or `http://localhost:18081/auditor/` (K8s). Different origins have separate local storage.

## Manual acceptance (not executed here)
1. Empty browser: zero progress, no accuracy, no exam history; no invented calendar activity. Upgrade from Stage 03-E: prior study/card snapshots remain visible.
2. Grade a study question, rate a card, submit a mock exam (manual or timeout). Return home, verify summary, calendar, today's action totals; reload and verify persistence. Merely viewing a term/favoriting does not count as an activity.
3. Submit multiple exams (same and different subject scopes). Verify distinct submissions and scope filtering. Navigate exam result/review without duplicating submission. Change personal goal; reload.
4. Use weak subject link to launch matching subject's wrong-note review, return to list. Check study navigation and answer/explanation separation; check existing flashcards and exam modes.
5. Check mobile 320px+ and desktop layout, keyboard navigation, browser storage denial, and different ports.

## Automated verification
`cd web`, `node --experimental-strip-types --test tests/*.test.mjs` (Node 22): 46 passed (11 new + 35 existing). Strict TypeScript compilation of analytics engine and store and all 22 TS/TSX syntax checks passed. Full React build, actual browser rendering and Windows Docker/Kubernetes/MySQL runtime were not tested here. Install dependencies and run `npm run build` on the target machine.
