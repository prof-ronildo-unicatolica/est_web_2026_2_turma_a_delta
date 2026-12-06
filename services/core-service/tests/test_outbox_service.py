
from uuid import uuid4

import pytest

from app.models.outbox_event import OutboxEvent
from app.services import outbox_service


def criar_evento(outbox_db_session):
    """
    Cria e persiste um evento pendente na Outbox.
    """
    event = OutboxEvent(
        event_type="RESERVA_SOLICITADA",
        queue_name="audit.logs",
        aggregate_type="Reserva",
        aggregate_id=str(uuid4()),
        payload={
            "evento": "RESERVA_SOLICITADA",
            "reserva_id": str(uuid4()),
        },
    )

    outbox_db_session.add(event)
    outbox_db_session.commit()

    return event


@pytest.mark.asyncio
async def test_publica_evento_pendente(
    outbox_db_session,
    monkeypatch,
):
    event = criar_evento(outbox_db_session)
    recebido = {}

    async def fake_publish(queue_name, payload):
        recebido["queue_name"] = queue_name
        recebido["payload"] = payload

    monkeypatch.setattr(
        outbox_service,
        "publish_event",
        fake_publish,
    )

    total = await outbox_service.publish_pending_events(
        outbox_db_session
    )

    assert total == 1
    assert event.published_at is not None
    assert event.attempts == 1
    assert event.last_error is None

    assert recebido["queue_name"] == "audit.logs"
    assert recebido["payload"]["event_id"] == str(event.id)
    assert recebido["payload"]["event_type"] == "RESERVA_SOLICITADA"


@pytest.mark.asyncio
async def test_falha_rabbitmq_mantem_evento_pendente(
    outbox_db_session,
    monkeypatch,
):
    event = criar_evento(outbox_db_session)

    async def fake_publish(queue_name, payload):
        raise RuntimeError("RabbitMQ indisponível")

    monkeypatch.setattr(
        outbox_service,
        "publish_event",
        fake_publish,
    )

    total = await outbox_service.publish_pending_events(
        outbox_db_session
    )

    assert total == 0
    assert event.published_at is None
    assert event.attempts == 1
    assert "RabbitMQ indisponível" in event.last_error


@pytest.mark.asyncio
async def test_reprocessa_evento_apos_recuperacao_do_rabbitmq(
    outbox_db_session,
    monkeypatch,
):
    event = criar_evento(outbox_db_session)
    chamadas = {"total": 0}

    async def fake_publish(queue_name, payload):
        chamadas["total"] += 1

        if chamadas["total"] == 1:
            raise RuntimeError("Falha temporária")

    monkeypatch.setattr(
        outbox_service,
        "publish_event",
        fake_publish,
    )

    primeira_execucao = await outbox_service.publish_pending_events(
        outbox_db_session
    )

    assert primeira_execucao == 0
    assert event.published_at is None
    assert event.attempts == 1

    segunda_execucao = await outbox_service.publish_pending_events(
        outbox_db_session
    )

    assert segunda_execucao == 1
    assert event.published_at is not None
    assert event.attempts == 2
    assert event.last_error is None


@pytest.mark.asyncio
async def test_event_id_permanece_igual_nas_tentativas(
    outbox_db_session,
    monkeypatch,
):
    event = criar_evento(outbox_db_session)

    event_id_original = str(event.id)
    ids_recebidos = []

    async def fake_publish(queue_name, payload):
        ids_recebidos.append(payload["event_id"])

        if len(ids_recebidos) == 1:
            raise RuntimeError("Falha temporária")

    monkeypatch.setattr(
        outbox_service,
        "publish_event",
        fake_publish,
    )

    await outbox_service.publish_pending_events(
        outbox_db_session
    )

    await outbox_service.publish_pending_events(
        outbox_db_session
    )

    assert ids_recebidos == [
        event_id_original,
        event_id_original,
    ]
