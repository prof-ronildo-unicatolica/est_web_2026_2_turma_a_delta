import asyncio
from datetime import datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest

from app.services.catalogo_sync_service import CatalogoSyncService


@pytest.fixture
def hotel_catalogo():
    cidade_id = uuid4()
    hotel_id = uuid4()
    quarto_id = uuid4()
    comodidade_id = uuid4()

    cidade = SimpleNamespace(
        id=cidade_id,
        nome="Quixadá",
        estado="CE",
        limite_territorial={
            "type": "FeatureCollection",
            "features": [],
        },
    )

    comodidade = SimpleNamespace(
        comodidade=SimpleNamespace(
            id=comodidade_id,
            nome="Wi-Fi",
        )
    )

    quarto = SimpleNamespace(
        id=quarto_id,
        numero="101",
        tipo="Suíte",
        preco_diaria=Decimal("250.50"),
        max_adultos=2,
        max_criancas=1,
    )

    avaliacao = SimpleNamespace(
        nota=5,
        comentario="Excelente",
        data_publicacao=datetime(2026, 1, 10, 12, 0),
        usuario=SimpleNamespace(nome="Maria"),
    )

    hotel = SimpleNamespace(
        id=hotel_id,
        nome="Hotel Central",
        categoria_estrelas=4,
        cidade=cidade,
        localizacao={
            "type": "Point",
            "coordinates": [-39.0, -5.0],
        },
        comodidades=[comodidade],
        quartos=[quarto],
        avaliacoes=[avaliacao],
    )

    return hotel


@pytest.fixture
def service():
    db = Mock()
    repository = Mock()
    repository.upsert_hotel = AsyncMock()
    return CatalogoSyncService(db, repository)


def test_construir_documento_hotel_com_dados_completos(
    service, hotel_catalogo
):
    documento = service.construir_documento_hotel(hotel_catalogo)

    assert documento["_id"] == str(hotel_catalogo.id)
    assert documento["nome"] == "Hotel Central"
    assert documento["categoria_estrelas"] == 4
    assert documento["cidade"]["cidade_id"] == str(
        hotel_catalogo.cidade.id
    )
    assert documento["cidade"]["nome"] == "Quixadá"
    assert documento["cidade"]["estado"] == "CE"
    assert documento["cidade"]["coordenadas"] == hotel_catalogo.localizacao
    assert documento["comodidades"] == ["Wi-Fi"]
    assert documento["quartos"] == [
        {
            "quarto_id": str(hotel_catalogo.quartos[0].id),
            "numero": "101",
            "tipo": "Suíte",
            "preco_diaria": 250.5,
            "max_adultos": 2,
            "max_criancas": 1,
        }
    ]
    assert documento["media_avaliacao"] == 5.0
    assert documento["avaliacoes_recentes"] == [
        {
            "usuario_nome": "Maria",
            "nota": 5,
            "comentario": "Excelente",
            "data": hotel_catalogo.avaliacoes[0].data_publicacao,
        }
    ]


def test_construir_documento_aceita_hotel_sem_localizacao(
    service, hotel_catalogo
):
    hotel_catalogo.localizacao = None

    documento = service.construir_documento_hotel(hotel_catalogo)

    assert documento["cidade"]["coordenadas"] is None


def test_construir_documento_ignora_associacao_sem_comodidade(
    service, hotel_catalogo
):
    hotel_catalogo.comodidades.append(
        SimpleNamespace(comodidade=None)
    )

    documento = service.construir_documento_hotel(hotel_catalogo)

    assert documento["comodidades"] == ["Wi-Fi"]


def test_construir_documento_sem_quartos_e_avaliacoes(
    service, hotel_catalogo
):
    hotel_catalogo.quartos = []
    hotel_catalogo.avaliacoes = []

    documento = service.construir_documento_hotel(hotel_catalogo)

    assert documento["quartos"] == []
    assert documento["media_avaliacao"] == 0.0
    assert documento["avaliacoes_recentes"] == []


def test_construir_documento_calcula_media_e_ordena_avaliacoes(
    service, hotel_catalogo
):
    data_base = datetime(2026, 1, 1)
    avaliacoes = []

    for indice in range(12):
        avaliacoes.append(
            SimpleNamespace(
                nota=(indice % 5) + 1,
                comentario=None if indice == 0 else f"Comentário {indice}",
                data_publicacao=data_base + timedelta(days=indice),
                usuario=SimpleNamespace(nome=f"Usuário {indice}"),
            )
        )

    hotel_catalogo.avaliacoes = avaliacoes

    documento = service.construir_documento_hotel(hotel_catalogo)

    assert documento["media_avaliacao"] == round(
        sum(item.nota for item in avaliacoes) / len(avaliacoes),
        2,
    )
    assert len(documento["avaliacoes_recentes"]) == 10
    assert documento["avaliacoes_recentes"][0]["usuario_nome"] == (
        "Usuário 11"
    )
    assert documento["avaliacoes_recentes"][-1]["usuario_nome"] == (
        "Usuário 2"
    )
    assert documento["avaliacoes_recentes"][-1]["comentario"] == (
        "Comentário 2"
    )


def test_carregar_hotel_consulta_com_relacionamentos(
    service, hotel_catalogo
):
    consulta = service.db.query.return_value
    consulta.options.return_value = consulta
    consulta.filter.return_value = consulta
    consulta.first.return_value = hotel_catalogo

    resultado = service.carregar_hotel(hotel_catalogo.id)

    assert resultado is hotel_catalogo
    service.db.query.assert_called_once()
    consulta.options.assert_called_once()
    consulta.filter.assert_called_once()
    consulta.first.assert_called_once()


def test_carregar_hotel_retorna_none_quando_nao_encontrado(service):
    consulta = service.db.query.return_value
    consulta.options.return_value = consulta
    consulta.filter.return_value = consulta
    consulta.first.return_value = None

    assert service.carregar_hotel(uuid4()) is None


def test_sincronizar_hotel_publica_documento_no_catalogo(
    service, hotel_catalogo, monkeypatch
):
    documento = {"_id": str(hotel_catalogo.id), "nome": "Hotel Central"}

    monkeypatch.setattr(
        service,
        "carregar_hotel",
        Mock(return_value=hotel_catalogo),
    )
    monkeypatch.setattr(
        service,
        "construir_documento_hotel",
        Mock(return_value=documento),
    )

    resultado = asyncio.run(service.sincronizar_hotel(hotel_catalogo.id))

    assert resultado == documento
    service.catalogo_repository.upsert_hotel.assert_awaited_once_with(
        str(hotel_catalogo.id),
        documento,
    )


def test_sincronizar_hotel_rejeita_hotel_inexistente(
    service, monkeypatch
):
    hotel_id = uuid4()

    monkeypatch.setattr(
        service,
        "carregar_hotel",
        Mock(return_value=None),
    )

    with pytest.raises(ValueError, match="não encontrado"):
        asyncio.run(service.sincronizar_hotel(hotel_id))

    service.catalogo_repository.upsert_hotel.assert_not_awaited()


def test_sincronizar_hotel_aceita_hotel_sem_localizacao(
    service, hotel_catalogo, monkeypatch
):
    hotel_catalogo.localizacao = None

    monkeypatch.setattr(
        service,
        "carregar_hotel",
        Mock(return_value=hotel_catalogo),
    )

    resultado = asyncio.run(service.sincronizar_hotel(hotel_catalogo.id))

    assert resultado["cidade"]["coordenadas"] is None
    service.catalogo_repository.upsert_hotel.assert_awaited_once_with(
        str(hotel_catalogo.id),
        resultado,
    )
