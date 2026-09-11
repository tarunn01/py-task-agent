import json
import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.reminder import ReminderModel


def reminder_to_dict(reminder: ReminderModel) -> dict:
    # task_id / event_id are nullable UUIDs -> str() only when present, else None.
    return {
        "id": str(reminder.id),
        "task_id": str(reminder.task_id) if reminder.task_id else None,
        "event_id": str(reminder.event_id) if reminder.event_id else None,
        "remind_at": reminder.remind_at.isoformat() if reminder.remind_at else None,
        "is_sent": reminder.is_sent,
    }


async def set_reminder(db: AsyncSession, data: dict) -> str:
    # Constraint guard: the model's CheckConstraint requires a link to a task OR an event.
    # We check it here so the user gets a clean message instead of a raw DB IntegrityError.
    if not data.get("task_id") and not data.get("event_id"):
        return "A reminder must be linked to either a task or an event."

    reminder = ReminderModel(
        remind_at=datetime.fromisoformat(data["remind_at"]),                     # required, parse ISO
        task_id=uuid.UUID(data["task_id"]) if data.get("task_id") else None,     # optional UUID FK
        event_id=uuid.UUID(data["event_id"]) if data.get("event_id") else None,  # optional UUID FK
    )
    db.add(reminder)
    await db.commit()
    return "Reminder set successfully."


async def get_reminders(db: AsyncSession, data: dict) -> str:
    is_sent = data.get("is_sent", False)
    statement = select(ReminderModel).where(ReminderModel.is_sent.is_(is_sent))
    result = await db.execute(statement)
    reminders = result.scalars().all()
    if not reminders: 
        return "No reminders found."
    
    return json.dumps([reminder_to_dict(r) for r in reminders])



async def cancel_reminder(db: AsyncSession, data: dict) -> str:
    # HARD delete: ReminderModel has no is_deleted column, so we physically remove
    # the row (like delete_task), not a soft delete (like delete_event).
    reminder = await db.get(ReminderModel, uuid.UUID(data["reminder_id"]))
    if reminder is None:
        return f"No reminder found with id {data['reminder_id']}."

    await db.delete(reminder)
    await db.commit()
    return "Reminder cancelled successfully."
