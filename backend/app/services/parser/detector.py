import re
from enum import Enum


class ReportType(str, Enum):
    CBC = "cbc"
    HBA1C = "hba1c"
    LIPID = "lipid"
    THYROID = "thyroid"
    LIVER = "liver"
    KIDNEY = "kidney"


KEYWORDS = {
    ReportType.CBC: ["Haemoglobin", "Hemoglobin", "Platelet Count", "RBC Count",
                     "Total W.B.C. Count", "M.C.V.", "M.C.H.", "M.C.H.C.", "RDW", "PDW", "MPV"],
    ReportType.HBA1C: ["HBA1C", "GLYCOSYLATED", "ESTIMATED AVERAGE GLUCOSE"],
    ReportType.LIPID: ["CHOLESTEROL", "HDL", "LDL", "TRIGLYCERIDES", "VLDL"],
    ReportType.THYROID: ["TSH", "T3", "T4", "FREE T4"],
    ReportType.LIVER: ["SGOT", "SGPT", "AST", "ALT", "BILIRUBIN", "ALBUMIN"],
    ReportType.KIDNEY: ["CREATININE", "UREA", "BUN", "URIC ACID"],
}
# Minimum distinct keywords needed before a type counts as present.
MIN_SCORE = {ReportType.CBC: 3, ReportType.HBA1C: 1}


def _score(text: str, keywords) -> int:
    # Whole-token match, so "ALT" does not match inside "HEALTH".
    return sum(
        1 for k in keywords
        if re.search(r"(?<![A-Z0-9])" + re.escape(k.upper()) + r"(?![A-Z0-9])", text)
    )


def detect_report_types(text: str) -> list[ReportType]:
    """Every report type found in the text (a PDF may hold several panels)."""
    text = text.upper()
    return [t for t, kw in KEYWORDS.items() if _score(text, kw) >= MIN_SCORE.get(t, 2)]
