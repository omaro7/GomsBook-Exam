# Stage 02. Admin Question Bank Engine — v0.3.0

## Upgrade
Back up the existing MySQL database before updating. Unzip at D:\08.GomsBook-Exam (Auditor directory inside archive). Keep .env, DB volume and Kubernetes Secret/PVC. Do not run compose down -v. Start with scripts/Start-Auditor.ps1 or scripts/Start-Auditor-K8s.ps1 (then Open-Auditor-K8s.ps1). Existing administrator accounts and extraction jobs are retained. No administrator credentials are included. The schema migrates at API startup to 0.3.0. Do not downgrade binaries against this database without a backup.

## Administrator workflow (2026 PDF)
1. Log in at http://localhost:18080/auditor/admin/ (K8s port-forward: 18081).
2. Choose **일괄 등록**, year 2026, select the original PDF; attach the official final answer key as PDF or XLSX if available. Supported source formats are PDF/XLSX, 10 MiB each; PDF up to 250 pages. One exam per job. No OCR, automatic table/image extraction, or guarantee for multi-column layouts.
3. Click 추출 요청; wait for REVIEW_REQUIRED. Alternatively open 추출 및 검토 to resume the job. Check the actual number of questions, choices and answers against the original, including diagrams and number gaps. Do not approve incomplete diagrams or guessed answers. For PDF questions with empty subject, fill each item or use the question-number range assignment. For an unrecognized answer-key PDF, use an XLSX key with headers 문제번호, 정답 (numbers separated by commas for multiple answers), or enter answers during review.
4. Save with 검토 저장 및 검증, confirm source review, click 최종 승인. Then click 문제은행 등록 (비공개). The entire job is inserted in one transaction, or rejected entirely if a year/number already exists. Same job import is idempotent. For an approved but not imported job, 승인 취소 및 재검토 allows corrections. Already imported jobs cannot be reopened. Do not delete questions from a job just to hide an unresolved conflict; reconcile with the existing bank first.
5. Open 문제은행; filter by year 2026, subject, status and keyword. Click an item to edit or inspect provenance. Imported questions default to DRAFT. Publish individually after verifying completeness; editing a published item resets it to DRAFT. Archive instead of hard delete, restore to DRAFT if needed. Public learning API/UI is not implemented in Stage 02.
6. 직접 등록 is a separate menu, uses the same review/approval/import pipeline, without requiring a file. It has its own job list. 추출 및 검토 shows both job types.

## Schema
- bank_question: year/number unique, subject, body, status, revision, source job and original source location.
- bank_choice: composite PK(question_id, number), choice body and correct flag.
- bank_question_history: complete snapshots and actor/action per revision.
- bank_import: job-level import receipt; prevents accidental reimport even after editing.
- Existing extraction_job, admin_user/admin_session, schema_metadata and worker_heartbeat remain.

## Admin API (/auditor/api/v1/admin/questions)
GET / (year, subject, keyword, status, offset, limit); GET /facets; GET /{id}; PUT /{id}; POST /{id}/status; GET /{id}/history; POST and GET /import/{job_id}. Existing session and CSRF header required on mutations. POST /auditor/api/v1/extractions/{job_id}/reopen supports unimported approved jobs. Extraction list accepts mode=manual|file|all and offset. API uses exact year+question number uniqueness, not semantic similarity. Questions with different years/numbers are intentionally separate. Edits use optimistic revision checks and retain immutable source links.

## Validation
Run `python -m unittest discover -s tests -v` after installing tests/requirements.txt. Unit/API tests use SQLite and simulated administrator dependencies for most bank tests; real MySQL locking, migration, and Docker/K8s rollout remain unverified. `scripts/Test-Extraction.ps1 -Port 18080` uploads sample data under year 2099; it does not approve or import. Real 2026 question PDF and answer key are not bundled; parser accuracy on that file must be validated after upload.
