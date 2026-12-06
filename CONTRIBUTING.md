# Contributing

Thanks for considering a contribution to Arya University.

## Before opening a pull request

1. Keep all sample data synthetic and clearly labelled.
2. Never commit secrets, local databases, uploaded documents, access tokens or private institutional data.
3. Keep admissions, financial and governance rules explicit and testable.
4. Add or update backend tests for API, authorization and business-rule changes.
5. Add or update frontend tests for visible behaviour and security-sensitive rendering.
6. Update documentation when an endpoint, workflow, configuration variable or limitation changes.

## Local checks

```bash
cd backend
pip install -r requirements.txt
pytest -q
python -m compileall -q app migrations

cd ../frontend
node --check app.js
node --test test_runner.mjs
node build.mjs
```

## Pull request expectations

Describe the problem, the implementation, the tests executed, migration impact, security/privacy impact and any known limitations. Do not describe an untested capability as complete or production-ready.
