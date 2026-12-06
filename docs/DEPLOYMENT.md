# Arya University Public Demonstration Application — Run, Test and Deployment


## 0. Docker staging quick start

1. Copy `.env.docker.example` to `.env.docker` and set unique passwords/secrets.
2. Run `docker compose --env-file .env.docker up --build`.
3. Open `http://localhost:5500`; API docs are at `http://localhost:8000/docs`.
4. This compose stack is a **staging/demo** deployment: it uses demo payments and illustrative university data. It is not configured for real applicants or payments.

## 1. Local run (Windows PowerShell)

```powershell
cd backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env: use the local placeholder JWT secret only for development; bootstrap credentials are optional locally
python -m uvicorn app.main:app --reload --port 8000
```

In a second terminal:

```powershell
cd frontend
py -3 -m http.server 5500
```

Open `http://127.0.0.1:5500`. API documentation is at `http://127.0.0.1:8000/docs`.

## 2. Optional LLM-backed Arya Admission AI

The assistant always has a deterministic local fallback. To enable the optional OpenAI-compatible hosted chat integration, set `AI_PROVIDER=openai`, `OPENAI_API_KEY` and `OPENAI_MODEL` in the backend environment. The assistant retrieves matching public knowledge articles and includes them as context. Do not put provider keys in frontend code. The model integration is best-effort; if the provider is unavailable, the local response is returned.

## 3. Test and build

```powershell
cd backend
pytest -q
cd ..\frontend
node --check app.js
npm test
npm run build
```

The Playwright browser suite is separate: install browser binaries with `npx playwright install chromium`, then run `npm run test:e2e` with the backend and frontend running. GitHub Actions now runs this suite in a dedicated job and uploads HTML reports/traces. Confirm the workflow result before claiming browser E2E has passed. Do not treat unit/contract tests as a substitute for the full browser journey.

## 4. Deployment topology

- Deploy `backend` as a managed Python container. Use PostgreSQL (not SQLite) for multi-user production workloads and managed object storage for uploads.
- Deploy `frontend` as a static site. Set `window.ARYA_UNIVERSITY_API` in `frontend/app.js` to the deployed API base URL, e.g. `https://api.example.edu/api/v1`, and configure SPA fallback to `index.html`.
- Set exact frontend origins in `CORS_ORIGINS`; do not use wildcard CORS with credentials.
- Set `ENVIRONMENT=production`, a unique random `JWT_SECRET` (32+ characters), and bootstrap credentials through the host's secret manager. Keep `DEMO_PAYMENT_MODE=true`; this edition deliberately refuses to enable live payments.
- Put uploaded files in private object storage, scan files for malware, enforce MIME/content validation, define retention policies and use signed download URLs. Current local file storage is for development/demo only.
- Use HTTPS, backups, monitoring, rate limiting, email/SMS delivery provider, database migrations, privacy notices and incident response before accepting real applicant data.

## 5. Important production gates

This repository is a deployable public demonstration / staging application, not yet an institution-ready production admissions service. Programme fees, policies, deadlines, sample faculty and research entries are explicitly illustrative. Placement outcomes are intentionally shown as unpublished rather than fabricated. Faculty entries are demo placeholders. International credential equivalency, visa checks, OCR, Aadhaar or other identity verification, payment gateway processing, email/SMS delivery, and institutional SIS/ERP integrations are not implemented. The LLM assistant is optional and is not allowed to make binding admissions decisions.

Do not use the demonstration application to collect real identity documents or payments until the production gates above are completed and independently reviewed.


## 6. Document intake hardening (v2.1)

- Uploads are checked against file signatures, not just filename extensions.
- If ClamAV (`clamscan` or `clamdscan`) is installed on the backend host, uploads are scanned before the document record is accepted. If ClamAV is absent, the scan state is explicitly `NOT_SCANNED`.
- Optional text extraction: `pymupdf` for PDF, `Pillow` + `pytesseract` + the Tesseract system binary for image OCR, and `python-docx` for DOCX.
- The applicant and authorized officer can inspect the extracted text and scan state. The officer can download documents through an authenticated route.
- OCR and a malware scan do not establish identity, issuing authority, academic credential equivalency, signature validity or document authenticity. Aadhaar verification requires an approved UIDAI-authorized integration and applicable consent/legal basis; none is included.
- Do not expose the upload directory as a public static folder. In production, move files to private object storage, add retention/consent controls, and use a dedicated malware scanning service.

## 7. Remaining external production integrations

This build deliberately does not fake integrations requiring third-party credentials, institutional authority or legal approvals. Configure and independently test: an approved payment gateway with signed webhooks; an authorized identity/document verification provider; a managed email/SMS provider; institutional ERP/SIS; and any external credential equivalency service. The optional hosted LLM is advisory only and must not make binding admission decisions.

## v3.6.0 deployment notes

The application performs an additive startup migration for the two parent-consent timestamps when upgrading an existing database. Back up the database before deploying any new version. New SIS, LMS, library and finance tables are created through SQLAlchemy metadata; for regulated or high-availability environments, replace startup `create_all` evolution with reviewed Alembic migrations before production.

New API areas: `/sis/faculty-assignments`, `/sis/timetable`, `/parents/links`, `/parents/me`, `/lms/resources`, `/library/catalogue`, `/library/loans`, `/finance/fee-accounts`, and `/finance/my-fees`.

Do not accept real fees through `/finance/.../record-payment`: it is a staff-entered ledger adjustment, not a payment gateway or settlement integration. Parent access requires institution verification and consent from both the parent and student. Faculty attendance, assessment and LMS resource operations are course-assignment scoped.


## v6 release notes

The v6 API adds `/api/v1/v6/student/overview`, `/api/v1/v6/student/calendar`, `/api/v1/v6/admin/operations-overview`, and `/api/v1/v6/courses/{course_id}/learning-analytics`, plus notification read actions. These endpoints require the documented authenticated roles and use existing records; they do not manufacture missing academic data. See `V6_MIGRATION.md` before upgrading an existing database to apply the quiz-attempt uniqueness index after duplicate review.

## Alembic-managed schema lifecycle

New staging deployments run `alembic upgrade head` before the API process starts. The Alembic configuration is in `backend/alembic.ini`; the root `alembic.ini` supports running commands from the repository root. For a fresh local database, use:

```bash
cd backend
AUTO_CREATE_SCHEMA=false DATABASE_URL=sqlite:///./arya-university-migrated.db alembic upgrade head
AUTO_CREATE_SCHEMA=false DATABASE_URL=sqlite:///./arya-university-migrated.db uvicorn app.main:app --reload --port 8000
```

`AUTO_CREATE_SCHEMA=true` remains the convenience default for a disposable local demo database. Production must set it to false and apply reviewed migrations as a deployment step. The initial migration is a baseline for a clean database. **Do not run it blindly against a pre-existing database.** Back up the database, compare its schema with the baseline, and only then use an explicitly reviewed `alembic stamp` procedure where appropriate. A small compatibility path remains only for local demo databases when `AUTO_CREATE_SCHEMA=true`; migration-managed staging/production deployments do not run those startup mutations.

## Readiness and correlation

- `GET /healthz` reports process-level health.
- `GET /readyz` performs a lightweight database query and returns HTTP 503 when the database cannot be reached.
- API responses include `X-Request-ID`; a valid caller-provided correlation ID is echoed, otherwise one is generated.

## Password baseline

Public registration and staff provisioning enforce a minimum 12-character password containing uppercase, lowercase and numeric characters. This is a baseline only; production should add MFA/passkeys/SSO, breached-password screening, a secure password reset flow and central identity lifecycle management.


## Global academic catalogue

The public Global Courses page (`#/global-courses`) browses a seeded taxonomy of 151 subject families across 12 broad domains. It is a discovery taxonomy, not a claim that every subject is a currently offered, accredited course. Provider-specific offerings are submitted for review and remain unverified until authoritative evidence and jurisdictional checks are completed. See `docs/GLOBAL_ACADEMIC_CATALOGUE.md`.

## Optional semantic knowledge retrieval

Set `AI_PROVIDER=openai`, `OPENAI_API_KEY`, `AI_SEMANTIC_RETRIEVAL_ENABLED=true` and `OPENAI_EMBEDDING_MODEL` to enable provider-backed semantic retrieval. Run the admin indexing endpoint after knowledge content changes. Without an embedding provider/key and indexed articles, the application reports semantic retrieval as unavailable and retains lexical fallback. See `docs/AI_SEMANTIC_RETRIEVAL.md`.


## Production hardening gates (current edition)

- PostgreSQL is required for production; SQLite is for local development only.
- Redis is required for shared login and AI rate limits across workers. The in-memory limiter is development-only.
- Set `REDIS_URL`, explicit `TRUSTED_HOSTS`, explicit HTTPS `CORS_ORIGINS`, a unique high-entropy `JWT_SECRET`, and `AUTO_CREATE_SCHEMA=false`.
- Live payment processing is **not implemented**. Keep `DEMO_PAYMENT_MODE=true`; production startup intentionally refuses to disable demo mode until a real gateway integration with signed webhook verification, idempotency and reconciliation is implemented and audited.
- Use a TLS-terminating reverse proxy or managed ingress. Do not expose PostgreSQL or Redis publicly.
- The API container runs as a non-root user. Store secrets outside the repository and rotate them through the deployment secret manager.
- Run migrations as a controlled release step, not concurrently from multiple replicas. The compose file is a single-host staging reference, not a highly available production topology.

### Backups and recovery

Use `scripts/backup-postgres.sh` with a least-privilege backup account and protected destination. The script creates a compressed custom-format dump, checksum and timestamped file. Copy backups off-host to encrypted object storage with retention/object-lock controls. Periodically restore into an isolated PostgreSQL instance and record measured RPO/RTO. A successful dump alone is not proof of recoverability.

### Still required before a real institutional pilot

Independent penetration test; MFA/SSO rollout; authorization matrix tests for every sensitive endpoint; tested restore and failover; PostgreSQL load/concurrency testing; centralized logs/metrics/alerts; incident response exercise; privacy impact/legal review; and an audited live-payment integration if real funds are ever accepted.
