import asyncio
import logging

from app.core.database import SessionLocal
from app.core.rabbitmq import close_rabbitmq
from app.services.outbox_service import publish_pending_events

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

INTERVAL_SECONDS = 5


async def run() -> None:
    logger.info("Publicador da Outbox iniciado.")

    try:
        while True:
            db = SessionLocal()

            try:
                published = await publish_pending_events(db, batch_size=50)

                if published:
                    logger.info(
                        "%s evento(s) publicado(s) com confirmação.",
                        published,
                    )
            except Exception:
                logger.exception("Erro durante o processamento da Outbox.")
                db.rollback()
            finally:
                db.close()

            await asyncio.sleep(INTERVAL_SECONDS)
    finally:
        await close_rabbitmq()


if __name__ == "__main__":
    asyncio.run(run())