import asyncio
import json
import logging
from uuid import UUID

import aio_pika

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.mongo import mongo_client, mongo_db
from app.core.rabbitmq import QUEUE_SYNC_CATALOGO
from app.repositories.mongo.catalogo_repository import CatalogoRepository
from app.services.catalogo_sync_service import CatalogoSyncService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def process_message(message: aio_pika.IncomingMessage) -> None:
    try:
        data = json.loads(message.body.decode("utf-8"))
        acao = data["acao"]
        hotel_id = str(UUID(data["hotel_id"]))

        if acao not in {"upsert", "delete"}:
            raise ValueError(f"Ação inválida: {acao}")

    except (ValueError, KeyError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        logger.error("Mensagem inválida na fila de catálogo: %s", exc)
        await message.reject(requeue=False)
        return

    async with message.process(requeue=True):
        repository = CatalogoRepository(mongo_db)

        if acao == "delete":
            await repository.delete_hotel(hotel_id)
            logger.info("Hotel %s removido do catálogo MongoDB", hotel_id)
            return

        db = SessionLocal()
        try:
            service = CatalogoSyncService(db, repository)
            await service.sincronizar_hotel(UUID(hotel_id))
            logger.info("Hotel %s sincronizado no catálogo MongoDB", hotel_id)
        finally:
            db.close()


async def main() -> None:
    connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)

    async with connection:
        channel = await connection.channel()
        await channel.set_qos(prefetch_count=1)

        queue = await channel.declare_queue(
            QUEUE_SYNC_CATALOGO,
            durable=True,
        )

        await queue.consume(process_message)
        logger.info("Worker de sincronização de catálogo aguardando mensagens")
        await asyncio.Future()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    finally:
        mongo_client.close()
