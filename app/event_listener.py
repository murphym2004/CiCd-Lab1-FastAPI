import asyncio
import os
import sys

import aio_pika
from dotenv import load_dotenv

load_dotenv()
RABBIT_URL = os.environ["RABBIT_URL"]
QUEUE_NAME = sys.argv[1] if len(sys.argv) > 1 else "lab8.notify"


async def main():
    async with await aio_pika.connect_robust(RABBIT_URL) as connection:
        channel = await connection.channel()
        queue = await channel.get_queue(QUEUE_NAME)
        print(f"Listening to {QUEUE_NAME}...")

        async with queue.iterator() as messages:
            async for message in messages:
                async with message.process():
                    print(message.routing_key, message.body.decode())


if __name__ == "__main__":
    asyncio.run(main())