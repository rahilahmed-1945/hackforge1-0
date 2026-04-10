import asyncio
import websockets
import json

async def test_ws():
    uri = "ws://localhost:8008/ws"
    try:
        async with websockets.connect(uri) as websocket:
            print("Connected!")
            response = await websocket.recv()
            print(f"Received: {response[:100]}...")
    except Exception as e:
        print(f"Failed to connect: {e}")

if __name__ == "__main__":
    asyncio.run(test_ws())
