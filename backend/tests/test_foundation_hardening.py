from pathlib import Path
import os
import subprocess
import sys
import secrets
import pytest
from pydantic import ValidationError

from app.schemas.api import RegisterIn, StaffCreateIn
from app.core.config import Settings, validate_runtime_settings
from app.main import readyz


def test_registration_password_policy_requires_length_and_character_classes():
    RegisterIn(email="strong@example.com", password="StrongPassword123", full_name="Strong User")
    with pytest.raises(ValidationError):
        RegisterIn(email="weak@example.com", password="password123", full_name="Weak User")
    with pytest.raises(ValidationError):
        StaffCreateIn(email="staff@example.com", password="short", full_name="Staff User")


def test_readiness_probe_confirms_database():
    assert readyz()["status"] == "ready"


def test_production_rejects_automatic_schema_creation(monkeypatch):
    import app.core.config as config
    monkeypatch.setattr(config, "settings", Settings(environment="production", auto_create_schema=True, jwt_secret=secrets.token_hex(32), demo_payment_mode=False, database_url="postgresql+psycopg://u:p@localhost/db", cors_origins="https://example.com"))
    with pytest.raises(RuntimeError, match="AUTO_CREATE_SCHEMA"):
        config.validate_runtime_settings()


def test_alembic_baseline_upgrades_a_clean_sqlite_database(tmp_path):
    database = tmp_path / "migration-smoke.db"
    backend = Path(__file__).resolve().parents[1]
    env = os.environ.copy()
    env["DATABASE_URL"] = f"sqlite:///{database.as_posix()}"
    result = subprocess.run([sys.executable, "-m", "alembic", "-c", "alembic.ini", "upgrade", "head"], cwd=backend, env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    from sqlalchemy import create_engine, inspect
    engine = create_engine(env["DATABASE_URL"])
    names = set(inspect(engine).get_table_names())
    assert "users" in names and "governance_findings" in names and "finance_bank_lines" in names
    assert "alembic_version" in names
    engine.dispose()
