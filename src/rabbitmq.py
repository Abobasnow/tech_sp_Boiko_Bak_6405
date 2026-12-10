import pickle
import aio_pika


async def publish_new_post_event(post_title: str, tag_name: str):
    connection = await aio_pika.connect_robust("amqp://guest:guest@rabbitmq/")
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