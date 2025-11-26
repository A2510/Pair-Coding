"""
WebSocket Test Client
Tests the real-time collaboration functionality
"""
import asyncio
import websockets
import json
import sys


async def test_collaboration(room_id: str):
    """Test WebSocket collaboration in a room"""
    uri = f"ws://localhost:8000/ws/{room_id}"
    
    print(f"Connecting to {uri}...")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✓ Connected successfully!")
            
            # Receive initial messages
            print("\n--- Receiving initial state ---")
            for _ in range(2):  # user_info and initial_state
                message = await websocket.recv()
                data = json.loads(message)
                print(f"Received: {json.dumps(data, indent=2)}")
            
            # Send code update
            print("\n--- Sending code update ---")
            code_update = {
                "type": "code_update",
                "code": "def hello_world():\n    print('Hello from WebSocket!')",
                "cursorPosition": 48,
                "language": "python"
            }
            await websocket.send(json.dumps(code_update))
            print(f"Sent: {json.dumps(code_update, indent=2)}")
            
            # Send cursor position update
            print("\n--- Sending cursor position ---")
            cursor_update = {
                "type": "cursor_position",
                "cursorPosition": 25
            }
            await websocket.send(json.dumps(cursor_update))
            print(f"Sent: {json.dumps(cursor_update, indent=2)}")
            
            # Keep connection alive and listen for messages
            print("\n--- Listening for messages (press Ctrl+C to stop) ---")
            while True:
                try:
                    message = await asyncio.wait_for(websocket.recv(), timeout=30)
                    data = json.loads(message)
                    print(f"Received: {json.dumps(data, indent=2)}")
                except asyncio.TimeoutError:
                    # Send ping to keep connection alive
                    ping = {"type": "ping"}
                    await websocket.send(json.dumps(ping))
                    print("Sent ping")
                
    except websockets.exceptions.WebSocketException as e:
        print(f"✗ WebSocket error: {e}")
    except KeyboardInterrupt:
        print("\n\nConnection closed by user")
    except Exception as e:
        print(f"✗ Error: {e}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        room_id = sys.argv[1]
    else:
        room_id = input("Enter room ID (or press Enter for 'test-room'): ").strip()
        if not room_id:
            room_id = "test-room"
    
    print(f"\nTesting WebSocket collaboration for room: {room_id}\n")
    asyncio.run(test_collaboration(room_id))
