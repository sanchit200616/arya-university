# Arya University verification suite

Run from the repository root:

```bash
python scripts/verify_all.py
```

The runner executes Python compilation, the complete backend pytest suite,
frontend syntax/unit/build checks, a clean Alembic migration and an API smoke
journey. It also runs optional Playwright, Docker Compose, Bandit, pip-audit and
PostgreSQL checks when dependencies/configuration are available.

Optional checks are **SKIPPED** when prerequisites are absent; skipped checks
are never counted as passes. Timeouts are inconclusive, not passes.

```bash
python scripts/verify_all.py --backend-timeout 900
python scripts/verify_all.py --skip-backend --skip-e2e --skip-docker
TEST_POSTGRES_URL='postgresql+psycopg://user:password@localhost:5432/arya_university_test' python scripts/verify_all.py
```

Reports are written to `test-reports/<UTC timestamp>/` as HTML, Markdown,
JSON and JUnit XML. Use a disposable PostgreSQL database: migration checks
change its schema. Never run destructive checks against production data.

This suite does not replace independent penetration testing, restore drills,
provider sandbox validation or institutional acceptance testing.
