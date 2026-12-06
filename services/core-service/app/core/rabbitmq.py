
import asyncio
import json
import logging
from typing import Any

import aio_pika
from aio_pika.abc import AbstractRobustConnection

from app.core.config import settings


logger = logging.getLogger(__name__)

QUEUE_SOLICITACOES_RESERVA = "solicitacoes-reserva"
QUEUE_AUDITORIA = "audit.logs"
QUEUE_SYNC_CATALOGO = "catalogo-sync"

_connection: AbstractRobustConnection | None = None
_connection_lock = asyncio.Lock()


async def _get_connection() -> AbstractRobustConnection:
    """
    Retorna uma conexão robusta compartilhada com o RabbitMQ.

    A conexão é reutilizada durante a execução do processo.
    O connect_robust permite reconexão automática em caso de
    interrupções temporárias.
    """
    global _connection

    async with _connection_lock:
        if _connection is None or _connection.is_closed:
            logger.info("Conectando ao RabbitMQ...")

            _connection = await aio_pika.connect_robust(
                settings.RABBITMQ_URL,
                client_properties={
                    "connection_name": "meucheckin-core-service"
                },
            )

            logger.info("Conexão RabbitMQ estabelecida.")

        return _connection


async def publish_event(
    queue_name: str,
    event_data: dict[str, Any],
) -> None:
    """
    Publica um evento de forma persistente em uma fila durável.

    - Reutiliza a conexão robusta.
    - Declara a fila como durável.
    - Habilita publisher confirms.
    - Utiliza mensagem persistente.
    - Aguarda a confirmação da publicação.
    - Propaga falhas para que o chamador possa tratá-las.
    """
    if not queue_name or not queue_name.strip():
        raise ValueError("O nome da fila não pode ser vazio.")

    if not isinstance(event_data, dict):
        raise TypeError("O conteúdo do evento deve ser um dicionário.")

    connection = await _get_connection()
    channel = None

    try:
        channel = await connection.channel(
            publisher_confirms=True,
            on_return_raises=True,
        )

        queue = await channel.declare_queue(
            queue_name,
            durable=True,
        )

        body = json.dumps(
            event_data,
            ensure_ascii=False,
            default=str,
        ).encode("utf-8")

        message = aio_pika.Message(
            body=body,
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            content_type="application/json",
            content_encoding="utf-8",
        )

        confirmation = await channel.default_exchange.publish(
            message,
            routing_key=queue.name,
            mandatory=True,
        )

        if confirmation is False:
            raise RuntimeError(
                f"RabbitMQ não confirmou a publicação na fila {queue_name}."
            )

        logger.info(
            "Evento publicado e confirmado. Fila: %s",
            queue_name,
        )

    except Exception:
        logger.exception(
            "Falha ao publicar evento na fila %s.",
            queue_name,
        )
        raise

    finally:
        if channel is not None and not channel.is_closed:
            await channel.close()


async def close_rabbitmq() -> None:
    """
    Encerra a conexão compartilhada com o RabbitMQ.

    Deve ser chamada durante o encerramento controlado
    da aplicação ou do worker.
    """
    global _connection

    async with _connection_lock:
        if _connection is not None and not _connection.is_closed:
            await _connection.close()
            logger.info("Conexão RabbitMQ encerrada.")

        _connection = None
