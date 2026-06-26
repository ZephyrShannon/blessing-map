from sqlalchemy import Column, ForeignKey, Integer, String, TEXT, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class Address(Base):
    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    province = Column(String(64), nullable=False)
    city = Column(String(64), nullable=False)
    district = Column(String(64), nullable=False)
    street = Column(String(256))
    detail = Column(TEXT)
    created_at = Column(TIMESTAMP, server_default=func.now())

    favorites = relationship("Favorite", back_populates="address")
