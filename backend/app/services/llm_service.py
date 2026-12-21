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


DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"
_SKIP = ("whisper", "guard", "tts", "orpheus", "playai", "embed", "safeguard", "distil")
_groq_model: str | None = None


def pick_groq_model(ids: list[str]) -> str | None:
    """Best general chat model among the ids your Groq account can use."""
    chat = [i for i in ids if not any(w in i.lower() for w in _SKIP)]
    for wanted in (("llama", "70b"), ("llama",), ("gpt-oss",), ("qwen",), ("",)):
        for i in chat:
            if all(w in i.lower() for w in wanted):
                return i
    return None


def _groq_complete(model: str, prompt: str, json_mode: bool = True) -> str:
    kwargs = {"response_format": {"type": "json_object"}} if json_mode else {}
    r = _groq().chat.completions.create(
        model=model, messages=[{"role": "user", "content": prompt}], temperature=0.2, **kwargs
    )
    return r.choices[0].message.content


def _call_groq(prompt: str) -> str:
    """Uses GROQ_MODEL if set; if the model is unavailable, picks one your key can use."""
    global _groq_model
    from groq import BadRequestError, NotFoundError

    model = _groq_model or settings.groq_model or DEFAULT_GROQ_MODEL
    try:
        try:
            return _groq_complete(model, prompt)
        except BadRequestError:  # model without JSON mode
            return _groq_complete(model, prompt, json_mode=False)
    except NotFoundError:
        found = pick_groq_model([m.id for m in _groq().models.list().data])
        if not found or found == model:
            raise
        logger.warning("Groq model %s is unavailable; using %s", model, found)
        _groq_model = found
        return _groq_complete(found, prompt, json_mode=False)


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
            logger.warning("LLM provider %s failed: %s: %s", name, type(exc).__name__, exc)
    raise LLMUnavailable("No LLM provider available")
