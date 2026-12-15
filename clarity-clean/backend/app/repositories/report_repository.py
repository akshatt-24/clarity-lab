from sqlalchemy.orm import Session

from backend.app.models.biomarker import Biomarker
from backend.app.models.report import Report


def create_report(db: Session, user_id: str, filename: str, summary: str) -> Report:
    """Adds the report and flushes (no commit) so biomarkers can join the same transaction."""
    report = Report(user_id=user_id, file_name=filename, summary=summary)
    db.add(report)
    db.flush()
    return report


def get_reports(db: Session, user_id: str):
    return (
        db.query(Report)
        .filter(Report.user_id == user_id)
        .order_by(Report.uploaded_at.desc())
        .all()
    )


def get_report_by_id(db: Session, report_id: str, user_id: str):
    return (
        db.query(Report)
        .filter(Report.id == report_id, Report.user_id == user_id)
        .first()
    )


def delete_report(db: Session, report: Report):
    db.query(Biomarker).filter(Biomarker.report_id == report.id).delete()
    db.delete(report)
    db.commit()
