import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone, timedelta
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import delete
from app.core.database import AsyncSessionLocal
from app.core.config import settings
from app.models.message import Message
from app.routers import auth, users, conversations, ws
import os


async def purge_old_messages():
    """Background task: delete messages older than 30 days."""
    while True:
        await asyncio.sleep(60 * 60 * 6)  # run every 6 hours
        try:
            cutoff = datetime.now(timezone.utc) - timedelta(days=30)
            async with AsyncSessionLocal() as db:
                await db.execute(delete(Message).where(Message.sent_at < cutoff))
                await db.commit()
        except Exception as e:
            print(f"Purge error: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(purge_old_messages())
    yield
    task.cancel()


app = FastAPI(title="MessageMe API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded files
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(conversations.router, prefix="/api")
app.include_router(ws.router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
