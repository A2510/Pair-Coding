from sqlalchemy import Column, String, Text, DateTime, Integer
from sqlalchemy.sql import func
from database import Base
import uuid


class Room(Base):
    __tablename__ = "rooms"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    

class CodeState(Base):
    __tablename__ = "code_states"
    
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(String, unique=True, index=True, nullable=False)
    code = Column(Text, default="")
    language = Column(String, default="python")
    cursor_position = Column(Integer, default=0)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
