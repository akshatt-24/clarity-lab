import logging
from functools import lru_cache

from backend.app.core.config import settings

logger = logging.getLogger(__name__)


class LLMUnavailable(RuntimeError):
    pass


@lru_cache
def _groq():
    from groq import Groq
    return Groq(api_key=settings.groq_api_key, timeout=30)


@lru_cache
def _gemini():
    from google import genai
    return genai.Client(api_key=settings.gemini_api_key)


def _call_groq(prompt: str) -> str:
    r = _groq().chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return r.choices[0].message.content


def _call_gemini(prompt: str) -> str:
    return _gemini().models.generate_content(model="gemini-2.5-flash", contents=prompt).text


def generate_text(prompt: str) -> str:
    """Tries the preferred provider first, then the other one. Raises LLMUnavailable."""
    providers = [("groq", settings.groq_api_key, _call_groq),
                 ("gemini", settings.gemini_api_key, _call_gemini)]
    providers.sort(key=lambda p: p[0] != settings.llm_provider)
    for name, key, call in providers:
        if not key:
            continue
        try:
            return call(prompt)
        except Exception as exc:
            logger.warning("LLM provider %s failed: %s", name, type(exc).__name__)
    raise LLMUnavailable("No LLM provider available")
