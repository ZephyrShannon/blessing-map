from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, TEXT, TIMESTAMP
from sqlalchemy.sql import func

from app.db.session import Base


class Reply(Base):
    __tablename__ = "replies"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    blessing_id = Column(Integer, ForeignKey("blessings.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    content = Column(TEXT, nullable=False)
    is_anonymous = Column(Boolean, default=False)
    sender_name = Column(String(64))
    created_at = Column(TIMESTAMP, server_default=func.now())
