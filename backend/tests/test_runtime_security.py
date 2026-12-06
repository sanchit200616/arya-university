import secrets

import pytest

from app.core import config


@pytest.fixture
def secure_settings(monkeypatch):
    values = {
        "environment": "production",
        "jwt_secret": secrets.token_hex(32),
        "jwt_algorithm": "HS256",
        "jwt_expire_minutes": 60,
        "auto_create_schema": False,
        "demo_payment_mode": True,
        "security_headers_enabled": True,
        "database_url": (
            "postgresql+psycopg://demo:SyntheticDbPass2027"
            "@db/demo?sslmode=verify-full"
        ),
        "redis_url": "rediss://:SyntheticRedisPass2027@redis:6379/0",
        "trusted_hosts": "example.com",
        "cors_origins": "https://example.com",
        "bootstrap_admin_email": "admin@example.com",
        "bootstrap_admin_password": secrets.token_hex(24),
        "login_rate_limit_attempts": 10,
        "login_rate_limit_window_seconds": 900,
        "ai_provider": "mock",
        "ai_semantic_retrieval_enabled": False,
        "openai_api_key": None,
    }

    for key, value in values.items():
        monkeypatch.setattr(config.settings, key, value)

    return config.settings


@pytest.mark.parametrize(
    "field,value,error",
    [
        (
            "jwt_secret",
            "dev-only-change-this-secret-before-deployment-32chars",
            "JWT_SECRET",
        ),
        (
            "jwt_secret",
            "replace-with-a-unique-random-secret-at-least-32-characters",
            "JWT_SECRET",
        ),
        ("jwt_secret", "a" * 48, "JWT_SECRET"),
        ("jwt_secret", "abcdefgh" * 6, "JWT_SECRET"),
        ("jwt_secret", "short-secret", "JWT_SECRET"),
        (
            "bootstrap_admin_password",
            "replace-with-a-unique-strong-password",
            "bootstrap administrator password",
        ),
        (
            "bootstrap_admin_password",
            "a" * 24,
            "bootstrap administrator password",
        ),
        (
            "security_headers_enabled",
            False,
            "SECURITY_HEADERS_ENABLED",
        ),
        ("environment", "prodution", "ENVIRONMENT"),
        ("auto_create_schema", True, "AUTO_CREATE_SCHEMA"),
        ("demo_payment_mode", False, "DEMO_PAYMENT_MODE"),
        ("jwt_algorithm", "none", "HS256"),
        ("jwt_expire_minutes", 180, "JWT expiry"),
        ("jwt_expire_minutes", 1, "JWT expiry"),
        ("login_rate_limit_attempts", 100, "Login throttling"),
        ("login_rate_limit_window_seconds", 10, "Login throttling"),
        ("trusted_hosts", "*", "TRUSTED_HOSTS"),
        ("redis_url", None, "REDIS_URL"),
        ("redis_url", "redis://redis:6379/0", "Production Redis"),
        ("redis_url", "rediss://redis:6379/0", "Production Redis"),
        (
            "database_url",
            "sqlite:///demo.db",
            "Production requires PostgreSQL",
        ),
        (
            "database_url",
            "postgresql+psycopg://demo:secret@db/demo?sslmode=require",
            "non-placeholder password",
        ),
        (
            "database_url",
            "postgresql+psycopg://demo:SyntheticDbPass2027@db/demo",
            "sslmode",
        ),
        ("cors_origins", "*", "HTTPS origins"),
        ("cors_origins", "http://example.com", "HTTPS origins"),
        ("cors_origins", "https://example.com/private", "HTTPS origins"),
        ("ai_provider", "unknown", "AI_PROVIDER"),
        ("ai_provider", "openai", "OPENAI_API_KEY"),
        (
            "ai_semantic_retrieval_enabled",
            True,
            "OPENAI_API_KEY",
        ),
    ],
)
def test_rejects_unsafe_production_configuration(
    secure_settings, monkeypatch, field, value, error
):
    monkeypatch.setattr(secure_settings, field, value)

    with pytest.raises(RuntimeError, match=error):
        config.validate_runtime_settings()


def test_accepts_valid_production_configuration(secure_settings):
    config.validate_runtime_settings()


def test_accepts_valid_staging_configuration(
    secure_settings, monkeypatch
):
    monkeypatch.setattr(secure_settings, "environment", "staging")
    monkeypatch.setattr(
        secure_settings, "redis_url", "redis://redis:6379/0"
    )
    monkeypatch.setattr(
        secure_settings, "cors_origins", "http://localhost:5500"
    )

    config.validate_runtime_settings()


def test_staging_rejects_development_jwt(
    secure_settings, monkeypatch
):
    monkeypatch.setattr(secure_settings, "environment", "staging")
    monkeypatch.setattr(
        secure_settings,
        "jwt_secret",
        "dev-only-change-this-secret-before-deployment-32chars",
    )

    with pytest.raises(RuntimeError, match="JWT_SECRET"):
        config.validate_runtime_settings()


def test_staging_rejects_placeholder_admin_password(
    secure_settings, monkeypatch
):
    monkeypatch.setattr(secure_settings, "environment", "staging")
    monkeypatch.setattr(
        secure_settings,
        "bootstrap_admin_password",
        "replace-with-a-unique-strong-password",
    )

    with pytest.raises(RuntimeError, match="bootstrap administrator password"):
        config.validate_runtime_settings()


def test_accepts_local_development_configuration(
    secure_settings, monkeypatch
):
    monkeypatch.setattr(secure_settings, "environment", "development")
    monkeypatch.setattr(secure_settings, "auto_create_schema", True)
    monkeypatch.setattr(
        secure_settings, "database_url", "sqlite:///demo.db"
    )
    monkeypatch.setattr(secure_settings, "redis_url", None)
    monkeypatch.setattr(secure_settings, "bootstrap_admin_password", None)
    monkeypatch.setattr(
        secure_settings,
        "jwt_secret",
        "dev-only-change-this-secret-before-deployment-32chars",
    )

    config.validate_runtime_settings()


def test_rejects_shared_jwt_and_admin_password(
    secure_settings, monkeypatch
):
    monkeypatch.setattr(
        secure_settings,
        "bootstrap_admin_password",
        secure_settings.jwt_secret,
    )

    with pytest.raises(RuntimeError, match="must be different"):
        config.validate_runtime_settings()