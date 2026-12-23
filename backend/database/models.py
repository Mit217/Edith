from datetime import datetime, timezone
from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column
from backend.database.db import Base

class Opportunity(Base):
    __tablename__ = "opportunities"

    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column(String(1000), unique=True)
    title: Mapped[str] = mapped_column(String(500))
    company: Mapped[str | None] = mapped_column(String(300))
    location: Mapped[str | None] = mapped_column(String(300))
    description: Mapped[str] = mapped_column(Text, default="")
    source: Mapped[str] = mapped_column(String(300))
    published_at: Mapped[datetime | None]
    collected_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))

class Notification(Base):
    __tablename__ = "notifications"
    opportunity_id: Mapped[int] = mapped_column(primary_key=True)