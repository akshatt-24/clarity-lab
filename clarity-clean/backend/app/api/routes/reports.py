import logging
import os
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.app.core.auth import get_current_user
from backend.app.core.config import settings
from backend.app.db.database import get_db
from backend.app.models.user import User
from backend.app.repositories.report_repository import (
    delete_report,
    get_report_by_id,
    get_reports,
)
from backend.app.schemas.report import ReportExplanation
from backend.app.schemas.report_detail import ReportDetail
from backend.app.schemas.report_history import ReportHistoryItem
from backend.app.services.pipeline import UnsupportedReportError, process_report
from backend.app.services.report_history_service import load_report

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post("/upload", response_model=ReportExplanation)
def upload_report(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    name = Path(file.filename or "report.pdf").name[:120]
    if not name.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported.")
    limit = settings.max_upload_mb * 1024 * 1024
    data = file.file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(413, f"File is larger than {settings.max_upload_mb} MB.")
    if not data.startswith(b"%PDF"):
        raise HTTPException(400, "The file is not a valid PDF.")

    fd, tmp_path = tempfile.mkstemp(suffix=".pdf")
    try:
        with os.fdopen(fd, "wb") as tmp:
            tmp.write(data)
        return process_report(Path(tmp_path), name, db, user.id)
    except UnsupportedReportError as exc:
        raise HTTPException(422, str(exc))
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        logger.exception("Report processing failed")
        raise HTTPException(500, "Could not process this report. Please try another PDF.")
    finally:
        os.unlink(tmp_path)


@router.get("/history", response_model=list[ReportHistoryItem])
def report_history(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return get_reports(db, user.id)


@router.get("/{report_id}", response_model=ReportDetail)
def get_saved_report(
    report_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    report = load_report(db, report_id, user.id)
    if report is None:
        raise HTTPException(404, "Report not found")
    return report


@router.delete("/{report_id}", status_code=204)
def remove_report(
    report_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    report = get_report_by_id(db, report_id, user.id)
    if report is None:
        raise HTTPException(404, "Report not found")
    delete_report(db, report)
