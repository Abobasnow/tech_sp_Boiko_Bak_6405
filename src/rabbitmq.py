import os
import pickle
from pathlib import Path
from urllib.parse import quote_plus
import aio_pika


def get_rabbitmq_url() -> str:
    file_path = os.getenv("RABBITMQ_PASSWORD_FILE")
    if file_path and Path(file_path).is_file():
        password = Path(file_path).read_text(encoding="utf-8").strip()
    else:
        password = os.getenv("RABBITMQ_PASSWORD", "guest")

    user = os.getenv("RABBITMQ_USER", "sno_mq")
    host = os.getenv("RABBITMQ_HOST", "rabbitmq")
    return f"amqp://{user}:{quote_plus(password)}@{host}/"


async def publish_new_post_event(post_title: str, tag_name: str):
    connection = await aio_pika.connect_robust(get_rabbitmq_url())
    async with connection:
        channel = await connection.channel()
        await channel.declare_queue("notifications_queue", durable=True)

        payload = {
            "event": "new_post",
            "title": post_title,
            "tag": tag_name,
            "message": f"Вышла новая статья: {post_title} (Тег: {tag_name})"
        }
        message_body = pickle.dumps(payload)

        await channel.default_exchange.publish(
            aio_pika.Message(
                body=message_body,
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            ),
            routing_key="notifications_queue",
        )
        print(f"[API] Событие (pickle) отправлено в RabbitMQ: {post_title}", flush=True)