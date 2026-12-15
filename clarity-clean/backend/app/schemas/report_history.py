from pydantic import BaseModel
from datetime import datetime


class ReportHistoryItem(BaseModel):

    id: str

    file_name: str

    summary: str

    uploaded_at: datetime

    class Config:
        from_attributes = True