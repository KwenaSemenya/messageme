import uuid
import json
from datetime import datetime, timezone
from typing import Dict, Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_
from app.core.database import get_db, AsyncSessionLocal
from app.core.security import decode_token
from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import Message

router = APIRouter(tags=["websocket"])

# { conversation_id: { user_id: WebSocket } }
active_connections: Dict[str, Dict[str, WebSocket]] = {}


async def get_ws_user(token: str, db: AsyncSession):
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        return None
    result = await db.execute(select(User).where(User.id == payload["sub"]))
    return result.scalar_one_or_none()


@router.websocket("/ws/{conv_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    conv_id: str,
    token: str = Query(...),
):
    async with AsyncSessionLocal() as db:
        user = await get_ws_user(token, db)
        if not user:
            await websocket.close(code=4001)
            return

        # Verify user is in conversation
        result = await db.execute(
            select(Conversation).where(
                Conversation.id == conv_id,
                or_(
                    Conversation.participant1_id == user.id,
                    Conversation.participant2_id == user.id,
                ),
            )
        )
        conv = result.scalar_one_or_none()
        if not conv:
            await websocket.close(code=4004)
            return

        await websocket.accept()

        # Register connection
        if conv_id not in active_connections:
            active_connections[conv_id] = {}
        active_connections[conv_id][user.id] = websocket

        # Update last seen
        user.last_seen = datetime.now(timezone.utc)
        await db.commit()

        # Notify other user that this user is online
        other_id = conv.participant2_id if conv.participant1_id == user.id else conv.participant1_id
        await _broadcast_to(conv_id, other_id, {
            "type": "presence",
            "user_id": user.id,
            "online": True,
            "last_seen": user.last_seen.isoformat(),
        })

        try:
            while True:
                raw = await websocket.receive_text()
                data = json.loads(raw)
                msg_type = data.get("type")

                if msg_type == "message":
                    content = data.get("content", "").strip()
                    if not content:
                        continue

                    msg = Message(
                        id=str(uuid.uuid4()),
                        conversation_id=conv_id,
                        sender_id=user.id,
                        content=content,
                        sent_at=datetime.now(timezone.utc),
                    )
                    db.add(msg)
                    await db.commit()
                    await db.refresh(msg)

                    payload = {
                        "type": "message",
                        "id": msg.id,
                        "conversation_id": conv_id,
                        "sender_id": user.id,
                        "content": msg.content,
                        "sent_at": msg.sent_at.isoformat(),
                        "read_at": None,
                    }
                    # Send to sender
                    await websocket.send_text(json.dumps(payload))
                    # Send to other if connected
                    await _broadcast_to(conv_id, other_id, payload)

                    # If other user is in this conv, mark as read immediately
                    if conv_id in active_connections and other_id in active_connections[conv_id]:
                        msg.read_at = datetime.now(timezone.utc)
                        await db.commit()
                        read_payload = {"type": "read_receipt", "message_id": msg.id, "read_at": msg.read_at.isoformat()}
                        await websocket.send_text(json.dumps(read_payload))

                elif msg_type == "read":
                    # Mark all unread messages as read
                    result = await db.execute(
                        select(Message).where(
                            Message.conversation_id == conv_id,
                            Message.sender_id == other_id,
                            Message.read_at.is_(None),
                        )
                    )
                    unread = result.scalars().all()
                    now = datetime.now(timezone.utc)
                    for m in unread:
                        m.read_at = now
                    await db.commit()
                    # Notify sender of read receipts
                    for m in unread:
                        await _broadcast_to(conv_id, other_id, {
                            "type": "read_receipt",
                            "message_id": m.id,
                            "read_at": m.read_at.isoformat(),
                        })

                elif msg_type == "typing":
                    await _broadcast_to(conv_id, other_id, {
                        "type": "typing",
                        "user_id": user.id,
                        "typing": data.get("typing", False),
                    })

        except WebSocketDisconnect:
            pass
        finally:
            if conv_id in active_connections:
                active_connections[conv_id].pop(user.id, None)
                if not active_connections[conv_id]:
                    del active_connections[conv_id]

            # Update last seen on disconnect
            async with AsyncSessionLocal() as db2:
                result = await db2.execute(select(User).where(User.id == user.id))
                u = result.scalar_one_or_none()
                if u:
                    u.last_seen = datetime.now(timezone.utc)
                    await db2.commit()
                    await _broadcast_to(conv_id, other_id, {
                        "type": "presence",
                        "user_id": user.id,
                        "online": False,
                        "last_seen": u.last_seen.isoformat(),
                    })


async def _broadcast_to(conv_id: str, user_id: str, data: dict):
    if conv_id in active_connections and user_id in active_connections[conv_id]:
        ws = active_connections[conv_id][user_id]
        try:
            await ws.send_text(json.dumps(data))
        except Exception:
            pass
