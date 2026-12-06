
import logging
from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.rabbitmq import publish_event
from app.models.outbox_event import OutboxEvent

logger = logging.getLogger(__name__)


async def publish_pending_events(
    db: Session,
    batch_size: int = 50,
) -> int:
    """
    Publica um lote de eventos pendentes da Outbox.

    Cada evento é selecionado no máximo uma vez por execução.
    Cada publicação possui sua própria transação.

    O bloqueio FOR UPDATE SKIP LOCKED impede que publicadores
    concorrentes processem simultaneamente o mesmo evento no PostgreSQL.

    A sessão deve estar disponível para o serviço controlar suas
    transações. O publicador utiliza uma sessão exclusiva por ciclo.

    Retorna a quantidade de eventos publicados com sucesso.
    """
    if batch_size < 1:
        raise ValueError("batch_size deve ser maior que zero.")

    # Seleciona os IDs uma única vez. Um evento que falhar não será
    # selecionado novamente até a próxima execução do publicador.
    try:
        event_ids: list[UUID] = list(
            db.scalars(
                select(OutboxEvent.id)
                .where(OutboxEvent.published_at.is_(None))
                .order_by(OutboxEvent.created_at, OutboxEvent.id)
                .limit(batch_size)
            ).all()
        )
        db.commit()
    except Exception:
        db.rollback()
        raise

    published_count = 0

    for event_id in event_ids:
        try:
            with db.begin():
                event = db.scalar(
                    select(OutboxEvent)
                    .where(
                        OutboxEvent.id == event_id,
                        OutboxEvent.published_at.is_(None),
                    )
                    .with_for_update(skip_locked=True)
                )

                # Outro publicador pode ter processado o evento
                # depois da seleção inicial.
                if event is None:
                    continue

                event.attempts += 1

                message: dict[str, Any] = {
                    **event.payload,
                    "event_id": str(event.id),
                    "event_type": event.event_type,
                }

                try:
                    await publish_event(event.queue_name, message)

                except Exception as exc:
                    event.last_error = str(exc)[:4000]

                    logger.exception(
                        "Falha ao publicar evento %s na fila %s. "
                        "Tentativa %s.",
                        event.id,
                        event.queue_name,
                        event.attempts,
                    )

                    # A transação confirma attempts e last_error.
                    # published_at permanece NULL para o próximo ciclo.

                else:
                    event.published_at = datetime.now(timezone.utc)
                    event.last_error = None
                    published_count += 1

        except Exception:
            db.rollback()
            logger.exception(
                "Erro ao processar o evento %s da Outbox.",
                event_id,
            )
            raise

    return published_count
