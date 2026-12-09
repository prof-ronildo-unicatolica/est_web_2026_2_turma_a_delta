import asyncio
import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import delete, select

from app.core.database import SessionLocal
from app.core.mongo import (
    COLLECTION_HISTORICO_AUDITORIA,
    mongo_client,
    mongo_db,
)
from app.core.rabbitmq import QUEUE_AUDITORIA, QUEUE_SOLICITACOES_RESERVA
from app.models.cidade import Cidade
from app.models.hotel import Hotel
from app.models.outbox_event import OutboxEvent
from app.models.quarto import Quarto
from app.models.reserva import Reserva
from app.models.usuario import Usuario


async def main():
    identificador = uuid.uuid4().hex[:12]
    db = SessionLocal()

    cidade_id = None
    hotel_id = None
    quarto_id = None
    usuario_id = None
    reserva_id = None
    aprovado = False

    try:
        cidade = Cidade(
            nome=f"FASE8-E2E-{identificador}",
            estado="CE",
            limite_territorial={},
        )
        usuario = Usuario(
            nome="Teste E2E FASE8",
            email=f"fase8-e2e-{identificador}@example.test",
            senha_hash="hash-teste",
        )

        db.add_all([cidade, usuario])
        db.flush()

        hotel = Hotel(
            nome=f"Hotel E2E {identificador}",
            cidade_id=cidade.id,
            categoria_estrelas=3,
        )
        db.add(hotel)
        db.flush()

        quarto = Quarto(
            hotel_id=hotel.id,
            numero="E2E",
            tipo="Teste",
            preco_diaria=Decimal("100.00"),
            max_adultos=2,
            max_criancas=1,
        )
        db.add(quarto)
        db.flush()

        reserva = Reserva(
            usuario_id=usuario.id,
            quarto_id=quarto.id,
            data_checkin=date.today() + timedelta(days=120),
            data_checkout=date.today() + timedelta(days=122),
            quantidade_adultos=1,
            quantidade_criancas=0,
            quantidade_bebes=0,
            early_checkin=False,
            late_checkout=False,
            necessita_berco=False,
            tarifa_tipo="Reembolsavel",
            data_limite_cancelamento=date.today() + timedelta(days=118),
            valor_multa_cancelamento=Decimal("0.00"),
            valor_total=Decimal("200.00"),
            status="Pendente",
        )
        db.add(reserva)
        db.flush()

        cidade_id = cidade.id
        hotel_id = hotel.id
        quarto_id = quarto.id
        usuario_id = usuario.id
        reserva_id = reserva.id

        timestamp = datetime.now(timezone.utc).isoformat()

        eventos = [
            (
                "RESERVA_SOLICITADA",
                QUEUE_AUDITORIA,
                {"valor_total": "200.00"},
            ),
            (
                "RESERVA_EM_FILA",
                QUEUE_AUDITORIA,
                {"status": "Pendente"},
            ),
            (
                "RESERVA_PROCESSAMENTO_SOLICITADO",
                QUEUE_SOLICITACOES_RESERVA,
                {},
            ),
        ]

        for evento, fila, detalhes in eventos:
            db.add(
                OutboxEvent(
                    event_type=evento,
                    queue_name=fila,
                    aggregate_type="Reserva",
                    aggregate_id=str(reserva_id),
                    payload={
                        "evento": evento,
                        "reserva_id": str(reserva_id),
                        "usuario_id": str(usuario_id),
                        "timestamp": timestamp,
                        "detalhes": detalhes,
                    },
                )
            )

        db.commit()

        print("RESERVA TEMPORARIA:", reserva_id)
        print("EVENTOS INSERIDOS NA OUTBOX:", len(eventos))
        print("AGUARDANDO PUBLICADOR E WORKERS...")

        auditoria = mongo_db[COLLECTION_HISTORICO_AUDITORIA]
        for tentativa in range(60):
            db.expire_all()

            reserva_atual = db.scalar(
                select(Reserva).where(Reserva.id == reserva_id)
            )
            eventos_outbox = list(
                db.scalars(
                    select(OutboxEvent).where(
                        OutboxEvent.aggregate_id == str(reserva_id)
                    )
                ).all()
            )
            documentos = await auditoria.find(
                {"reserva_id": str(reserva_id)}
            ).to_list(length=20)

            tipos_auditoria = {
                documento.get("evento") for documento in documentos
            }
            outbox_publicada = (
                len(eventos_outbox) == 3
                and all(evento.published_at is not None for evento in eventos_outbox)
            )
            auditoria_completa = {
                "RESERVA_SOLICITADA",
                "RESERVA_EM_FILA",
                "PAGAMENTO_APROVADO",
            }.issubset(tipos_auditoria)

            if (
                reserva_atual is not None
                and reserva_atual.status == "Confirmada"
                and outbox_publicada
                and auditoria_completa
            ):
                aprovado = True
                break

            await asyncio.sleep(2)

        db.expire_all()
        reserva_final = db.scalar(
            select(Reserva).where(Reserva.id == reserva_id)
        )
        eventos_finais = list(
            db.scalars(
                select(OutboxEvent).where(
                    OutboxEvent.aggregate_id == str(reserva_id)
                )
            ).all()
        )
        documentos_finais = await auditoria.find(
            {"reserva_id": str(reserva_id)}
        ).to_list(length=20)

        print("STATUS FINAL:", reserva_final.status if reserva_final else "NAO ENCONTRADA")
        print("EVENTOS OUTBOX PUBLICADOS:", sum(
            evento.published_at is not None for evento in eventos_finais
        ), "/", len(eventos_finais))
        print("EVENTOS REGISTRADOS NO MONGO:", sorted(
            documento.get("evento", "") for documento in documentos_finais
        ))

        if not aprovado:
            raise AssertionError(
                "Fluxo E2E nao concluiu dentro do tempo limite."
            )

        print("RESULTADO: TESTE E2E DOS WORKERS APROVADO")

    finally:
        if aprovado:
            if reserva_id is not None:
                await mongo_db[COLLECTION_HISTORICO_AUDITORIA].delete_many(
                    {"reserva_id": str(reserva_id)}
                )

            try:
                if reserva_id is not None:
                    db.execute(
                        delete(OutboxEvent).where(
                            OutboxEvent.aggregate_id == str(reserva_id)
                        )
                    )
                    db.execute(
                        delete(Reserva).where(Reserva.id == reserva_id)
                    )
                if quarto_id is not None:
                    db.execute(delete(Quarto).where(Quarto.id == quarto_id))
                if hotel_id is not None:
                    db.execute(delete(Hotel).where(Hotel.id == hotel_id))
                if cidade_id is not None:
                    db.execute(delete(Cidade).where(Cidade.id == cidade_id))
                if usuario_id is not None:
                    db.execute(delete(Usuario).where(Usuario.id == usuario_id))
                db.commit()
                print("LIMPEZA: REGISTROS TEMPORARIOS REMOVIDOS")
            except Exception:
                db.rollback()
                raise
        else:
            db.rollback()
            print("LIMPEZA ADIADA: registros preservados para investigacao")
            if reserva_id is not None:
                print("RESERVA PRESERVADA:", reserva_id)

        db.close()
        mongo_client.close()


if __name__ == "__main__":
    asyncio.run(main())
