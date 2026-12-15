import logging

from backend.app.services.cbc_parser_core import extract_from_text as parse_cbc
from backend.app.services.cbc_parser_core import extract_text
from backend.app.services.parser.detector import ReportType, detect_report_types
from backend.app.services.parser.hba1c_parser import extract_from_text as parse_hba1c

logger = logging.getLogger(__name__)

SUPPORTED = {ReportType.CBC: parse_cbc, ReportType.HBA1C: parse_hba1c}


def parse_report(pdf_path):
    """Returns (biomarkers, detected_types). Runs every supported parser the report needs."""
    text = extract_text(pdf_path)
    types = detect_report_types(text)
    logger.info("Detected report types: %s", [t.value for t in types])
    biomarkers = []
    for report_type in types:
        if report_type in SUPPORTED:
            biomarkers.extend(SUPPORTED[report_type](text))
    return biomarkers, types
