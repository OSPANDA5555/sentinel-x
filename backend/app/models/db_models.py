from sqlalchemy import Column, String, Float, Boolean, DateTime, JSON, Text
from datetime import datetime, timezone
import uuid
from app.core.database import Base

class EventModel(Base):
    __tablename__ = "events"

    event_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    source = Column(String, nullable=False, index=True)
    host = Column(String, nullable=False, index=True)
    user = Column(String, nullable=True)
    source_ip = Column(String, nullable=True, index=True)
    destination_ip = Column(String, nullable=True, index=True)
    event_type = Column(String, nullable=False, index=True)
    action = Column(String, nullable=False)
    status = Column(String, default="observed")
    metadata_json = Column("metadata", JSON, default=dict)
    raw_reference = Column(Text, nullable=False)

class InvestigationModel(Base):
    __tablename__ = "investigations"

    investigation_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    question = Column(Text, nullable=False)
    hypothesis = Column(Text, nullable=True)
    status = Column(String, default="OPEN", index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    confidence = Column(Float, default=0.0)
    evidence_ids = Column(JSON, default=list)
    finding_ids = Column(JSON, default=list)

class EvidenceModel(Base):
    __tablename__ = "evidence"

    evidence_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    event_id = Column(String, nullable=False, index=True)
    source = Column(String, nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    description = Column(Text, nullable=False)
    relevance = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    raw_reference = Column(Text, nullable=False)

class ToolExecutionModel(Base):
    __tablename__ = "tool_executions"

    execution_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    tool_name = Column(String, nullable=False, index=True)
    arguments = Column(JSON, default=dict)
    status = Column(String, nullable=False, index=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    result = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
