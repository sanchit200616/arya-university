<div align="center">
  <img src="frontend/arya-logo.svg" alt="Arya University" width="360" />
  <h1>Arya University</h1>
  <p><strong>AI-Enabled University Platform</strong></p>
  <p>Public Demonstration Edition · v1.0.0</p>
  <p>Admissions · Academics · Student Services · Finance · Procurement · Governance · AI-assisted knowledge workflows</p>
</div>

![Concept artwork of a fictional university campus](frontend/arya-campus-hero.png)

> **Fictional demonstration project.** Arya University is an independent fictional identity created for this public software demonstration. All university, programme, applicant, student, staff, vendor, financial and institutional records must be fictional or synthetic. No real university affiliation, institutional adoption or accreditation is represented. Payment workflows are simulated and do not process or transfer money.

## 1. Project overview

**Arya University — AI-Enabled University Platform** demonstrates a modular university information, admissions, academic and institutional management application. It brings together public programme discovery, applicant workflows, student and academic operations, institutional services, finance and procurement records, governance workflows, and AI-assisted knowledge discovery.

This repository is an engineering and portfolio demonstration, not a certified production university ERP. Its records, policies, fee values, programme details and workflows are illustrative. Do not use it to operate a real institution or process real student, identity, payroll, banking or payment data.

## 2. Major modules

The following capabilities are represented in the current source tree and API. Their depth varies; some are workflow foundations rather than complete integrations.

| Area | Implemented capabilities |
|---|---|
| Public site and admissions | Public programme catalogue, eligibility rules, enquiries, applicant accounts, applications, document intake and admissions-officer workflows |
| Student information | Student profiles, enrolment foundations, attendance, timetables, examinations, grades, transcripts and degree-audit workflows |
| Learning | Course resources, assignments, submissions, quizzes and learning analytics foundations |
| Student services | Library, fee-ledger foundations, notifications, advising, parent/student consent, hostel and transport workflows |
| Research and quality | Research projects, grants, publication register, accreditation-evidence records and outcome-based education foundations |
| Campus operations | Facilities, faculty leave, careers, digital credentials and operational records |
| Governance | Controls, findings, remediation, policy acknowledgement, session revocation and hash-linked audit records |
| Finance | Chart of accounts, balanced double-entry journals, trial balance, general ledger, management statements and bank-line reconciliation workflow |
| Procurement | Vendor due diligence, tenders, bids, purchase orders, receipts, invoice matching, contracts and simulated payment records |
| AI and knowledge | Ranked lexical retrieval, optional chunk-level semantic retrieval, source citations, relevance-floor abstention, retrieval telemetry and evaluation registries |
| Global academic catalogue | Subject taxonomy and provider-submitted offerings with country, qualification, credit, fee, source-evidence and review metadata |

The global catalogue's seeded taxonomy is a discovery aid, not an exhaustive worldwide course inventory. Provider submissions are not automatically accredited or recognised. A platform review does not establish national accreditation, professional recognition or credit transfer.

## 3. Architecture overview

```mermaid
flowchart TB
  A[Applicants · Students · Faculty · Officers · Administrators]
  F[Static browser frontend<br/>HTML · CSS · JavaScript]
  API[FastAPI REST API]
  AUTH[JWT authentication · role checks · session revocation]
  DOM[Admissions · SIS · LMS · Finance · Procurement · Governance]
  SVC[Domain services · documents · catalogue · demo payments · knowledge]
  DB[(SQLAlchemy<br/>SQLite local demo / PostgreSQL deployment target)]
  AI[Lexical retrieval · optional semantic embeddings / hosted AI]
  A --> F --> API --> AUTH --> DOM --> SVC --> DB
  SVC --> AI
```

- **Frontend:** static HTML, CSS and JavaScript; no frontend framework is required to run the app.
- **Backend:** FastAPI, Pydantic, SQLAlchemy and Uvicorn.
- **Persistence:** SQLAlchemy models and Alembic migrations; SQLite is used for local demonstrations, PostgreSQL is the deployment target.
- **Supporting services:** Redis can provide shared rate limiting; Docker Compose includes PostgreSQL and Redis for a single-host demonstration/staging stack.
- **AI:** mock provider by default; optional OpenAI-compatible provider and embedding-backed semantic retrieval require explicit configuration and may incur provider charges.

AI output is advisory. It must not make binding admissions, grading, disciplinary, scholarship or financial decisions. Semantic retrieval is optional and restricted to published public knowledge articles in this edition; multilingual quality and citation correctness have not been independently benchmarked.

## 4. Repository structure

```text
Arya-University-Public-Demo-v1.0.0/
├── backend/
│   ├── app/                 # API, models, schemas, services and configuration
│   ├── migrations/          # Alembic migration history
│   ├── scripts/             # API smoke journey and backend utilities
│   ├── tests/               # Backend automated tests
│   ├── storage/uploads/     # Empty runtime upload directory (.gitkeep only)
│   └── requirements.txt
├── frontend/
│   ├── modules/             # Ordered domain scripts and route rendering
│   ├── styles.css
│   ├── index.html
│   ├── e2e/                 # Playwright browser journeys
│   └── package.json
├── docs/                    # Deployment, security, AI, catalogue and test docs
├── scripts/                 # Verification runner and PostgreSQL backup helper
├── docker-compose.yml
└── .github/workflows/ci.yml
```

## 5. Prerequisites

- Python 3.12 or newer (the backend Docker image and CI use Python 3.12).
- Node.js 22 and npm (frontend tests/build and optional browser E2E).
- Git.
- Optional: Docker Engine with the Compose plugin.
- Optional: PostgreSQL and Redis for integration/staging deployment.

## 6. Local setup

### Backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

On Windows, copy `.env.example` to `.env` using File Explorer or `Copy-Item .env.example .env`. The local example uses a disposable SQLite database, enables local schema creation and leaves Redis unset so the development-only in-process limiter is used. Never reuse the development JWT secret outside local development.

Interactive API documentation: `http://127.0.0.1:8000/docs`.

### Frontend

In another terminal:

```bash
cd frontend
python -m http.server 5500
```

Open `http://127.0.0.1:5500`. The default API base is `http://127.0.0.1:8000/api/v1`. For a different API host, set `window.ARYA_UNIVERSITY_API` before the domain scripts load in `frontend/index.html`.

## 7. Environment configuration

- Backend local settings: `backend/.env.example` (copy to `backend/.env`).
- Docker staging settings: `.env.docker.example` (copy to `.env.docker`).
- `.env`, `.env.docker` and other local environment files are ignored by Git; only the safe examples are intended to be committed.
- `AI_PROVIDER=mock` is the default. Set a provider key only when deliberately testing the optional hosted integration.
- Local `REDIS_URL` is intentionally unset. Production-like deployments require a protected Redis service; production configuration enforces TLS and password authentication.
- Never commit real credentials, API keys, certificates, database URLs containing passwords or personal data.

## 8. Database initialization and migrations

For local demonstration, `AUTO_CREATE_SCHEMA=true` creates tables in the disposable SQLite database when the API starts. To exercise migrations on a clean database:

```bash
cd backend
# macOS/Linux example
DATABASE_URL=sqlite:///./migration-check.db AUTO_CREATE_SCHEMA=false alembic upgrade head
```

PowerShell equivalent:

```powershell
$env:DATABASE_URL = "sqlite:///./migration-check.db"
$env:AUTO_CREATE_SCHEMA = "false"
alembic upgrade head
```

The initial migration is a baseline for a clean database. Do not apply it blindly to an existing database; back up and compare schemas before any migration or stamping decision. Production configuration requires migration-managed schema and PostgreSQL.

## 9. Docker setup

```bash
cp .env.docker.example .env.docker
# Edit .env.docker: replace all password/secret placeholders with unique random values.
docker compose --env-file .env.docker config
docker compose --env-file .env.docker up --build
```

The stack exposes the frontend at `http://localhost:5500` and API at `http://localhost:8000`. It starts PostgreSQL and Redis, applies Alembic migrations before API startup and uses simulated payment mode. This is a single-host demonstration/staging topology, not a highly available or certified production deployment. The example values are placeholders, not usable credentials.

## 10. Tests and verification commands

Backend:

```bash
cd backend
python -m compileall -q app migrations
pytest -q
```

Frontend:

```bash
cd frontend
npm test
node --test test_runner.mjs
node build.mjs
```

Browser E2E (requires installed browser dependencies):

```bash
cd frontend
npm ci
npx playwright install chromium
npm run test:e2e
```

Layered repository verification:

```bash
python scripts/verify_all.py
```

Optional checks may be skipped if Docker, Playwright, PostgreSQL, Bandit or pip-audit are unavailable. Skipped or timed-out checks are not passes. The verification runner writes timestamped reports under `test-reports/`, which are intentionally ignored by Git.

## 11. Demo accounts and payments

No shared demo administrator password or pre-seeded login credential is published. Create an applicant through the registration screen. An administrator account can be provisioned only by explicitly configuring bootstrap credentials in a local or staging environment; do not publish those credentials.

**Payments are simulated only.** Demo payment records are internal demonstration records. No payment gateway, bank transfer, card charge, settlement or refund is performed. Do not enter real payment details.

## 12. Security, privacy and edition boundary

- All records in the public demonstration must be synthetic and clearly fictional.
- Do not upload real Aadhaar, PAN, passport, marksheets, identity documents, student records, staff records or other personal data.
- Do not connect this edition to private institutional or estate databases, credentials, networks or service endpoints.
- The public edition contains no private institutional or estate implementation switch. Keep private systems in separate repositories, environments, credentials and data stores.
- Password hashing, JWT issuer/audience claims, token-version revocation, request security headers, configurable rate limiting and production startup gates are implemented; they do not constitute an independent security audit.
- Malware scanning/quarantine, MFA/passkeys/SSO, complete object-level authorization verification, external immutable audit anchoring, managed secret rotation, monitoring, penetration testing and privacy/legal review remain incomplete.
- Financial ORM models still require fixed-precision monetary migration and stronger period-close/reconciliation controls before real accounting use.

See [`docs/SECURITY_POSTURE.md`](docs/SECURITY_POSTURE.md) and [`SECURITY.md`](SECURITY.md).

## 13. Known limitations

- This is not production-certified, independently audited or verified for use by a real university.
- The global academic taxonomy is not an exhaustive or authoritative global course database.
- Provider course submissions and accreditation evidence require independent authoritative verification; listing review does not confer accreditation.
- Hosted AI/semantic retrieval has no published multilingual accuracy benchmark in this release.
- The demo payment flow does not process money.
- Some finance, procurement, campus and student-service areas are workflow foundations; external banking, payroll, identity, regulator, LMS and service-provider integrations are not implied.
- Full authorization/IDOR coverage, malware quarantine, full browser E2E evidence, PostgreSQL restore drills, load testing and independent penetration testing remain necessary before any real-world pilot.

## 14. Screenshots and demo media

No genuine application screenshots are included in this release yet. Capture screenshots from the running application using synthetic accounts and records, then add the originals under `screenshots/` with short captions. The campus image above is conceptual artwork, not a photograph of a real Arya University campus. Do not add mockups or fabricated screenshots as evidence of implemented functionality.

## 15. Contributions

Read [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a pull request. Keep changes scoped, add or update tests, preserve the synthetic-data boundary, and do not include secrets or personal data. See [`SECURITY.md`](SECURITY.md) for vulnerability reporting guidance.

## 16. License

**No license is declared in this repository.** All rights are reserved by default under applicable copyright law; public visibility does not grant permission to reuse, modify or redistribute the code. Add a license only after the project owner makes an explicit licensing decision.

---

**Arya University — AI-Enabled University Platform**  
**Public Demonstration Edition · v1.0.0**
