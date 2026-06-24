from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import DateTime, Boolean, ForeignKey, CheckConstraint
from datetime import datetime, timezone
import uuid

from app.models.base import Base


class ReminderModel(Base):
    __tablename__ = "reminders"
    __table_args__ = (
        CheckConstraint("task_id IS NOT NULL OR event_id IS NOT NULL", name="reminder_must_link_to_task_or_event"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    task_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"))
    event_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("calendar_events.id", ondelete="CASCADE"))
    remind_at: Mapped[datetime] = mapped_column(DateTime)
    is_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))
