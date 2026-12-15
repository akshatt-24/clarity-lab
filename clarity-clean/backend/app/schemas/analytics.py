from datetime import datetime

from pydantic import BaseModel


class TrendPoint(BaseModel):
    date: datetime
    value: float
    status: str
    report_id: str


class BiomarkerTrend(BaseModel):
    test_name: str
    reference_range: str | None = None
    points: list[TrendPoint]
