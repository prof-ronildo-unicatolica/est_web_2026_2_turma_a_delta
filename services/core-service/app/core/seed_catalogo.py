
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.cidade import Cidade
from app.models.hotel import Hotel
from app.models.quarto import Quarto


# Catálogo demonstrativo: nomes fictícios para fins acadêmicos.
# Cada cidade possui dois hotéis.
CATALOGO = {
    "Fortaleza": [
        ("Hotel Vale das Pedras", 3, 249.90),
        ("Hotel Beira-Mar Fortaleza", 4, 389.90),
    ],
    "Caucaia": [
        ("Hotel Dunas de Caucaia", 3, 219.90),
        ("Pousada Lagoa do Cumbuco", 4, 319.90),
    ],
    "Aquiraz": [
        ("Hotel Praia Bela", 4, 359.90),
        ("Pousada Porto das Dunas", 3, 279.90),
    ],
    "Aracati": [
        ("Hotel Encanto de Canoa", 4, 349.90),
        ("Pousada Brisa de Aracati", 3, 229.90),
    ],
    "Beberibe": [
        ("Hotel Falésias do Sol", 4, 329.90),
        ("Pousada Morro Branco", 3, 239.90),
    ],
    "Jijoca de Jericoacoara": [
        ("Hotel Vila das Dunas", 4, 459.90),
        ("Pousada Lagoa Azul", 3, 299.90),
    ],
    "Camocim": [
        ("Hotel Costa de Camocim", 4, 319.90),
        ("Pousada Ilha do Amor", 3, 239.90),
    ],
    "Sobral": [
        ("Hotel Centro de Sobral", 3, 189.90),
        ("Hotel Sertão Executivo", 4, 279.90),
    ],
    "Tianguá": [
        ("Hotel Serra da Ibiapaba", 4, 289.90),
        ("Pousada Mirante Verde", 3, 199.90),
    ],
    "Guaramiranga": [
        ("Hotel Montanhas do Ceará", 4, 379.90),
        ("Pousada Recanto da Serra", 3, 269.90),
    ],
    "Quixadá": [
        ("Hotel Monólitos", 3, 189.90),
        ("Pousada Pedra do Cruzeiro", 3, 219.90),
    ],
    "Canindé": [
        ("Hotel Sertão Premium", 3, 329.90),
        ("Pousada Caminho de São Francisco", 3, 199.90),
    ],
    "Crato": [
        ("Hotel Chapada do Araripe", 4, 299.90),
        ("Pousada Vale do Cariri", 3, 219.90),
    ],
    "Juazeiro do Norte": [
        ("Hotel Romeiros do Cariri", 4, 319.90),
        ("Pousada Padre Cícero", 3, 229.90),
    ],
    "Iguatu": [
        ("Hotel Centro Sul", 3, 199.90),
        ("Pousada Lagoa de Iguatu", 3, 179.90),
    ],
}


def seed_catalogo() -> None:
    db: Session = SessionLocal()

    try:
        cidades_db: dict[str, Cidade] = {}

        # Criação idempotente das cidades.
        for nome in CATALOGO:
            cidade = db.scalar(
                select(Cidade).where(Cidade.nome == nome)
            )

            if cidade is None:
                cidade = Cidade(
                    nome=nome,
                    estado="CE",
                    limite_territorial={},
                )
                db.add(cidade)
                db.flush()

            cidades_db[nome] = cidade

        # Criação idempotente dos hotéis e de seus quartos.
        for cidade_nome, hoteis in CATALOGO.items():
            cidade = cidades_db[cidade_nome]

            for hotel_nome, estrelas, preco_diaria in hoteis:
                hotel = db.scalar(
                    select(Hotel).where(
                        Hotel.nome == hotel_nome,
                        Hotel.cidade_id == cidade.id,
                    )
                )

                if hotel is None:
                    hotel = Hotel(
                        nome=hotel_nome,
                        cidade_id=cidade.id,
                        categoria_estrelas=estrelas,
                    )
                    db.add(hotel)
                    db.flush()

                # Cada hotel recebe pelo menos um quarto demonstrativo.
                quarto = db.scalar(
                    select(Quarto).where(
                        Quarto.hotel_id == hotel.id,
                        Quarto.numero == "101",
                    )
                )

                if quarto is None:
                    db.add(
                        Quarto(
                            hotel_id=hotel.id,
                            numero="101",
                            tipo="Casal",
                            preco_diaria=preco_diaria,
                            max_adultos=2,
                            max_criancas=1,
                        )
                    )
                elif quarto.preco_diaria == 0:
                    quarto.preco_diaria = preco_diaria

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
