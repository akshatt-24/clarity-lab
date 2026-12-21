"""Quick check that your Groq / Gemini key works. Run from the repo root:  python scripts/check_llm.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.app.core.config import settings  # noqa: E402
from backend.app.services import llm_service as llm  # noqa: E402

print("Provider:", settings.llm_provider)
print("GROQ_API_KEY set:", bool(settings.groq_api_key), "| GEMINI_API_KEY set:", bool(settings.gemini_api_key))
if settings.groq_api_key:
    try:
        ids = [m.id for m in llm._groq().models.list().data]
        print("Groq models available to your key:", ", ".join(sorted(ids)))
        print("Will use:", settings.groq_model or llm.pick_groq_model(ids))
    except Exception as exc:
        print(f"Could not list Groq models -> {type(exc).__name__}: {exc}")
for name, key, call in [("groq", settings.groq_api_key, llm._call_groq), ("gemini", settings.gemini_api_key, llm._call_gemini)]:
    if not key:
        continue
    try:
        print(f"{name}: OK ->", call('Reply with the JSON {"ok": true}').strip()[:80])
    except Exception as exc:
        print(f"{name}: FAILED -> {type(exc).__name__}: {exc}")
