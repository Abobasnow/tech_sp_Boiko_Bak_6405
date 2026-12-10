import asyncio
import websockets
import json
import socket

socket.create_connection()


async def main():
    async with websockets.connect("ws://localhost:8001/ws") as websocket:
        print("Подключились к WebSocket-серверу!!!")

        while True:
            message = await websocket.recv()
            data = json.loads(message)

            print(data["message"])


asyncio.run(main())