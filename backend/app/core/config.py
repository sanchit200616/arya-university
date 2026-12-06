from pydantic_settings import BaseSettings, SettingsConfigDict
from urllib.parse import urlparse, parse_qs


class Settings(BaseSettings):
    app_name: str = "Arya University"
    environment: str = "development"
    api_prefix: str = "/api/v1"
    database_url: str = "sqlite:///./arya_university_demo.db"
    auto_create_schema: bool = True
    jwt_secret: str = "dev-only-change-this-secret-before-deployment-32chars"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60
    login_rate_limit_attempts: int = 10
    login_rate_limit_window_seconds: int = 900
    redis_url: str | None = None
    trusted_hosts: str = "localhost,127.0.0.1,testserver"
    security_headers_enabled: bool = True
    database_pool_size: int = 10
    database_max_overflow: int = 20
    demo_payment_mode: bool = True
    application_fee: int = 1200
    cors_origins: str = (
        "http://localhost:5173,http://127.0.0.1:5173,"
        "http://localhost:5500,http://127.0.0.1:5500"
    )
    ai_provider: str = "mock"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    ai_semantic_retrieval_enabled: bool = False
    upload_dir: str = "./storage/uploads"
    max_upload_bytes: int = 5 * 1024 * 1024
    bootstrap_admin_email: str | None = None
    bootstrap_admin_password: str | None = None
    bootstrap_admin_name: str = "Arya University Administrator"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )


settings = Settings()


def _is_placeholder_secret(value: str | None) -> bool:
    """Detect known development and example credentials."""
    if not value or not value.strip():
        return True

    normalized = value.strip().lower()

    placeholder_prefixes = (
        "dev-only-",
        "replace-with-",
        "replace-me",
        "change-me",
        "changeme",
        "your-secret",
        "your-password",
        "your-api-key",
        "example-secret",
        "default-password",
    )

    return normalized.startswith(placeholder_prefixes) or normalized in {
        "password",
        "secret",
        "admin",
        "default",
        "test",
    }


def _is_weak_secret(value: str | None, minimum_length: int) -> bool:
    """Reject placeholders and obviously repetitive credentials."""
    if _is_placeholder_secret(value):
        return True

    if value is None:
        return True

    value = value.strip()

    if len(value) < minimum_length:
        return True

    if len(set(value.lower())) < 8:
        return True

    normalized = value.lower()

    # Reject short patterns repeated throughout the credential.
    for size in range(1, min(16, len(normalized) // 2) + 1):
        pattern = normalized[:size]
        repeated = (
            pattern * ((len(normalized) + size - 1) // size)
        )[:len(normalized)]

        if repeated == normalized:
            return True

    return False


def validate_runtime_settings() -> None:
    """Reject unsafe runtime configurations before application startup."""

    environment = settings.environment.strip().lower()

    supported_environments = {
        "development",
        "testing",
        "staging",
        "production",
    }

    if environment not in supported_environments:
        raise RuntimeError(
            "ENVIRONMENT must be development, testing, staging, or production."
        )

    # Security requirements shared by staging and production.
    if environment in {"staging", "production"}:

        if _is_weak_secret(settings.jwt_secret, 32):
            raise RuntimeError(
                "Set a strong, unique JWT_SECRET of at least 32 characters. "
                "Development defaults, placeholders and repetitive secrets "
                "are prohibited."
            )

        if not settings.security_headers_enabled:
            raise RuntimeError(
                "SECURITY_HEADERS_ENABLED must be true in staging and production."
            )

        if settings.auto_create_schema:
            raise RuntimeError(
                "AUTO_CREATE_SCHEMA must be false in staging and production; "
                "apply reviewed Alembic migrations before startup."
            )

        if not settings.demo_payment_mode:
            raise RuntimeError(
                "Live payments are not implemented in this edition. "
                "Keep DEMO_PAYMENT_MODE=true."
            )

        if settings.jwt_algorithm != "HS256":
            raise RuntimeError(
                "This edition supports HS256 only."
            )

        if not 5 <= settings.jwt_expire_minutes <= 120:
            raise RuntimeError(
                "JWT expiry must be between 5 and 120 minutes."
            )

        if (
            not 3 <= settings.login_rate_limit_attempts <= 30
            or not 60 <= settings.login_rate_limit_window_seconds <= 3600
        ):
            raise RuntimeError(
                "Login throttling must allow 3–30 attempts "
                "over a 60–3600 second window."
            )

        if not settings.bootstrap_admin_email:
            raise RuntimeError(
                "Set a bootstrap administrator email."
            )

        if _is_weak_secret(settings.bootstrap_admin_password, 16):
            raise RuntimeError(
                "Set a strong, unique bootstrap administrator password "
                "of at least 16 characters."
            )

        if settings.jwt_secret == settings.bootstrap_admin_password:
            raise RuntimeError(
                "JWT_SECRET and BOOTSTRAP_ADMIN_PASSWORD must be different."
            )

        if (
            not settings.trusted_hosts.strip()
            or "*" in settings.trusted_hosts
        ):
            raise RuntimeError(
                "TRUSTED_HOSTS must contain explicit hostnames."
            )

        if settings.ai_provider not in {"mock", "openai"}:
            raise RuntimeError(
                "AI_PROVIDER must be either mock or openai."
            )

        if (
            settings.ai_provider == "openai"
            or settings.ai_semantic_retrieval_enabled
        ) and _is_placeholder_secret(settings.openai_api_key):
            raise RuntimeError(
                "A valid OPENAI_API_KEY is required when OpenAI "
                "or semantic retrieval is enabled."
            )

    # Additional production-only requirements.
    if environment == "production":

        if not settings.redis_url:
            raise RuntimeError(
                "REDIS_URL is required in production for shared rate limiting."
            )

        redis_parts = urlparse(settings.redis_url)

        if (
            redis_parts.scheme != "rediss"
            or _is_placeholder_secret(redis_parts.password)
        ):
            raise RuntimeError(
                "Production Redis must use rediss:// TLS "
                "and password authentication."
            )

        if not settings.database_url.startswith(
            ("postgresql://", "postgresql+psycopg://")
        ):
            raise RuntimeError(
                "Production requires PostgreSQL; "
                "SQLite is supported for local demonstration only."
            )

        db_parts = urlparse(settings.database_url)
        db_query = parse_qs(db_parts.query)

        if _is_placeholder_secret(db_parts.password):
            raise RuntimeError(
                "Production PostgreSQL requires a non-placeholder password."
            )

        if db_query.get("sslmode", [""])[0] not in {
            "require",
            "verify-ca",
            "verify-full",
        }:
            raise RuntimeError(
                "Production PostgreSQL connections must set "
                "sslmode=require or stronger."
            )

        origins = [
            origin.strip()
            for origin in settings.cors_origins.split(",")
            if origin.strip()
        ]

        if (
            not origins
            or any(
                "*" in origin
                or urlparse(origin).scheme != "https"
                or not urlparse(origin).hostname
                or urlparse(origin).username is not None
                or urlparse(origin).password is not None
                or urlparse(origin).path not in {"", "/"}
                or urlparse(origin).query
                or urlparse(origin).fragment
                for origin in origins
            )
        ):
            raise RuntimeError(
                "Production CORS must use explicit HTTPS origins; "
                "wildcard and plaintext origins are prohibited."
            )