from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.core.auth import get_current_user
from backend.app.db.database import get_db
from backend.app.models.user import User
from backend.app.repositories.biomarker_repository import get_user_history
from backend.app.schemas.analytics import BiomarkerTrend, TrendPoint

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/trends", response_model=list[BiomarkerTrend])
def biomarker_trends(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Each biomarker's values across the user's reports, oldest first."""
    trends: dict[str, BiomarkerTrend] = {}
    for row, uploaded_at in get_user_history(db, user.id):
        trend = trends.setdefault(
            row.test_name,
            BiomarkerTrend(test_name=row.test_name, reference_range=row.reference_range, points=[]),
        )
        trend.reference_range = row.reference_range
        trend.points.append(
            TrendPoint(date=uploaded_at, value=row.value, status=row.status, report_id=row.report_id)
        )
    return sorted(trends.values(), key=lambda t: (-len(t.points), t.test_name))
