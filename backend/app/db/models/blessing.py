from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, TEXT, TIMESTAMP
from sqlalchemy.sql import func

from app.db.session import Base


class Blessing(Base):
    __tablename__ = "blessings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    person_id = Column(Integer, ForeignKey("persons.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    content = Column(TEXT, nullable=False)
    is_anonymous = Column(Boolean, default=False)
    sender_name = Column(String(64))
    created_at = Column(TIMESTAMP, server_default=func.now())
