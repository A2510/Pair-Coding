"""
API Test Script
Tests REST endpoints
"""
import requests
import json


BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint"""
    print("\n=== Testing Health Endpoint ===")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_create_room():
    """Test room creation"""
    print("\n=== Testing Room Creation ===")
    response = requests.post(f"{BASE_URL}/rooms/")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    
    if response.status_code == 200:
        room_id = data.get("roomId")
        print(f"\n✓ Room created successfully: {room_id}")
        return room_id
    return None


def test_get_room(room_id):
    """Test getting room details"""
    print(f"\n=== Testing Get Room: {room_id} ===")
    response = requests.get(f"{BASE_URL}/rooms/{room_id}")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_autocomplete():
    """Test autocomplete endpoint"""
    print("\n=== Testing Autocomplete ===")
    
    test_cases = [
        {
            "code": "def calculate_sum(",
            "cursorPosition": 18,
            "language": "python"
        },
        {
            "code": "if x > 5:",
            "cursorPosition": 9,
            "language": "python"
        },
        {
            "code": "class MyClass:",
            "cursorPosition": 14,
            "language": "python"
        },
        {
            "code": "for i in ",
            "cursorPosition": 9,
            "language": "python"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\nTest Case {i}:")
        print(f"Code: {test_case['code']}")
        print(f"Cursor Position: {test_case['cursorPosition']}")
        
        response = requests.post(
            f"{BASE_URL}/autocomplete/",
            json=test_case
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        print("-" * 50)


def run_all_tests():
    """Run all API tests"""
    print("=" * 60)
    print("API TEST SUITE")
    print("=" * 60)
    
    # Test 1: Health check
    if not test_health():
        print("\n✗ Health check failed. Is the server running?")
        return
    
    # Test 2: Create room
    room_id = test_create_room()
    if not room_id:
        print("\n✗ Room creation failed")
        return
    
    # Test 3: Get room details
    test_get_room(room_id)
    
    # Test 4: Autocomplete
    test_autocomplete()
    
    print("\n" + "=" * 60)
    print("✓ All tests completed!")
    print(f"Room ID for WebSocket testing: {room_id}")
    print(f"WebSocket URL: ws://localhost:8000/ws/{room_id}")
    print("=" * 60)


if __name__ == "__main__":
    try:
        run_all_tests()
    except requests.exceptions.ConnectionError:
        print("\n✗ Could not connect to server. Please ensure:")
        print("  1. The server is running (python main.py or docker-compose up)")
        print("  2. The server is accessible at http://localhost:8000")
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
