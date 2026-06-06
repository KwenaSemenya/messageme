from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.schemas.user import UserPublic


class MessageOut(BaseModel):
    id: str
    conversation_id: str
    sender_id: str
    content: str
    sent_at: datetime
    read_at: Optional[datetime]

    model_config = {"from_attributes": True}


class ConversationOut(BaseModel):
    id: str
    other_user: UserPublic
    last_message: Optional[MessageOut]
    unread_count: int
    created_at: datetime

    model_config = {"from_attributes": True}
