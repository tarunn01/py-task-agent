from app.db.session import engine
from app.models.base import Base

# import all models so Base knows about them before create_all
from app.models import task, calendar_event, reminder


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
