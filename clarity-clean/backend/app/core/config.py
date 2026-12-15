"""Central configuration, read from environment variables (and a .env file)."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[3]
load_dotenv(ROOT_DIR / ".env")


def _csv(value: str) -> list[str]:
    return [v.strip().rstrip("/") for v in value.split(",") if v.strip()]


class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./claritylab.db")
    cors_origins: list[str] = _csv(os.getenv("CORS_ORIGINS", "http://localhost:3000"))

    # Clerk: issuer looks like https://<your-instance>.clerk.accounts.dev
    clerk_issuer: str = os.getenv("CLERK_ISSUER", "").rstrip("/")
    # Local development only: skip auth and use a fixed dev user.
    auth_disabled: bool = os.getenv("AUTH_DISABLED", "false").lower() == "true"

    qdrant_url: str = os.getenv("QDRANT_URL", "http://localhost:6333")
    qdrant_api_key: str | None = os.getenv("QDRANT_API_KEY") or None

    llm_provider: str = os.getenv("LLM_PROVIDER", "groq").lower()
    groq_api_key: str | None = os.getenv("GROQ_API_KEY") or None
    gemini_api_key: str | None = os.getenv("GEMINI_API_KEY") or None

    max_upload_mb: int = int(os.getenv("MAX_UPLOAD_MB", "5"))
    sql_echo: bool = os.getenv("SQL_ECHO", "false").lower() == "true"


settings = Settings()
