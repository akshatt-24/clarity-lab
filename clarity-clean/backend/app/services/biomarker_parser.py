import re

from backend.app.schemas.biomarker import Biomarker
from backend.app.services.range_analyzer import analyze_range

# Canonical display name -> accepted spellings (matched case-insensitively at line start).
PARAMETERS = {
    "Haemoglobin": ["Haemoglobin", "Hemoglobin"],
    "Total W.B.C. Count": ["Total W.B.C. Count"],
    "Polymorphs": ["Polymorphs"],
    "Lymphocytes": ["Lymphocytes"],
    "Eosinophils": ["Eosinophils"],
    "Monocytes": ["Monocytes"],
    "Basophils": ["Basophils"],
    "Platelet Count": ["Platelet Count"],
    "RBC Count": ["RBC Count"],
    "Packed cell volume(PCV)": ["Packed cell volume(PCV)"],
    "M.C.V.": ["M.C.V."],
    "M.C.H.": ["M.C.H."],
    "M.C.H.C.": ["M.C.H.C."],
    "RBC Distribution Width -CV (RDW-CV)": ["RBC Distribution Width -CV (RDW-CV)"],
    "RDW-SD": ["RDW-SD"],
    "PDW": ["PDW"],
    "MPV": ["MPV"],
    "P-LCR": ["P-LCR"],
    "PCT": ["PCT"],
    "IG": ["IG"],
}
_ALIASES = {a.lower(): canon for canon, names in PARAMETERS.items() for a in names}
# Longest first so "M.C.H.C." wins over "M.C.H.".
_ROW = re.compile(
    r"^(" + "|".join(re.escape(a) for a in sorted(_ALIASES, key=len, reverse=True)) + r")(?=\s)",
    re.I,
)
_NUMBER = re.compile(r"\d+(?:\.\d+)?")


def is_biomarker_row(line: str) -> bool:
    return bool(_ROW.match(line.strip()))


def parse_biomarker_row(line: str):
    line = line.strip()
    m = _ROW.match(line)
    if not m:
        return None
    tokens = line[m.end():].split()
    flag = None
    if tokens and tokens[0].upper() in {"H", "L"}:
        flag = tokens[0].upper()
        tokens = tokens[1:]
    if len(tokens) < 3 or not _NUMBER.fullmatch(tokens[0].replace(",", "")):
        return None  # explanatory text, not a result row
    value, rest = tokens[0], tokens[1:]
    if re.match(r"[\d<>≤≥]", rest[0]) and re.search(r"[A-Za-zµ%]", rest[-1]):
        unit, reference_range = rest[-1], " ".join(rest[:-1])   # "150 - 410 thou/µL"
    else:
        unit, reference_range = rest[0], " ".join(rest[1:])     # "g/dL 12.5 - 18"
    return Biomarker(
        test_name=_ALIASES[m.group(1).lower()],
        value=value,
        unit=unit,
        reference_range=reference_range,
        flag=flag,
        status=analyze_range(value, reference_range),
    )
