from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.init_db import init_db
from app.core.config import settings
from app.core.logging import setup_logging
from app.api.chat import router as chat_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    setup_logging()
    await init_db()
    yield


app = FastAPI(
    title="Taskflow Agent",
    version="0.1.0",
    description="A task and calendar management agent powered by Claude.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)

@app.get("/health")
async def health():
    return {"status": "ok", "env": settings.app_env}
 