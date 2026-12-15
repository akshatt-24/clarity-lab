import logging

from sqlalchemy.orm import Session

from backend.app.repositories.biomarker_repository import add_many
from backend.app.repositories.report_repository import create_report
from backend.app.services.parser.router import parse_report
from backend.app.services.report_explanation_service import generate_report_explanations
from backend.app.services.validator import validate_biomarkers

logger = logging.getLogger(__name__)


class UnsupportedReportError(Exception):
    pass


def process_report(pdf_path, display_name: str, db: Session, user_id: str):
    biomarkers, _types = parse_report(pdf_path)
    biomarkers = validate_biomarkers(biomarkers)
    if not biomarkers:
        raise UnsupportedReportError(
            "No supported results were found. ClarityLab currently reads text-based "
            "CBC (complete blood count) and HbA1c reports; scanned images are not supported."
        )
    report = generate_report_explanations(biomarkers)

    saved = create_report(db, user_id=user_id, filename=display_name, summary=report.summary)
    add_many(db, saved.id, [*report.attention_required, *report.normal_biomarkers])
    db.commit()
    report.report_id = saved.id
    return report
