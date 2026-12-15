from sqlalchemy import (
    Column,
    String,
    DateTime,
    ForeignKey,
    Text
)

from sqlalchemy.sql import func
from backend.app.db.database import Base
import uuid


class Report(Base):

    __tablename__ = "reports"

    id = Column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    user_id = Column(
        String,
        ForeignKey("users.id"),
        nullable=True
    )

    file_name = Column(String)

    summary = Column(Text)

    uploaded_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )