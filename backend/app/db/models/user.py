from sqlalchemy import Boolean, Column, Integer, String, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    openid = Column(String(64), unique=True, nullable=True, index=True)
    email = Column(String(128), unique=True, nullable=True, index=True)
    password = Column(String(128), nullable=True)
    nickname = Column(String(128))
    avatar = Column(String(512))
    phone = Column(String(20))
    is_active = Column(Boolean, default=False)
    email_verified = Column(Boolean, default=False)
    email_verification_token = Column(String(128), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    favorites = relationship("Favorite", back_populates="user")
