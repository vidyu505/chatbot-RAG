from datetime import datetime

from sqlalchemy import Integer, BigInteger, String, ForeignKey, DateTime, Text, func
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class ChatMessage(Base) :
    __tablename__ = "chat_message"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    context_id: Mapped[str] = mapped_column(Integer, nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.current_timestamp())

    