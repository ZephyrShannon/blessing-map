from sqlalchemy import Column, ForeignKey, Integer, String, TIMESTAMP
from sqlalchemy.sql import func

from app.db.session import Base


class Person(Base):
    __tablename__ = "persons"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    address_id = Column(Integer, ForeignKey("addresses.id"), nullable=False, index=True)
    name = Column(String(64), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
