# Stage 04. Flashcard Engine — v0.5.0

## Installation
Back up the existing project. Extract the integrated archive under `D:\08.GomsBook-Exam\` (the archive includes `Auditor/`). Keep `.env`, existing MySQL data volumes and Kubernetes Secrets/PVCs. Run `scripts/Start-Auditor.ps1` or `scripts/Start-Auditor-K8s.ps1` and `scripts/Open-Auditor-K8s.ps1`. Schema migration is additive and automatic; existing `bank_question`, choices, knowledge and browser records are retained. API/schema/web version is 0.5.0; unchanged Worker image remains 0.4.0.

## Admin operation
1. Import and review questions using the existing admin portal. For questions with special media, review and approve learning content first. Publish the question in Question Bank. Publishing modifies the question revision; approve its knowledge after publication (or reapprove if stale).
2. AI Knowledge: generate or manually enter explanations/terms and approve them. This stage does not run an LLM or invent terms.
3. Open **암기카드 관리 → 암기카드 등록 및 관리**. Choose year/category, select **승인 용어에서 초안 생성**. Creation is idempotent; duplicate normalized terms within year/category share a card if their definition, English name and related list match. Conflicting content is reported and not overwritten. Archived cards are not recreated automatically.
4. Select the card in the list, review content and source links, save corrections if necessary. Click **검토 및 공개** only after checking the definition. The card requires at least one currently published question with a valid link. Manual cards use the original question ID (e.g. 2026-099); select **문항 연결 / 재검토** to add or renew an explicitly reviewed manual source link. A manual link does not depend on knowledge revision, but must match the question revision.
5. Open `/auditor/` → 암기카드. Only published cards with a valid public question link appear. If none exist the page displays an empty state, not sample content. On API error it displays a retry control. Cards are fetched on opening the screen; a session already open is not pushed live changes.
6. Favorite, rating, review and analytics use the DB card ID (`AUDITOR-FC-…`). They remain browser-local. Previous sample card IDs remain in local storage but are not counted as actual cards and are not automatically migrated. Study and mock exam still use six sample questions; actual DB question APIs are Stage 05/07. No server learner account or spaced repetition scheduling in this release.

## Storage and access
- `bank_flashcard`: stable ID, year/category, SHA-256 normalized term key, Korean/English text, definition, related concepts, status, revision, actor, update date. Unique (year, category, term_key). NFKC, casefold and whitespace normalization; no synonym merging. Logical deletion via ARCHIVED. Admin edits or generated link changes return the card to DRAFT.
- `bank_flashcard_question`: many-to-many card/question link with source question and optional source knowledge revisions. Generated links become invalid if the knowledge revision changes, loses approval, or the question revision changes. Manual links use explicit admin confirmation and the question revision. Public retrieval excludes invalid links; a card with no valid links is hidden. Existing admin authentication and CSRF checks apply to all management APIs. Public responses include only card content and public related question numbers, not question answer fields or admin metadata. This is a learning catalog, not exam-security enforcement.
- Regenerate after reapproving updated source knowledge. If definition differs, manually review/edit the card or attach a manually verified link; no automatic content overwrite. Existing cards may have the same concept across different years/categories by design. Link removal and full change history are not part of this version.

## REST endpoints (prefix `/auditor/api` on Nginx)
- GET `/v1/flashcards`: public paginated catalog (year, category, offset, limit <= 200).
- GET `/v1/admin/flashcards`: paginated management list (year, category, keyword, offset, limit).
- POST `/v1/admin/flashcards/generate`: `{year,category}` -> creation/link/conflict counts.
- POST `/v1/admin/flashcards`: `{question_id,term,english,definition,related}` -> draft.
- PUT `/v1/admin/flashcards/{id}`: `{revision,term,english,definition,related}` -> draft.
- POST `/v1/admin/flashcards/{id}/link`: `{revision,question_id}` -> explicitly reviewed manual link.
- POST `/v1/admin/flashcards/{id}/status`: `{revision,status}` (DRAFT/PUBLISHED/ARCHIVED).

## Verification
- Python: 44 discovered; 40 passed, 4 skipped (original PDF unavailable). Real 2026 JSON/ZIP import of 120 questions, 35 source assets and registration checks of 31 learning image candidates executed using SQLite. 7 new flashcard tests: normalized duplicate, many-to-many, draft/public gate, stale link, conflict, edit/archive/version guard, admin authentication, MySQL DDL compilation (some combined).
- Node 22: `node --experimental-strip-types --test web/tests/*.test.mjs`: 49 passed (3 new catalog client tests). TypeScript transpile syntax: 25 files, zero diagnostics; strict type check of pure catalog client/engine passed.
- No full React build (offline cache lacks @types/katex); no live MySQL, Windows Docker Desktop/Kubernetes or browser test. No actual 2026 approved knowledge data generated in this environment. SQLAlchemy SQLite regression is not a substitute for MySQL integration or row-lock verification.

## Next Stage 05
Real question/knowledge learner APIs, user authentication and persistent favorites/attempts, study UI binding and learning media delivery. Keep study and mock exam API access policies separate.
