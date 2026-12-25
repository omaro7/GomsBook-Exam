# Stage 03-E — Favorites & Review UI/UX v0.4.5

## Scope
- Existing home Favorites and Review tiles open a shared ReviewHub with separate entry tabs.
- Tabs: question favorites, flashcard favorites, wrong questions, unanswered submitted exam questions, hard cards. Filters: 2026 A and subject. Counts reflect local sample data.
- Select one, several, or all visible items for an immediate study/flashcard session. Return to originating tab. Favorite removal preserves answers and ratings. Existing study 4-button policy and flashcard navigation retained.
- Exam results are saved only on final submission or timer expiry. Latest submitted result per question replaces previous result; nonparticipating questions retain older results. No in-progress exam data is saved. Wrong list unions latest study wrong and latest exam wrong, deduplicated by question ID. Exam unanswered is separate. Study retries do not rewrite submitted exam results.
- Existing localStorage keys retained: `gomsbook-auditor-study-preview-v1`, `gomsbook-auditor-flashcards-v1`. New key: `gomsbook-auditor-exam-review-v1`. Same origin/browser only; no account sync or multi-tab coordination. Prior unsaved mock exams cannot be recovered.
- API, database, worker and admin unchanged; 6 demo questions, 16 demo flashcards. No spaced repetition scheduling yet.

## Run
Extract ZIP into `D:\08.GomsBook-Exam` (contains Auditor folder). Keep existing .env, volume, PVC and secrets. Run `scripts\Start-Auditor.ps1` from Auditor, or `scripts\Start-Auditor-K8s.ps1` then `scripts\Open-Auditor-K8s.ps1` in separate terminal. Visit `/auditor/` at localhost:18080 or 18081 respectively. LocalStorage is origin-specific, so these two ports do not share records.

## Manual acceptance (not executed in authoring environment)
1. Study: save a question and grade an incorrect answer, then return home and open Favorites/Review. Verify both tabs list it. Start a selected session and return to review list.
2. Flashcards: favorite a card, flip, rate hard, and return. Verify both appropriate tabs. Unfavorite and verify hard rating remains.
3. Exam: submit with one wrong answer and at least one unanswered. Verify separate tabs. Repeat with a correct answer and verify latest exam result is replaced; previous study record remains separate.
4. Filter by subject, select all, remove favorites, reload and verify persistence. Verify previous/next buttons hidden at session boundaries. Verify narrow mobile layout and keyboard navigation.

## Automated verification
From web directory: `node --experimental-strip-types --test tests/*.test.mjs` (Node 22). 35 tests passed (9 new, 26 existing) in authoring environment. Review engine strict TypeScript check and 19 TS/TSX syntax checks passed. Full React build, browser, MySQL, Docker and Kubernetes execution were not verified. Run `npm install` and `npm run build` locally to verify full compilation.
