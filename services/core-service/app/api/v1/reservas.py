
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.rabbitmq import (
    QUEUE_AUDITORIA,
    QUEUE_SOLICITACOES_RESERVA,
)
from app.models.outbox_event import OutboxEvent
from app.models.quarto import Quarto
from app.models.reserva import Reserva
from app.models.usuario import Usuario
from app.schemas.reserva import (
    ReservaCreateSchema,
    ReservaResponseSchema,
)

router = APIRouter(prefix="/reservas", tags=["Reservas"])


def _reserva_ou_404(
    reserva_id: UUID,
    db: Session,
    usuario_atual: Usuario,
) -> Reserva:
    reserva = db.scalar(
        select(Reserva).where(Reserva.id == reserva_id)
    )

    if reserva is None or (
        not usuario_atual.is_admin
        and reserva.usuario_id != usuario_atual.id
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reserva não encontrada",
        )

    return reserva


@router.post(
    "",
    response_model=ReservaResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
async def criar_reserva(
    payload: ReservaCreateSchema,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    """
    Cria uma reserva e registra seus eventos na Outbox
    dentro da mesma transação PostgreSQL.
    """

    # 1. Verifica se o quarto existe.
    quarto = db.scalar(
        select(Quarto).where(
            Quarto.id == payload.quarto_id
        )
    )

    if quarto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quarto não encontrado",
        )

    # 2. Valida a capacidade de adultos.
    if payload.quantidade_adultos > quarto.max_adultos:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"Este quarto acomoda no máximo "
                f"{quarto.max_adultos} adulto(s)."
            ),
        )

    # 3. Valida a capacidade de crianças.
    if payload.quantidade_criancas > quarto.max_criancas:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"Este quarto acomoda no máximo "
                f"{quarto.max_criancas} criança(s)."
            ),
        )

    # 4. Verifica conflitos de reservas.
    # A restrição de exclusão do PostgreSQL continua sendo
    # a proteção definitiva contra reservas sobrepostas.
    conflito = db.scalar(
        select(Reserva).where(
            Reserva.quarto_id == payload.quarto_id,
            Reserva.status != "Cancelada",
            Reserva.data_checkin < payload.data_checkout,
            Reserva.data_checkout > payload.data_checkin,
        )
    )

    if conflito is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Quarto indisponível para o período selecionado."
            ),
        )

    # 5. Calcula o valor da hospedagem.
    diarias = (
        payload.data_checkout - payload.data_checkin
    ).days

    valor_total = quarto.preco_diaria * diarias

    # 6. Define o prazo de cancelamento.
    data_limite_cancelamento = None

    if payload.tarifa_tipo == "Reembolsavel":
        data_limite_cancelamento = (
            payload.data_checkin - timedelta(days=2)
        )

    # 7. Cria a reserva.
    reserva = Reserva(
        usuario_id=usuario_atual.id,
        quarto_id=payload.quarto_id,
        data_checkin=payload.data_checkin,
        data_checkout=payload.data_checkout,
        quantidade_adultos=payload.quantidade_adultos,
        quantidade_criancas=payload.quantidade_criancas,
        quantidade_bebes=payload.quantidade_bebes,
        early_checkin=payload.early_checkin,
        late_checkout=payload.late_checkout,
        necessita_berco=payload.necessita_berco,
        tarifa_tipo=payload.tarifa_tipo,
        data_limite_cancelamento=data_limite_cancelamento,
        valor_multa_cancelamento=Decimal("0.00"),
        valor_total=valor_total,
        status="Pendente",
    )

    try:
        # 8. Adiciona a reserva à transação.
        db.add(reserva)

        # Executa o INSERT para obter o ID da reserva,
        # mas ainda NÃO confirma a transação.
        db.flush()

        timestamp = datetime.now(timezone.utc).isoformat()

        # 9. Define os eventos que serão persistidos.
        eventos = [
            {
                "evento": "RESERVA_SOLICITADA",
                "fila": QUEUE_AUDITORIA,
                "detalhes": {
                    "valor_total": str(reserva.valor_total),
                },
            },
            {
                "evento": "RESERVA_EM_FILA",
                "fila": QUEUE_AUDITORIA,
                "detalhes": {
                    "status": reserva.status,
                },
            },
            {
                "evento": "RESERVA_PROCESSAMENTO_SOLICITADO",
                "fila": QUEUE_SOLICITACOES_RESERVA,
                "detalhes": {},
            },
        ]

        # 10. Registra todos os eventos na Outbox.
        for item in eventos:
            evento_outbox = OutboxEvent(
                event_type=item["evento"],
                queue_name=item["fila"],
                aggregate_type="Reserva",
                aggregate_id=str(reserva.id),
                payload={
                    "evento": item["evento"],
                    "reserva_id": str(reserva.id),
                    "usuario_id": str(reserva.usuario_id),
                    "timestamp": timestamp,
                    "detalhes": item["detalhes"],
                },
            )

            db.add(evento_outbox)

        # 11. Confirma reserva e eventos atomicamente.
        db.commit()

        # Atualiza a instância com os dados persistidos.
        db.refresh(reserva)

        return reserva

    except Exception:
        # Se qualquer operação falhar, desfaz tanto a reserva
        # quanto os eventos ainda não confirmados.
        db.rollback()
        raise


@router.get(
    "",
    response_model=list[ReservaResponseSchema],
)
def listar_reservas(
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    """
    Lista as reservas do usuário autenticado.
    Administradores podem visualizar todas as reservas.
    """

    query = select(Reserva).order_by(
        Reserva.data_checkin.desc()
    )

    if not usuario_atual.is_admin:
        query = query.where(
            Reserva.usuario_id == usuario_atual.id
        )

    return db.scalars(query).all()


@router.get(
    "/{reserva_id}",
    response_model=ReservaResponseSchema,
)
def obter_reserva(
    reserva_id: UUID,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    """
    Retorna uma reserva específica, respeitando as permissões.
    """

    return _reserva_ou_404(
        reserva_id,
        db,
        usuario_atual,
    )


@router.patch(
    "/{reserva_id}/cancelar",
    response_model=ReservaResponseSchema,
)
def cancelar_reserva(
    reserva_id: UUID,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_current_user),
):
    """
    Cancela uma reserva do usuário autenticado.
    """

    reserva = _reserva_ou_404(
        reserva_id,
        db,
        usuario_atual,
    )

    # Evita processar novamente uma reserva já cancelada.
    if reserva.status == "Cancelada":
        return reserva

    # Recupera as condições financeiras da reserva.
    tarifa_tipo = getattr(
        reserva,
        "tarifa_tipo",
        "Reembolsavel",
    )

    valor_total = (
        getattr(
            reserva,
            "valor_total",
            Decimal("0.00"),
        )
        or Decimal("0.00")
    )

    data_limite = getattr(
        reserva,
        "data_limite_cancelamento",
        None,
    )

    # Calcula a multa de cancelamento.
    if tarifa_tipo == "Nao Reembolsavel":
        multa = valor_total

    elif (
        data_limite is not None
        and date.today() > data_limite
    ):
        multa = valor_total

    else:
        multa = Decimal("0.00")

    try:
        reserva.valor_multa_cancelamento = multa
        reserva.status = "Cancelada"

        db.commit()
        db.refresh(reserva)

        return reserva

    except Exception:
        db.rollback()
        raise
