from sqlalchemy.orm import Session

from backend.app.models.biomarker import Biomarker
from backend.app.models.report import Report


def add_many(db: Session, report_id: str, biomarkers) -> None:
    """Adds rows without committing; the caller commits the whole report at once."""
    for b in biomarkers:
        db.add(
            Biomarker(
                report_id=report_id,
                test_name=b.test_name,
                value=float(b.value),
                reference_range=b.reference_range,
                status=b.status,
                explanation=getattr(b, "explanation", None),
                possible_causes=getattr(b, "possible_causes", None),
                questions_to_ask=getattr(b, "questions_to_ask", None),
                disclaimer=getattr(b, "disclaimer", None),
            )
        )


def get_by_report(db: Session, report_id: str):
    return db.query(Biomarker).filter(Biomarker.report_id == report_id).all()


def get_user_history(db: Session, user_id: str):
    """All of a user's biomarker rows with their report date, oldest first."""
    return (
        db.query(Biomarker, Report.uploaded_at)
        .join(Report, Report.id == Biomarker.report_id)
        .filter(Report.user_id == user_id)
        .order_by(Report.uploaded_at.asc())
        .all()
    )
