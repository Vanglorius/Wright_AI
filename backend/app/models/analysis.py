"""Analysis job and report models."""

import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.database import Base


class AnalysisJob(Base):
    __tablename__ = "analysis_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    status = Column(String(20), default="pending", index=True)  # pending, running, complete, failed
    channel_data = Column(JSONB)  # cached YouTube API response
    module_results = Column(JSONB, default={})  # output from each module
    accumulated_context = Column(JSONB, default={})  # context threading state
    current_module = Column(Integer, default=0)
    error_message = Column(Text)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class AnalysisReport(Base):
    __tablename__ = "analysis_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id = Column(UUID(as_uuid=True), ForeignKey("analysis_jobs.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    report_data = Column(JSONB, nullable=False)
    report_version = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


# Pydantic schemas
class AnalysisJobCreate(BaseModel):
    channel_id: Optional[str] = None  # uses connected channel if not provided


class AnalysisJobResponse(BaseModel):
    id: uuid.UUID
    status: str
    current_module: int
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AnalysisReportResponse(BaseModel):
    id: uuid.UUID
    job_id: uuid.UUID
    report_data: dict[str, Any]
    report_version: int
    created_at: datetime

    model_config = {"from_attributes": True}
