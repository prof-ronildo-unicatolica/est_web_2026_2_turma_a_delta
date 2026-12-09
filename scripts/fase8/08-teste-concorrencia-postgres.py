import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError

from app.core.database import SessionLocal
from app.models.cidade import Cidade
from app.models.hotel import Hotel
from app.models.quarto import Quarto
from app.models.reserva import Reserva
from app.models.usuario import Usuario

identificador = uuid.uuid4().hex[:12]
barreira = threading.Barrier(2)

db = SessionLocal()
cidade = Cidade(
    nome=f"FASE8-{identificador}",
    estado="CE",
    limite_territorial={},
)
usuario1 = Usuario(
    nome="Teste Concorrencia 1",
    email=f"fase8-1-{identificador}@example.test",
    senha_hash="hash-teste",
)
usuario2 = Usuario(
    nome="Teste Concorrencia 2",
    email=f"fase8-2-{identificador}@example.test",
    senha_hash="hash-teste",
)

try:
    db.add_all([cidade, usuario1, usuario2])
    db.flush()

    hotel = Hotel(
        nome=f"Hotel FASE8 {identificador}",
        cidade_id=cidade.id,
        categoria_estrelas=3,
    )
    db.add(hotel)
    db.flush()

    quarto = Quarto(
        hotel_id=hotel.id,
        numero="F8",
        tipo="Teste",
        preco_diaria=Decimal("100.00"),
        max_adultos=2,
        max_criancas=1,
    )
    db.add(quarto)
    db.commit()

    cidade_id = cidade.id
    quarto_id = quarto.id
    usuario_ids = [usuario1.id, usuario2.id]
    checkin = date.today() + timedelta(days=120)
    checkout = checkin + timedelta(days=3)

except Exception:
    db.rollback()
    db.close()
    raise
else:
    db.close()


def tentar_reserva(usuario_id):
    sessao = SessionLocal()
    reserva = Reserva(
        usuario_id=usuario_id,
        quarto_id=quarto_id,
        data_checkin=checkin,
        data_checkout=checkout,
        quantidade_adultos=1,
        quantidade_criancas=0,
        quantidade_bebes=0,
        valor_total=Decimal("300.00"),
        status="Pendente",
    )

    try:
        barreira.wait(timeout=15)
        sessao.add(reserva)
        sessao.commit()
        return "ACEITA"
    except IntegrityError as erro:
        sessao.rollback()
        if "ex_reservas_quarto_periodo" in str(erro.orig):
            return "REJEITADA_PELA_RESTRICAO"
        raise
    finally:
        sessao.close()


resultados = []

try:
    with ThreadPoolExecutor(max_workers=2) as executor:
        futuros = [
            executor.submit(tentar_reserva, usuario_id)
            for usuario_id in usuario_ids
        ]
        resultados = [futuro.result(timeout=30) for futuro in futuros]

    print("RESULTADOS:", resultados)
    print("RESERVAS ACEITAS:", resultados.count("ACEITA"))
    print(
        "REJEITADAS PELA RESTRICAO:",
        resultados.count("REJEITADA_PELA_RESTRICAO"),
    )

    if resultados.count("ACEITA") != 1:
        raise AssertionError("Esperada exatamente uma reserva aceita")

    if resultados.count("REJEITADA_PELA_RESTRICAO") != 1:
        raise AssertionError("Esperada uma rejeicao pela restricao PostgreSQL")

    print("RESULTADO: TESTE DE CONCORRENCIA APROVADO")

finally:
    limpeza = SessionLocal()
    try:
        limpeza.execute(
            delete(Reserva).where(Reserva.quarto_id == quarto_id)
        )
        limpeza.execute(delete(Quarto).where(Quarto.id == quarto_id))
        limpeza.execute(delete(Hotel).where(Hotel.cidade_id == cidade_id))
        limpeza.execute(delete(Cidade).where(Cidade.id == cidade_id))
        limpeza.execute(delete(Usuario).where(Usuario.id.in_(usuario_ids)))
        limpeza.commit()
        print("LIMPEZA: REGISTROS TEMPORARIOS REMOVIDOS")
    except Exception:
        limpeza.rollback()
        raise
    finally:
        limpeza.close()
