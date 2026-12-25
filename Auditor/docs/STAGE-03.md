# Stage 03 — AI Knowledge & Terminology Engine v0.4.0

## Upgrade
Back up the database and project. Unzip the Auditor directory over the existing project in D:\08.GomsBook-Exam. Keep .env, database volumes, Kubernetes secrets and PVCs. Existing questions are not modified by knowledge generation. Three tables are created on API startup. No seed answers or generated explanations are included.

## Ollama (optional; manual editing works without it)
Install Ollama on the Windows host and check `ollama list`. Pick a locally installed instruction model; a small 3B/4B quantized model is a reasonable initial CPU test, not a quality guarantee. If no model is installed, choose one and pull it separately. Start Ollama if not already running. Verify `Invoke-RestMethod http://localhost:11434/api/tags`. The worker uses the local Ollama `/api/chat` endpoint, without external search, RAG, credentials or cloud API.

Docker Compose: add the following to the existing `.env` (replace the model with the exact installed tag):
```
OLLAMA_URL=http://host.docker.internal:11434
OLLAMA_MODEL=<installed-model-tag>
```
If the URL is inaccessible from Docker, configure the host listener and Windows firewall to allow only the required private container network. Do not expose an unauthenticated Ollama endpoint to the internet or public network. Use a trusted Ollama host; question text and answers are sent there. Do not set a cloud model tag. For Kubernetes edit `deploy/k8s/configmap.yaml` values `OLLAMA_URL` and `OLLAMA_MODEL`; host routing depends on Docker Desktop cluster configuration. An internal reachable trusted Ollama endpoint can be used instead. Compose and K8s are independent databases.

```
.\scripts\Start-Auditor.ps1
# or
.\scripts\Start-Auditor-K8s.ps1
.\scripts\Open-Auditor-K8s.ps1  # separate terminal
```
Log in at http://localhost:18080/auditor/admin/ or port 18081 for K8s. Use AI 지식 관리 > AI 해설 생성, select year/subject and one or more questions (up to 120 per request). Refresh status manually. If generation fails, check model name and endpoint, and request again. Existing approved content and pending review drafts are not overwritten automatically. Image/structured questions are skipped by the text-only model and can be edited manually. The single worker prioritizes extraction before knowledge; each model request has a 240-second network timeout, and abandoned RUNNING jobs expire after 10 minutes. The heartbeat runs independently. No fixed model completion time is promised.

## Review
Open a question, compare original and answer status, edit the explanation, each option's explanation, and terms. Save draft; check the review checkbox and approve. A provisional answer remains provisional. Approval does not finalize the official answer or publish a question. Any question revision change, including status transitions or media edits, makes previous knowledge stale; review and save against the current revision then approve again. Dictionary searches return only current approved records. A term can occur across multiple questions; no global merge. No public learning/quiz API is exposed at this stage. In Stage 05 study may display approved explanations; in Stage 07 mock exams must only return them after server-side grading. Do not use admin API for public learners.

## Database
`bank_knowledge`: queue, input snapshot, revision-bound draft, status, model and errors. `bank_knowledge_history`: manual save/approval snapshots. `bank_knowledge_term`: per-question approved term index. No modification to bank_choice or original question text. Model output is JSON, never executed. Review required for all generated content; legal references and facts must be checked by administrator. Related terms are strings, not a graph. No external fact checking or automatic citations. 

## Local tests
`python -m unittest discover -s tests -v` (install api/worker requirements and test dependencies httpx and PyMuPDF). Optional real fixtures: set AUDITOR_2026_PDF to original PDF, AUDITOR_2026_PACKAGE to analysis ZIP, AUDITOR_2026_CANDIDATES to extracted learning candidates directory. SQLite and mocked model tests do not establish MySQL, Docker Desktop, Kubernetes, or real Ollama inference compatibility.
