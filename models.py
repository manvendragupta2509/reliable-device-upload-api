from sqlalchemy import (
    Column, Integer, String, Text,
    Boolean, DateTime, ForeignKey,
    UniqueConstraint, func
)
from database import Base


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True)
    device_id = Column(String(100), unique=True, nullable=False)
    owner_id = Column(String(100), nullable=False)
    api_key_hash = Column(String(128), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Bookmark(Base):
    __tablename__ = "bookmarks"

    id = Column(Integer, primary_key=True)

    device_id = Column(
        String(100),
        ForeignKey("devices.device_id"),
        nullable=False
    )

    event_id = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "device_id",
            "event_id",
            name="unique_device_event"
        ),
    )