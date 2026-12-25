# Stage 01-A — Admin Portal & Authentication v0.2.1

## Upgrade
Extract the ZIP into the parent of `Auditor` and overwrite source files. Keep `.env`, Docker volumes, Kubernetes Secrets/PVCs. Back up the database before upgrading. Old `web/src/Extraction.tsx` may remain after an overwrite; it is unused, and may be deleted. Do not run a volume-deleting command.

- Learner: http://localhost:18080/auditor/
- Admin: http://localhost:18080/auditor/admin/
- Kubernetes uses port 18081 via the existing port-forward script.
- Both React applications build separately into the existing Nginx web container (no extra web container). Shared styles are imported from `web/src/style.css`.

## First administrator (no default account)
Docker: `docker compose -p gomsbook-auditor exec api python -m app.admin_cli create admin`
K8s: `kubectl --context docker-desktop -n gomsbook-auditor exec -it deployment/api -- python -m app.admin_cli create admin`
Enter and confirm a unique password of 12–256 characters interactively. Use `reset admin` instead of `create admin` to reset password and invalidate all existing sessions. Use the corresponding infrastructure's database; Compose and K8s are independent.

## Flow
Log in, choose Problem registration & review, select file upload (PDF or XLSX) or direct entry. For direct entry, fill in year, number, subject, body, choices (2–10), answer numbers; a review job is created directly, with a JSON snapshot as source. Verify, edit and save, confirm completeness and approve. Approved data remains in extraction_job until Stage 02 question bank import. Exact duplicate manual submissions reuse the job. Cross-job year/number duplicate resolution is deferred to Stage 02. PDF/XLSX jobs still run asynchronously in Worker.

## API and security
- POST `/auditor/api/v1/admin/auth/login`, GET `/me`, POST `/logout` under the same auth prefix.
- All existing `/auditor/api/v1/extractions` endpoints and new `POST /manual` require an administrator session. Direct navigation to source/export uses the same cookie.
- New `admin_user`, `admin_session` tables auto-created on API startup; schema 0.2.1. Existing extraction data is unchanged. Passwords use salted PBKDF2-HMAC-SHA256, 600,000 iterations. Account lock after five failed attempts for 15 minutes. Random opaque 256-bit token stored as SHA-256 digest in DB; fixed eight-hour expiry, revoked on logout/reset. HttpOnly, SameSite=Strict, scoped to `/auditor/`; mutating requests require `X-Admin-Request: 1` (no CORS is enabled). Admin API responses no-store.
- Local HTTP only: Compose defaults ADMIN_COOKIE_SECURE=false; K8s local manifest likewise. **Production must use HTTPS and ADMIN_COOKIE_SECURE=true**, plus ingress rate limiting, access controls, audit logging, backups and operational hardening. No learner authentication, MFA, granular roles or self-service password management in this release. Admin CLI access implies trusted container operator privileges.

## Test
Start existing Compose or K8s scripts; create admin account; run `scripts/Test-Admin.ps1 -Port 18080` (18081 for K8s), then `scripts/Test-Extraction.ps1 -Port 18080`. Existing sample extraction tests can modify the database; use development only. Login prompts are interactive. Unit tests: `python -m unittest discover -s tests -v` after `python -m pip install -r tests/requirements.txt`. API guard tests use an injected SQLite engine for isolation, not a MySQL integration test.
