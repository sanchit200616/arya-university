# Arya University frontend

The production-friendly frontend is intentionally dependency-light: static HTML/CSS/JavaScript, so it can be deployed to Vercel immediately without a package installation step. It talks to the FastAPI API through `ARYA_UNIVERSITY_API` (default `http://127.0.0.1:8000/api/v1`).

Local preview: `python -m http.server 5173` from this directory.

## End-to-End Testing

The project includes a Playwright E2E suite covering the real browser journey:

- public homepage and Arya University branding
- programme catalogue and programme detail
- deterministic eligibility flow
- Arya Admission AI interaction
- applicant registration/login
- application creation
- demo payment order creation (no real charge)
- unauthenticated portal protection
- mobile navigation

Install dependencies and Playwright's browser once:

```bash
npm install
npx playwright install chromium
npm run test:e2e
```

The E2E runner starts the FastAPI backend and static frontend automatically when they are not already running. Failed tests retain traces, screenshots, and video for diagnosis.
