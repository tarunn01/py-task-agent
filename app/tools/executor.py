from app.db import task_repo,event_repo,reminder_repo
from datetime import datetime, timezone
from app.db.session import SessionLocal

async def get_current_datetime(db, data):   # same (db, data) signature; ignores db
    return datetime.now(timezone.utc).isoformat()


operations = {
    "create_task": task_repo.create_task,
    "update_task": task_repo.update_task,
    "get_tasks": task_repo.get_tasks,
    "delete_task":task_repo.delete_task,
    "complete_task":task_repo.complete_task,
    "search_tasks_events":task_repo.search_tasks_events,
    "create_event":event_repo.create_event,
    "get_events":event_repo.get_events,
    "update_event":event_repo.update_event,
    "delete_event":event_repo.delete_event,
    "set_reminder":reminder_repo.set_reminder,
    "get_reminders":reminder_repo.get_reminders,
    "cancel_reminder":reminder_repo.cancel_reminder,
    "get_current_datetime": get_current_datetime,
}

async def execute_tool(name:str, input_tool : dict)-> str: 
    handler = operations.get(name)
    if handler is None:
        return f"unknown tool {name}"
    async with SessionLocal() as db:
        try:
            return await handler(db,input_tool)
        except Exception as e:
            await db.rollback()
            return f"Error executing {name}:{e}"