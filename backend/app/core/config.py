"""Central configuration, read from environment variables (and a .env file)."""
import base64
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[3]
load_dotenv(ROOT_DIR / ".env")


def _csv(value: str) -> list[str]:
    return [v.strip().rstrip("/") for v in value.split(",") if v.strip()]


def clerk_issuer_from_key(publishable_key: str) -> str:
    """A Clerk publishable key is base64 of '<frontend-api-host>$'. Returns https://<host> or ''."""
    try:
        encoded = publishable_key.strip().split("_", 2)[2]
        host = base64.b64decode(encoded + "=" * (-len(encoded) % 4)).decode().rstrip("$")
        return f"https://{host}" if "." in host else ""
    except Exception:
        return ""


def _clerk_issuer() -> str:
    # The publishable key is the same one the frontend uses, so it cannot point at the wrong app.
    from_key = clerk_issuer_from_key(os.getenv("CLERK_PUBLISHABLE_KEY", ""))
    if from_key:
        return from_key
    explicit = os.getenv("CLERK_ISSUER", "").strip().rstrip("/")
    return explicit if not explicit or explicit.startswith("http") else f"https://{explicit}"


class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./claritylab.db")
    cors_origins: list[str] = _csv(os.getenv("CORS_ORIGINS", "http://localhost:3000"))

    # Clerk: issuer looks like https://<your-instance>.clerk.accounts.dev
    clerk_issuer: str = _clerk_issuer()
    # Local development only: skip auth and use a fixed dev user.
    auth_disabled: bool = os.getenv("AUTH_DISABLED", "false").lower() == "true"

    qdrant_url: str = os.getenv("QDRANT_URL", "http://localhost:6333")
    qdrant_api_key: str | None = os.getenv("QDRANT_API_KEY") or None

    llm_provider: str = os.getenv("LLM_PROVIDER", "groq").lower()
    groq_api_key: str | None = os.getenv("GROQ_API_KEY") or None
    groq_model: str | None = os.getenv("GROQ_MODEL") or None
    gemini_api_key: str | None = os.getenv("GEMINI_API_KEY") or None

    max_upload_mb: int = int(os.getenv("MAX_UPLOAD_MB", "5"))
    sql_echo: bool = os.getenv("SQL_ECHO", "false").lower() == "true"


settings = Settings()
