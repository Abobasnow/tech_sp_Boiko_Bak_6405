import asyncio
import pickle
import aio_pika
import orjson
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import List
import os
from pathlib import Path
from urllib.parse import quote_plus

app = FastAPI()

def get_rabbitmq_url() -> str:
    file_path = os.getenv("RABBITMQ_PASSWORD_FILE")
    if file_path and Path(file_path).is_file():
        password = Path(file_path).read_text(encoding="utf-8").strip()
    else:
        password = os.getenv("RABBITMQ_PASSWORD", "guest")

    user = os.getenv("RABBITMQ_USER", "sno_mq")
    host = os.getenv("RABBITMQ_HOST", "rabbitmq")
    return f"amqp://{user}:{quote_plus(password)}@{host}/"

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"[WebSocket] Клиент подключился. Всего онлайн: {len(self.active_connections)}", flush=True)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        print(f"[WebSocket] Клиент отключился. Всего онлайн: {len(self.active_connections)}", flush=True)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)


manager = ConnectionManager()

offline_messages = []


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)

    if offline_messages:
        print(f"[WebSocket] Отправляем накопленные сообщения ({len(offline_messages)} шт.)", flush=True)
        for msg in offline_messages:
            await websocket.send_text(msg)
        offline_messages.clear()

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


async def consume_rabbitmq():
    while True:
        try:
            print("[RabbitMQ] Пытаемся подключиться...", flush=True)
            connection = await aio_pika.connect_robust(get_rabbitmq_url())
            print("[RabbitMQ] Успешно подключились!", flush=True)
            break
        except Exception as e:
            print(f"[RabbitMQ] Ошибка: {e}. Ждем 3 секунды...", flush=True)
            await asyncio.sleep(3)

    async with connection:
        channel = await connection.channel()
        queue = await channel.declare_queue("notifications_queue", durable=True)
        print("[RabbitMQ] Ожидаем сообщения...", flush=True)

        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                async with message.process():
                    data_dict = pickle.loads(message.body)
                    data_str = orjson.dumps(data_dict).decode('utf-8')

                    print(f"[RabbitMQ] Получено (pickle): {data_dict['title']}", flush=True)

                    if manager.active_connections:
                        await manager.broadcast(data_str)
                    else:
                        print(f"[RabbitMQ] Клиентов нет. Сохраняем в офлайн.", flush=True)
                        offline_messages.append(data_str)


@app.on_event("startup")
async def startup_event():
    asyncio.create_task(consume_rabbitmq())

# import asyncio
# import pickle
# import aio_pika
# import orjson
# import websockets
# from websockets.exceptions import ConnectionClosed
#
# active_connections = set()
# offline_messages = []
#
#
# async def broadcast(message: str):
#     for connection in list(active_connections):
#         try:
#             await connection.send(message)
#         except ConnectionClosed:
#             active_connections.discard(connection)
#
#
# async def ws_handler(websocket):
#     path = getattr(websocket, "path", None) or websocket.request.path
#     if path != "/ws":
#         await websocket.close(code=1008, reason="Unsupported path")
#         return
#
#     active_connections.add(websocket)
#     print(f"[WebSocket] Клиент подключился. Всего онлайн: {len(active_connections)}", flush=True)
#
#     try:
#         if offline_messages:
#             print(f"[WebSocket] Отправляем накопленные сообщения ({len(offline_messages)} шт.)", flush=True)
#             for msg in offline_messages:
#                 await websocket.send(msg)
#             offline_messages.clear()
#
#         async for _ in websocket:
#             pass
#     except ConnectionClosed:
#         pass
#     finally:
#         active_connections.discard(websocket)
#         print(f"[WebSocket] Клиент отключился. Всего онлайн: {len(active_connections)}", flush=True)
#
#
# async def consume_rabbitmq():
#     while True:
#         try:
#             print("[RabbitMQ] Пытаемся подключиться...", flush=True)
#             connection = await aio_pika.connect_robust("amqp://guest:guest@rabbitmq/")
#             print("[RabbitMQ] Успешно подключились!", flush=True)
#             break
#         except Exception as e:
#             print(f"[RabbitMQ] Ошибка: {e}. Ждем 3 секунды...", flush=True)
#             await asyncio.sleep(3)
#
#     async with connection:
#         channel = await connection.channel()
#         queue = await channel.declare_queue("notifications_queue", durable=True)
#         print("[RabbitMQ] Ожидаем сообщения...", flush=True)
#
#         async with queue.iterator() as queue_iter:
#             async for message in queue_iter:
#                 async with message.process():
#                     data_dict = pickle.loads(message.body)
#                     data_str = orjson.dumps(data_dict).decode("utf-8")
#
#                     print(f"[RabbitMQ] Получено (pickle): {data_dict['title']}", flush=True)
#
#                     if active_connections:
#                         await broadcast(data_str)
#                     else:
#                         print("[RabbitMQ] Клиентов нет. Сохраняем в офлайн.", flush=True)
#                         offline_messages.append(data_str)
#
#
# async def main():
#     async with websockets.serve(ws_handler, "0.0.0.0", 8001):
#         print("[WebSocket] Сервер запущен на ws://0.0.0.0:8001/ws", flush=True)
#         await consume_rabbitmq()
#
#
# if __name__ == "__main__":
#     asyncio.run(main())