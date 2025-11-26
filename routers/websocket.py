from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from database import get_db
from services.room_service import RoomService
from websocket_manager import manager
import json
import uuid

router = APIRouter()


@router.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str):
    """
    WebSocket endpoint for real-time code collaboration
    
    Message format:
    {
        "type": "code_update" | "cursor_position" | "ping",
        "code": "...",  // for code_update
        "cursorPosition": 123,  // for cursor updates
        "language": "python",
        "userId": "user123"
    }
    """
    # Generate a user ID for this connection
    user_id = str(uuid.uuid4())
    
    # Connect to the room
    await manager.connect(websocket, room_id, user_id)
    
    # Get database session
    db = next(get_db())
    
    try:
        # Verify room exists
        room = RoomService.get_room(db, room_id)
        if not room:
            await manager.send_personal_message(
                {"type": "error", "message": "Room not found"},
                websocket
            )
            return
        
        # Send current code state to the new user
        code_state = RoomService.get_code_state(db, room_id)
        if code_state:
            await manager.send_personal_message(
                {
                    "type": "initial_state",
                    "code": code_state.code,
                    "language": code_state.language,
                    "cursorPosition": code_state.cursor_position
                },
                websocket
            )
        
        # Send user info
        await manager.send_personal_message(
            {
                "type": "user_info",
                "userId": user_id,
                "roomId": room_id
            },
            websocket
        )
        
        # Listen for messages
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            message_type = message.get("type", "")
            
            if message_type == "code_update":
                # Update code in database
                code = message.get("code", "")
                cursor_position = message.get("cursorPosition", 0)
                language = message.get("language", "python")
                
                RoomService.update_code_state(
                    db, room_id, code, cursor_position, language
                )
                
                # Broadcast to all other users in the room
                await manager.broadcast_to_room(
                    room_id,
                    {
                        "type": "code_update",
                        "code": code,
                        "cursorPosition": cursor_position,
                        "language": language,
                        "userId": user_id
                    },
                    exclude=websocket
                )
            
            elif message_type == "cursor_position":
                # Broadcast cursor position to other users
                cursor_position = message.get("cursorPosition", 0)
                await manager.broadcast_to_room(
                    room_id,
                    {
                        "type": "cursor_position",
                        "cursorPosition": cursor_position,
                        "userId": user_id
                    },
                    exclude=websocket
                )
            
            elif message_type == "ping":
                # Respond to ping with pong
                await manager.send_personal_message(
                    {"type": "pong"},
                    websocket
                )
    
    except WebSocketDisconnect:
        # Handle disconnection
        user_id = manager.disconnect(websocket, room_id)
        
        # Notify others in the room
        await manager.broadcast_to_room(
            room_id,
            {
                "type": "user_left",
                "userId": user_id,
                "roomId": room_id,
                "activeUsers": manager.get_room_user_count(room_id)
            }
        )
    
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket, room_id)
    
    finally:
        db.close()
