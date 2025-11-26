from sqlalchemy.orm import Session
from models import Room, CodeState
import uuid


class RoomService:
    @staticmethod
    def create_room(db: Session) -> Room:
        """Create a new room with a unique ID"""
        room = Room(id=str(uuid.uuid4()))
        db.add(room)
        db.commit()
        db.refresh(room)
        
        # Initialize code state for the room
        code_state = CodeState(
            room_id=room.id,
            code="",
            language="python",
            cursor_position=0
        )
        db.add(code_state)
        db.commit()
        
        return room
    
    @staticmethod
    def get_room(db: Session, room_id: str) -> Room:
        """Get a room by ID"""
        return db.query(Room).filter(Room.id == room_id).first()
    
    @staticmethod
    def get_code_state(db: Session, room_id: str) -> CodeState:
        """Get the code state for a room"""
        return db.query(CodeState).filter(CodeState.room_id == room_id).first()
    
    @staticmethod
    def update_code_state(db: Session, room_id: str, code: str, cursor_position: int = 0, language: str = "python") -> CodeState:
        """Update the code state for a room"""
        code_state = db.query(CodeState).filter(CodeState.room_id == room_id).first()
        
        if code_state:
            code_state.code = code
            code_state.cursor_position = cursor_position
            code_state.language = language
        else:
            code_state = CodeState(
                room_id=room_id,
                code=code,
                cursor_position=cursor_position,
                language=language
            )
            db.add(code_state)
        
        db.commit()
        db.refresh(code_state)
        return code_state
