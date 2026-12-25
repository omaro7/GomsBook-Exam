# Stage 03-C — Mock Examination UI/UX v0.4.3

## Scope
- Home/desktop/sidebar/mobile bottom navigation now opens MockExam.
- Existing 6 text-only 2026 A sample questions shared with Study Mode; all/subject selection; 5/10/15 minute demo timer (not official exam duration).
- Absolute deadline, timer refresh and visibility change handling, auto-submit at expiry while page is active; answer changes blocked after deadline.
- Previous/next hidden at respective boundaries, independent OMR navigation, review flags, submit confirmation and unanswered count.
- After submission: score out of 100 including unanswered, subject counts, full or wrong/unanswered review, sample explanations and terminology sheet.
- Active exam route departure confirmation and browser beforeunload warning; no resume or persistence after reload/exit.
- No changes to existing API, DB, worker, study mode or admin; Docker Compose retained; Kubernetes web image tag updated to 0.4.3.

## Run (Windows)
Extract ZIP into D:\08.GomsBook-Exam (preserve .env and volumes). From Auditor run .\scripts\Start-Auditor.ps1, or .\scripts\Start-Auditor-K8s.ps1 then .\scripts\Open-Auditor-K8s.ps1 in another terminal. Open /auditor/ on port 18080 or 18081, choose 모의고사.

## Checks
From web, with Node 22: `node --experimental-strip-types --test tests/*.test.mjs` (17 tests). TypeScript syntax transpilation inspected 14 TS/TSX files. Full dependency build/browser/K8s/DB not run in current environment.

## Security and limitations
This is a UI prototype. Sample answers/explanations are included in the client bundle, so hiding them is not server-side exam security. Real session/timing, answer isolation, grading on server, persistent exam history and 120-question published DB linkage are Stage 07 tasks. All scores use provisional answers. Admin data unchanged. No official pass/fail criteria applied.
