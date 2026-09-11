from sqlalchemy.ext.asyncio import AsyncSession
from app.models.task import TaskModel, TaskStatus, PriorityEnum
from datetime import datetime, timezone
from sqlalchemy import select, or_
from app.models.calendar_event import CalendarEventModel
from app.db.event_repo import event_to_dict

import json
import uuid

def task_to_dict(t:TaskModel) -> dict:
    return {
        "id": str(t.id),
        "title" : t.title,
        "status": t.status.value,
        "priority": t.priority.value,
        "due_date": t.due_date.isoformat() 
        if t.due_date else None
    }
async def create_task(db: AsyncSession, data: dict) -> str:
    task = TaskModel(
        title=data["title"],
        description=data.get("description"),
        priority=PriorityEnum(data.get("priority", "medium")),
        due_date=(
            datetime.fromisoformat(data["due_date"]) if data.get("due_date") else None
        ),
    )
    db.add(task)
    await db.commit()
    return f"Task '{task.title}' created successfully."

async def get_tasks(db:AsyncSession,data:dict)-> str:
    statement = select(TaskModel)
    if data.get("status"):
        statement = statement.where(TaskModel.status == TaskStatus(data["status"]))
    if data.get("priority"):
        statement = statement.where(TaskModel.priority == PriorityEnum(data["priority"]))
    result = await db.execute(statement)
    tasks = result.scalars().all() 
    if not tasks :
        return f"no tasks found."
    return json.dumps([task_to_dict(t) for t in tasks])
    
async def complete_task(db:AsyncSession,data:dict)-> str:
    task = await db.get(TaskModel, uuid.UUID(data["task_id"]))
    if not task:
        return "No task found."
    task.status = TaskStatus.completed 
    await db.commit() 
    return f"Task '{task.title}' has been updated to completed."


async def update_task(db:AsyncSession,data:dict)-> str:
    task = await db.get(TaskModel, uuid.UUID(data["task_id"]))
    if not task:
        return f"no task found with the given id {data['task_id']}"
    if data.get("status") :
        task.status = TaskStatus(data["status"])
    if data.get("priority"):
        task.priority = PriorityEnum(data["priority"])
    if data.get("title"):
        task.title = data["title"]
    if data.get("description"):
        task.description = data["description"]
    if data.get("due_date"):
        task.due_date = datetime.fromisoformat(data["due_date"])
    await db.commit()
    return f"Task '{task.title}' has been update with the given details"

async def delete_task(db:AsyncSession,data:dict)-> str :
    task = await db.get(TaskModel, uuid.UUID(data['task_id']))
    if not task:
        return f"No task found with the given id {data['task_id']}"
    title = task.title
    await db.delete(task)
    await db.commit()
    return f"task {title} deleted successfully"

async def search_tasks_events(db: AsyncSession, data: dict) -> str:
    pattern = f"%{data['query']}%"
    task_stmt = select(TaskModel).where(
        or_(TaskModel.title.ilike(pattern), TaskModel.description.ilike(pattern)))
    
    event_stmt = select(CalendarEventModel).where(
    CalendarEventModel.is_deleted.is_(False),or_(CalendarEventModel.
    title.ilike(pattern),CalendarEventModel.description.ilike(pattern)),)

    task_result = (await db.execute(task_stmt)).scalars().all()
    event_result = (await db.execute(event_stmt)).scalars().all()
    if not task_result and not event_result: 
       return  "No matching tasks or events found."
    else:
        return json.dumps({"tasks": [task_to_dict(t) for t in task_result],
                            "events": [event_to_dict(e) for e in event_result],
                            })
