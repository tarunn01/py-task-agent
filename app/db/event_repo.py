import json
import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.calendar_event import CalendarEventModel, EventStatus


def event_to_dict(event: CalendarEventModel) -> dict:
    """Turn an ORM event into JSON-native types (str/None) so json.dumps can handle it.
    Same idea as task_to_dict: UUID -> str, enum -> .value, datetime -> .isoformat()."""
    return {
        "id": str(event.id),
        "title": event.title,
        "description": event.description,
        "start_time": event.start_time.isoformat() if event.start_time else None,
        "end_time": event.end_time.isoformat() if event.end_time else None,
        "location": event.location,
        "status": event.status.value,
    }


async def create_event(db: AsyncSession, data: dict) -> str:
    event = CalendarEventModel(
        title=data["title"],                                    # required, plain string
        description=data.get("description"),                    # optional, plain string
        start_time=datetime.fromisoformat(data["start_time"]),  # required, parse ISO -> datetime
        end_time=(                                              # optional, parse only if present
            datetime.fromisoformat(data["end_time"]) if data.get("end_time") else None
        ),
        location=data.get("location"),                          # optional, plain string
    )
    db.add(event)
    await db.commit()
    return f"Event '{event.title}' created successfully."


async def update_event(db: AsyncSession, data: dict) -> str:
    # Same mutate-by-id shape as update_task: fetch -> guard -> apply provided fields -> commit.
    event = await db.get(CalendarEventModel, uuid.UUID(data["event_id"]))
    if event is None:
        return f"No event found with id {data['event_id']}."

    if data.get("title"):
        event.title = data["title"]
    if data.get("description"):
        event.description = data["description"]
    if data.get("start_time"):
        event.start_time = datetime.fromisoformat(data["start_time"])
    if data.get("end_time"):
        event.end_time = datetime.fromisoformat(data["end_time"])
    if data.get("location"):
        event.location = data["location"]
    if data.get("status"):
        event.status = EventStatus(data["status"])

    await db.commit()
    return f"Event '{event.title}' updated successfully."


async def delete_event(db: AsyncSession, data: dict) -> str:
    # SOFT delete: the model has an `is_deleted` flag (tasks didn't), so instead of
    # physically removing the row we just mark it deleted. See note in the chat for why.
    event = await db.get(CalendarEventModel, uuid.UUID(data["event_id"]))
    if event is None:
        return f"No event found with id {data['event_id']}."

    event.is_deleted = True
    await db.commit()
    return f"Event '{event.title}' deleted successfully."


async def get_events(db: AsyncSession, data: dict) -> str:
    # ── YOUR TURN ──────────────────────────────────────────────────────────────
    
    statement = select(CalendarEventModel)
   
    statement = statement.where(CalendarEventModel.is_deleted.is_(False))
    if data.get("from_date"):
        statement = statement.where(CalendarEventModel.start_time  >=  datetime.fromisoformat(data["from_date"]))
    if data.get("to_date"):   
        statement = statement.where(CalendarEventModel.start_time <= datetime.fromisoformat(data["to_date"]))
    if data.get("status"):
        statement = statement.where(CalendarEventModel.status == EventStatus(data["status"]))
    result = await db.execute(statement)
    events = result.scalars().all()
    if not events:
        return "No events found."
    return json.dumps([event_to_dict(e) for e in events])
   
