from sqlalchemy.orm import Session

from backend.app.repositories.biomarker_repository import get_by_report
from backend.app.repositories.report_repository import get_report_by_id
from backend.app.schemas.report_detail import ReportDetail, SavedBiomarker


def load_report(db: Session, report_id: str, user_id: str):
    report = get_report_by_id(db, report_id, user_id)
    if report is None:
        return None
    normal, attention = [], []
    for row in get_by_report(db, report_id):
        item = SavedBiomarker(
            test_name=row.test_name,
            value=row.value,
            reference_range=row.reference_range,
            status=row.status,
            explanation=row.explanation,
            possible_causes=row.possible_causes or [],
            questions_to_ask=row.questions_to_ask or [],
            disclaimer=row.disclaimer,
        )
        (normal if row.status.upper() == "NORMAL" else attention).append(item)
    return ReportDetail(
        report_id=report.id,
        summary=report.summary,
        normal_count=len(normal),
        high_count=sum(b.status.upper() == "HIGH" for b in attention),
        low_count=sum(b.status.upper() == "LOW" for b in attention),
        attention_required=attention,
        normal_biomarkers=normal,
        biomarkers=attention,
    )
