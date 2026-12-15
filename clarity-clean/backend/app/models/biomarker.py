from sqlalchemy import (
    Column,
    String,
    Float,
    ForeignKey,
    Text,
    JSON,
)

from backend.app.db.database import Base

import uuid


class Biomarker(Base):

    __tablename__ = "biomarkers"

    id = Column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    report_id = Column(
        String,
        ForeignKey("reports.id"),
        nullable=False
    )

    test_name = Column(String)

    value = Column(Float)

    reference_range = Column(String)

    status = Column(String)

    explanation = Column(Text)
    
    possible_causes = Column(
    JSON,
    nullable=True,
    )

    questions_to_ask = Column(
        JSON,
        nullable=True,
    )

    disclaimer = Column(
        Text,
        nullable=True,
    )