from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from schemas import RoomCreate, RoomResponse
from services.room_service import RoomService

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.post("/", response_model=RoomResponse)
async def create_room(db: Session = Depends(get_db)):
    """
    Create a new room for pair programming
    
    Returns:
        RoomResponse with roomId and creation timestamp
    """
    room = RoomService.create_room(db)
    return RoomResponse(roomId=room.id, created_at=room.created_at)


@router.get("/{room_id}")
async def get_room(room_id: str, db: Session = Depends(get_db)):
    """
    Get room details and current code state
    
    Args:
        room_id: The unique room identifier
        
    Returns:
        Room details with current code state
    """
    room = RoomService.get_room(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    code_state = RoomService.get_code_state(db, room_id)
    
    return {
        "roomId": room.id,
        "created_at": room.created_at,
        "code": code_state.code if code_state else "",
        "language": code_state.language if code_state else "python",
        "cursor_position": code_state.cursor_position if code_state else 0
    }
