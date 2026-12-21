import json
import logging
import re

from backend.app.schemas.explanation import BiomarkerExplanation
from backend.app.schemas.normal_biomarker import NormalBiomarker
from backend.app.schemas.report import ReportExplanation
from backend.app.services.llm_service import LLMUnavailable, generate_text
from backend.app.services.retriever import retrieve_context
from backend.app.utils.json_utils import clean_json

logger = logging.getLogger(__name__)

DISCLAIMER = (
    "This is educational information, not medical advice. "
    "Please discuss your results with a qualified doctor."
)
DEFAULT_QUESTIONS = [
    "Is this result significant for me, and should the test be repeated?",
    "Could any medicine, diet or recent illness explain this value?",
]


def _fallback(b) -> dict:
    if b.status == "UNKNOWN":
        text = (
            f"{b.test_name} was read as {b.value}, but its reference range "
            "could not be interpreted automatically. Please check it against your report."
        )
    else:
        text = (
            f"Your {b.test_name} of {b.value} is {b.status.lower()} compared with "
            f"the reference range printed on your report ({b.reference_range})."
        )
    return {"explanation": text, "possible_causes": [], "questions_to_ask": DEFAULT_QUESTIONS}


def _strings(value, limit=5) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(v)[:300] for v in value[:limit] if str(v).strip()]


def _llm_explanations(abnormal) -> dict[str, dict]:
    """One LLM call for all abnormal values. The model writes text only; it never
    supplies values, ranges or statuses. Returns {} if anything goes wrong."""
    if not abnormal:
        return {}
    sections = []
    for b in abnormal:
        knowledge = "\n".join(retrieve_context(b.test_name))
        sections.append(
            f"TEST: {b.test_name}\nVALUE: {b.value}\nREFERENCE: {b.reference_range}\n"
            f"STATUS: {b.status}\nKNOWLEDGE:\n{knowledge or 'none'}"
        )
    prompt = (
        "You are a consumer health literacy assistant. For each test below, explain the result "
        "in plain, calm English. Do not diagnose. Do not create fear. Put common and benign "
        "causes first. Use the KNOWLEDGE text only as background.\n\n"
        + "\n\n".join(sections)
        + '\n\nReturn ONLY JSON: {"items": [{"test_name": "...", "explanation": "...", '
        '"possible_causes": ["..."], "questions_to_ask": ["..."]}]}'
    )
    try:
        text = clean_json(generate_text(prompt))
        match = re.search(r"\{.*\}", text, re.S)
        items = json.loads(match.group(0))["items"]
        return {
            str(i["test_name"]).strip().upper(): i
            for i in items
            if isinstance(i, dict) and "test_name" in i
        }
    except (LLMUnavailable, KeyError, TypeError, ValueError) as exc:
        logger.warning("LLM explanations unavailable (%s: %s); using fallback text", type(exc).__name__, exc)
        return {}


def generate_report_explanations(biomarkers) -> ReportExplanation:
    normal = [b for b in biomarkers if b.status == "NORMAL"]
    abnormal = [b for b in biomarkers if b.status != "NORMAL"]
    high = sum(b.status == "HIGH" for b in abnormal)
    low = sum(b.status == "LOW" for b in abnormal)
    unknown = len(abnormal) - high - low

    llm = _llm_explanations([b for b in abnormal if b.status != "UNKNOWN"])
    attention = []
    for b in abnormal:
        item = llm.get(b.test_name.upper())
        base = _fallback(b)
        explanation = str(item.get("explanation", "")).strip() if item else ""
        attention.append(
            BiomarkerExplanation(
                test_name=b.test_name,
                value=b.value,
                reference_range=b.reference_range,
                status=b.status,
                explanation=explanation or base["explanation"],
                possible_causes=_strings(item.get("possible_causes")) if item else [],
                questions_to_ask=(_strings(item.get("questions_to_ask")) if item else [])
                or base["questions_to_ask"],
                disclaimer=DISCLAIMER,
            )
        )

    summary = f"{len(biomarkers)} values were read from your report: {len(normal)} within range"
    summary += f", {high} high, {low} low" if abnormal else ""
    summary += f", {unknown} could not be checked." if unknown else "."
    if not abnormal:
        summary = f"All {len(biomarkers)} values read from your report are within their reference ranges."

    return ReportExplanation(
        summary=summary,
        normal_count=len(normal),
        high_count=high,
        low_count=low,
        attention_required=attention,
        normal_biomarkers=[
            NormalBiomarker(
                test_name=b.test_name, value=b.value, status=b.status,
                reference_range=b.reference_range,
            )
            for b in normal
        ],
        biomarkers=attention,
    )
