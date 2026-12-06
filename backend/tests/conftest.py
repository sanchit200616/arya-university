"""Centralized, isolated test environment for Arya University."""

import os
import secrets
import tempfile
from pathlib import Path

import pytest


# Configure the test environment before importing application modules.
_test_directory = tempfile.TemporaryDirectory(
    prefix="arya_university_tests_"
)

_test_root = Path(_test_directory.name)
_test_database = _test_root / "test.db"
_test_uploads = _test_root / "uploads"

_test_uploads.mkdir(parents=True, exist_ok=True)

os.environ.update({
    "ENVIRONMENT": "development",
    "DATABASE_URL": f"sqlite:///{_test_database.as_posix()}",
    "AUTO_CREATE_SCHEMA": "true",
    "JWT_SECRET": secrets.token_hex(32),
    "JWT_ALGORITHM": "HS256",
    "DEMO_PAYMENT_MODE": "true",
    "AI_PROVIDER": "mock",
    "AI_SEMANTIC_RETRIEVAL_ENABLED": "false",
    "OPENAI_API_KEY": "",
    "REDIS_URL": "",
    "UPLOAD_DIR": str(_test_uploads),
    "BOOTSTRAP_ADMIN_EMAIL": "",
    "BOOTSTRAP_ADMIN_PASSWORD": "",
})

# Import application modules only after test configuration.
from app.main import app
from app.core.config import settings
from app.db.database import Base, engine, SessionLocal
from app.services.catalogue import seed_catalogue
from app.services.knowledge import seed_knowledge

# Prevent accidental execution against the application database.
assert settings.database_url == os.environ["DATABASE_URL"]
assert engine.url.database == _test_database.as_posix()

# Disable external Redis and AI integrations.
settings.redis_url = None
settings.openai_api_key = None

# Initialize schema before test collection.
Base.metadata.create_all(bind=engine)

with SessionLocal() as db:
    seed_catalogue(db)
    seed_knowledge(db)


@pytest.fixture(scope="session", autouse=True)
def isolated_test_environment():
    """Manage temporary test resources for the complete session."""
    yield


def pytest_sessionfinish(session, exitstatus):
    """Release database connections and remove temporary resources."""
    engine.dispose()
    _test_directory.cleanup()