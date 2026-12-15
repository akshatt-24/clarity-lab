import re

from backend.app.schemas.biomarker import Biomarker
from backend.app.services.range_analyzer import analyze_range

_NUM = r"(\d+(?:\.\d+)?)"
_HBA1C = re.compile(r"HBA1C\)?\s*[:\-]?\s*" + _NUM, re.I)
_EAG = re.compile(r"ESTIMATED\s+AVERAGE\s+GLUCOSE\s*(?:\(EAG\))?\s*[:\-]?\s*" + _NUM, re.I)


def _make(name, value, unit, reference_range):
    return Biomarker(
        test_name=name,
        value=value,
        unit=unit,
        reference_range=reference_range,
        status=analyze_range(value, reference_range),
    )


def extract_from_text(text: str):
    """Standard adult reference limits are used: HbA1c < 5.7 %, eAG < 116 mg/dL."""
    out = []
    if m := _HBA1C.search(text):
        out.append(_make("HbA1c", m.group(1), "%", "< 5.7"))
    if m := _EAG.search(text):
        out.append(_make("Estimated Average Glucose", m.group(1), "mg/dL", "< 116"))
    return out
