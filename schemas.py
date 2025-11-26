from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class RoomCreate(BaseModel):
    pass


class RoomResponse(BaseModel):
    roomId: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class CodeUpdateRequest(BaseModel):
    code: str
    cursorPosition: Optional[int] = 0
    language: Optional[str] = "python"


class AutocompleteRequest(BaseModel):
    code: str
    cursorPosition: int
    language: str = "python"


class AutocompleteResponse(BaseModel):
    suggestion: str
    confidence: float = 0.85


class WebSocketMessage(BaseModel):
    type: str  # "code_update", "cursor_position", "join", "leave"
    roomId: str
    userId: Optional[str] = None
    code: Optional[str] = None
    cursorPosition: Optional[int] = None
    language: Optional[str] = "python"
