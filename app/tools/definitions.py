TOOL_DEFINITIONS = [
    # ── Tasks ──────────────────────────────────────────────────────────────
    {
        "name": "create_task",
        "description": "Creates a new task for the user",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Title of the task"},
                "description": {
                    "type": "string",
                    "description": "Optional details about the task",
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high"],
                    "description": "Priority level, defaults to medium",
                },
                "due_date": {
                    "type": "string",
                    "description": "Due date in ISO format e.g. 2026-04-25T10:00:00",
                },
            },
            "required": ["title"],
        },
    },
    {
        "name": "get_tasks",
        "description": "Get the list of tasks, optionally filtered by status or priority",
        "input_schema": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "enum": ["pending", "in_progress", "completed", "cancelled"],
                    "description": "Filter tasks by status",
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high"],
                    "description": "Filter tasks by priority",
                },
            },
        },
    },
    {
        "name": "update_task",
        "description": "Updates an existing task by its ID",
        "input_schema": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "UUID of the task to update",
                },
                "title": {"type": "string", "description": "New title"},
                "description": {"type": "string", "description": "New description"},
                "status": {
                    "type": "string",
                    "enum": ["pending", "in_progress", "completed", "cancelled"],
                    "description": "New status",
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high"],
                    "description": "New priority",
                },
                "due_date": {
                    "type": "string",
                    "description": "New due date in ISO format",
                },
            },
            "required": ["task_id"],
        },
    },
    {
        "name": "delete_task",
        "description": "Deletes a task by its ID. Always confirm with the user before calling this.",
        "input_schema": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "UUID of the task to delete",
                },
            },
            "required": ["task_id"],
        },
    },
    {
        "name": "complete_task",
        "description": "Marks a task as completed",
        "input_schema": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "UUID of the task to mark complete",
                },
            },
            "required": ["task_id"],
        },
    },
    # ── Calendar Events ────────────────────────────────────────────────────
    {
        "name": "create_event",
        "description": "Creates a new calendar event",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Title of the event"},
                "description": {
                    "type": "string",
                    "description": "Optional details about the event",
                },
                "start_time": {
                    "type": "string",
                    "description": "Start time in ISO format e.g. 2026-04-25T10:00:00",
                },
                "end_time": {
                    "type": "string",
                    "description": "Optional end time in ISO format",
                },
                "location": {
                    "type": "string",
                    "description": "Optional location of the event",
                },
            },
            "required": ["title", "start_time"],
        },
    },
    {
        "name": "get_events",
        "description": "Get calendar events, optionally filtered by date range or status",
        "input_schema": {
            "type": "object",
            "properties": {
                "from_date": {
                    "type": "string",
                    "description": "Start of date range in ISO format",
                },
                "to_date": {
                    "type": "string",
                    "description": "End of date range in ISO format",
                },
                "status": {
                    "type": "string",
                    "enum": ["scheduled", "completed", "cancelled"],
                    "description": "Filter by event status",
                },
            },
        },
    },
    {
        "name": "update_event",
        "description": "Updates an existing calendar event by its ID",
        "input_schema": {
            "type": "object",
            "properties": {
                "event_id": {
                    "type": "string",
                    "description": "UUID of the event to update",
                },
                "title": {"type": "string", "description": "New title"},
                "description": {"type": "string", "description": "New description"},
                "start_time": {
                    "type": "string",
                    "description": "New start time in ISO format",
                },
                "end_time": {
                    "type": "string",
                    "description": "New end time in ISO format",
                },
                "location": {"type": "string", "description": "New location"},
                "status": {
                    "type": "string",
                    "enum": ["scheduled", "completed", "cancelled"],
                    "description": "New status",
                },
            },
            "required": ["event_id"],
        },
    },
    {
        "name": "delete_event",
        "description": "Deletes a calendar event by its ID. Always confirm with the user before calling this.",
        "input_schema": {
            "type": "object",
            "properties": {
                "event_id": {
                    "type": "string",
                    "description": "UUID of the event to delete",
                },
            },
            "required": ["event_id"],
        },
    },
    # ── Reminders ──────────────────────────────────────────────────────────
    {
        "name": "set_reminder",
        "description": "Sets a reminder for a task or calendar event",
        "input_schema": {
            "type": "object",
            "properties": {
                "remind_at": {
                    "type": "string",
                    "description": "When to remind in ISO format e.g. 2026-04-25T09:00:00",
                },
                "task_id": {
                    "type": "string",
                    "description": "UUID of the task to remind about",
                },
                "event_id": {
                    "type": "string",
                    "description": "UUID of the event to remind about",
                },
            },
            "required": ["remind_at"],
        },
    },
    {
        "name": "get_reminders",
        "description": "Get all pending reminders",
        "input_schema": {
            "type": "object",
            "properties": {
                "is_sent": {
                    "type": "boolean",
                    "description": "Filter by sent status, defaults to false (pending only)",
                },
            },
        },
    },
    {
        "name": "cancel_reminder",
        "description": "Cancels a reminder by its ID",
        "input_schema": {
            "type": "object",
            "properties": {
                "reminder_id": {
                    "type": "string",
                    "description": "UUID of the reminder to cancel",
                },
            },
            "required": ["reminder_id"],
        },
    },
    # ── Utility ────────────────────────────────────────────────────────────
    {
        "name": "get_current_datetime",
        "description": "Returns the current date and time. Use this before creating events or reminders to calculate correct times.",
        "input_schema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "search_tasks_events",
        "description": "Search tasks and events by keyword",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Keyword to search for in titles and descriptions",
                },
            },
            "required": ["query"],
        },
    },
]
