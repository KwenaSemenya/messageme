import uuid
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from app.core.database import get_db
from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import Message
from app.schemas.conversation import ConversationOut, MessageOut
from app.schemas.user import UserPublic
from app.utils.auth import get_current_user

router = APIRouter(prefix="/conversations", tags=["conversations"])


async def _get_or_create_conversation(db: AsyncSession, user1_id: str, user2_id: str) -> Conversation:
    p1, p2 = sorted([user1_id, user2_id])
    result = await db.execute(
        select(Conversation).where(
            or_(
                and_(Conversation.participant1_id == p1, Conversation.participant2_id == p2),
                and_(Conversation.participant1_id == p2, Conversation.participant2_id == p1),
            )
        )
    )
    conv = result.scalar_one_or_none()
    if not conv:
        conv = Conversation(id=str(uuid.uuid4()), participant1_id=p1, participant2_id=p2)
        db.add(conv)
        await db.commit()
        await db.refresh(conv)
    return conv


@router.get("", response_model=list[ConversationOut])
async def list_conversations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Conversation).where(
            or_(
                Conversation.participant1_id == current_user.id,
                Conversation.participant2_id == current_user.id,
            )
        )
    )
    conversations = result.scalars().all()
    output = []
    cutoff = datetime.now(timezone.utc) - timedelta(days=30)

    for conv in conversations:
        other_id = conv.participant2_id if conv.participant1_id == current_user.id else conv.participant1_id
        other_result = await db.execute(select(User).where(User.id == other_id))
        other_user = other_result.scalar_one_or_none()
        if not other_user:
            continue

        last_msg_result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conv.id, Message.sent_at >= cutoff)
            .order_by(Message.sent_at.desc())
            .limit(1)
        )
        last_msg = last_msg_result.scalar_one_or_none()

        unread_result = await db.execute(
            select(func.count(Message.id)).where(
                Message.conversation_id == conv.id,
                Message.sender_id != current_user.id,
                Message.read_at.is_(None),
                Message.sent_at >= cutoff,
            )
        )
        unread_count = unread_result.scalar() or 0

        output.append(ConversationOut(
            id=conv.id,
            other_user=UserPublic.model_validate(other_user),
            last_message=MessageOut.model_validate(last_msg) if last_msg else None,
            unread_count=unread_count,
            created_at=conv.created_at,
        ))

    output.sort(key=lambda c: c.last_message.sent_at if c.last_message else c.created_at, reverse=True)
    return output


@router.get("/{conv_id}/messages", response_model=list[MessageOut])
async def get_messages(
    conv_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conv_result = await db.execute(select(Conversation).where(Conversation.id == conv_id))
    conv = conv_result.scalar_one_or_none()
    if not conv or (conv.participant1_id != current_user.id and conv.participant2_id != current_user.id):
        raise HTTPException(status_code=404, detail="Conversation not found")

    cutoff = datetime.now(timezone.utc) - timedelta(days=30)
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conv_id, Message.sent_at >= cutoff)
        .order_by(Message.sent_at.asc())
    )
    return result.scalars().all()


@router.post("/{conv_id}/read")
async def mark_read(
    conv_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conv_result = await db.execute(select(Conversation).where(Conversation.id == conv_id))
    conv = conv_result.scalar_one_or_none()
    if not conv or (conv.participant1_id != current_user.id and conv.participant2_id != current_user.id):
        raise HTTPException(status_code=404, detail="Conversation not found")

    result = await db.execute(
        select(Message).where(
            Message.conversation_id == conv_id,
            Message.sender_id != current_user.id,
            Message.read_at.is_(None),
        )
    )
    messages = result.scalars().all()
    now = datetime.now(timezone.utc)
    for msg in messages:
        msg.read_at = now
    await db.commit()
    return {"marked": len(messages)}


@router.post("/invite/{token}", response_model=ConversationOut)
async def use_invite(
    token: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    inviter_result = await db.execute(select(User).where(User.invite_token == token))
    inviter = inviter_result.scalar_one_or_none()
    if not inviter:
        raise HTTPException(status_code=404, detail="Invalid invite link")
    if inviter.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot start a conversation with yourself")

    conv = await _get_or_create_conversation(db, current_user.id, inviter.id)

    last_msg_result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conv.id)
        .order_by(Message.sent_at.desc())
        .limit(1)
    )
    last_msg = last_msg_result.scalar_one_or_none()

    return ConversationOut(
        id=conv.id,
        other_user=UserPublic.model_validate(inviter),
        last_message=MessageOut.model_validate(last_msg) if last_msg else None,
        unread_count=0,
        created_at=conv.created_at,
    )
