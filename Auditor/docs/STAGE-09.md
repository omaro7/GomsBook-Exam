# Stage 09 — PDF Publishing Engine v0.10.0

Stage 08 (v0.9.0 Learning Analytics Engine) intentionally excluded at user direction. Stage 07 v0.8.0 is the baseline. Existing analytics UI and stored history remain unchanged.

## Install
Back up the existing Auditor directory and DB before updating. Extract the integrated ZIP into `D:\08.GomsBook-Exam\` (contains Auditor). Keep `.env`, MySQL volume, Kubernetes Secret/PVC. Rebuild with `scripts/Start-Auditor.ps1` or `scripts/Start-Auditor-K8s.ps1`; run the corresponding Test scripts. API image installs ReportLab, fonts-nanum and tzdata. For direct Python execution install `api/requirements.txt` and set `AUDITOR_PDF_FONT` to a licensed Korean TrueType font if the default Linux path is unavailable. No font is bundled in this ZIP.

## Admin usage
Login at `/auditor/admin/`, PDF 발행 > 문제집 및 해설집. Choose year, subject, QUESTIONS (no answer or explanation) or SOLUTIONS (answer + approved explanation), preview the list/count, then create/download PDF. The default strict option rejects excluded registered questions, unspecified answer status and (solutions only) missing/stale approved explanations. It does not establish that all expected source question numbers were ever registered: compare preview with the original exam. Turning strict off produces a partial export with counts on cover and missing explanation explicitly marked. PROVISIONAL questions never export. Current published question + approved media rules are reused from learner API. The administrator must verify rights, original content, official answers and layout before commercial distribution.

## API
`GET /v1/admin/publishing/preview?year=2026&subject=전체 과목&kind=QUESTIONS`
`POST /v1/admin/publishing/pdf?year=2026&subject=전체 과목&kind=SOLUTIONS&require_complete=true` with existing admin cookie and `X-Admin-Request: 1`.
API reads question/knowledge/media in a transaction; renderer only sees in-memory snapshot. Question PDFs do not include answer/knowledge fields with values. No learner download or public static file path. A4 PDF, Korean font embedded as subsets by ReportLab, page numbers, subject page breaks, table wrapping, code, reviewed full/option/question images, raw LaTeX text (not mathematical typesetting). Unsupported glyphs fail rather than silently omit. PDF generation is synchronous and limited to 120 questions / 48 MiB source image data, one concurrent renderer per process. For big exports use subject scopes. No persisted publishing jobs or sales integration. Preview is advisory; generation rechecks scope and approval. No PDF for actual 2026 exam included, as official final answers and all image/content approvals are not established.

## Verify
`python -m unittest discover -s tests` with API and worker dependencies; optional env `AUDITOR_2026_PACKAGE`, `AUDITOR_2026_CANDIDATES`, `AUDITOR_2026_PDF` for source regression. `node --experimental-strip-types --test web/tests/*.test.mjs` (Node 22). Full React build: `cd web; npm install; npm run build`.
