from typing import Dict, Set
from fastapi import WebSocket
import json


class ConnectionManager:
    """Manages WebSocket connections for each room"""
    
    def __init__(self):
        # Dict mapping room_id to set of active connections
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # Store user info for each connection
        self.connection_users: Dict[WebSocket, str] = {}
    
    async def connect(self, websocket: WebSocket, room_id: str, user_id: str):
        """Accept a new WebSocket connection and add to room"""
        await websocket.accept()
        
        if room_id not in self.active_connections:
            self.active_connections[room_id] = set()
        
        self.active_connections[room_id].add(websocket)
        self.connection_users[websocket] = user_id
        
        # Notify others in the room about new user
        await self.broadcast_to_room(
            room_id,
            {
                "type": "user_joined",
                "userId": user_id,
                "roomId": room_id,
                "activeUsers": len(self.active_connections[room_id])
            },
            exclude=websocket
        )
    
    def disconnect(self, websocket: WebSocket, room_id: str):
        """Remove a WebSocket connection from a room"""
        if room_id in self.active_connections:
            self.active_connections[room_id].discard(websocket)
            
            # Clean up empty rooms
            if not self.active_connections[room_id]:
                del self.active_connections[room_id]
        
        user_id = self.connection_users.pop(websocket, None)
        return user_id
    
    async def broadcast_to_room(self, room_id: str, message: dict, exclude: WebSocket = None):
        """
        Broadcast a message to all connections in a room
        
        Args:
            room_id: The room to broadcast to
            message: The message dict to send
            exclude: Optional WebSocket to exclude from broadcast
        """
        if room_id not in self.active_connections:
            return
        
        # Create a copy to avoid modification during iteration
        connections = self.active_connections[room_id].copy()
        
        for connection in connections:
            if connection != exclude:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    # Connection might be closed, remove it
                    print(f"Error broadcasting to connection: {e}")
                    self.active_connections[room_id].discard(connection)
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send a message to a specific WebSocket connection"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            print(f"Error sending personal message: {e}")
    
    def get_room_user_count(self, room_id: str) -> int:
        """Get the number of active users in a room"""
        return len(self.active_connections.get(room_id, set()))


# Global connection manager instance
manager = ConnectionManager()
