"""User model and schemas."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel
from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255))
    google_id = Column(String(255), unique=True, index=True)
    youtube_channel_id = Column(String(50))
    youtube_channel_title = Column(String(255))
    access_token_encrypted = Column(Text)
    refresh_token_encrypted = Column(Text)
    subscription_tier = Column(String(20), default="free")
    stripe_customer_id = Column(String(255))
    stripe_subscription_id = Column(String(255))
    analyses_this_month = Column(String(10), default="0")
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)


# Pydantic schemas
class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    name: Optional[str] = None
    youtube_channel_id: Optional[str] = None
    youtube_channel_title: Optional[str] = None
    subscription_tier: str
    youtube_connected: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_user(cls, user: User) -> "UserResponse":
        return cls(
            id=user.id,
            email=user.email,
            name=user.name,
            youtube_channel_id=user.youtube_channel_id,
            youtube_channel_title=user.youtube_channel_title,
            subscription_tier=user.subscription_tier,
            youtube_connected=user.youtube_channel_id is not None,
            created_at=user.created_at,
        )
