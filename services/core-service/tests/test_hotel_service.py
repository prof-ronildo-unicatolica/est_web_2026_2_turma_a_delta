from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from app.services import hotel_service
from app.services.hotel_service import (
    CidadeJaExisteError,
    CidadeNaoEncontradaError,
    CidadeService,
    ComodidadeNaoEncontradaError,
    HotelComQuartosError,
    HotelNaoEncontradoError,
    HotelService,
    hotel_para_resposta,
)


@pytest.fixture
def db():
    session = Mock()
    session.scalars.return_value.all.return_value = []
    return session


@pytest.fixture
def repositorios(monkeypatch, db):
    cidade_repository = Mock()
    hotel_repository = Mock()

    monkeypatch.setattr(
        hotel_service,
        "CidadeRepository",
        Mock(return_value=cidade_repository),
    )
    monkeypatch.setattr(
        hotel_service,
        "HotelRepository",
        Mock(return_value=hotel_repository),
    )

    return cidade_repository, hotel_repository


def test_cidade_service_cria_com_nome_e_estado_normalizados(
    db, monkeypatch
):
    repository = Mock()
    repository.get_by_nome.return_value = None
    cidade = object()
    repository.create.return_value = cidade

    monkeypatch.setattr(
        hotel_service,
        "CidadeRepository",
        Mock(return_value=repository),
    )

    service = CidadeService(db)
    limite = {"type": "FeatureCollection", "features": []}

    resultado = service.criar("  Quixadá  ", " ce ", limite)

    assert resultado is cidade
    repository.get_by_nome.assert_called_once_with("Quixadá")
    repository.create.assert_called_once_with(
        nome="Quixadá",
        estado="CE",
        limite_territorial=limite,
    )


def test_cidade_service_rejeita_nome_duplicado(db, monkeypatch):
    repository = Mock()
    repository.get_by_nome.return_value = object()

    monkeypatch.setattr(
        hotel_service,
        "CidadeRepository",
        Mock(return_value=repository),
    )

    service = CidadeService(db)

    with pytest.raises(CidadeJaExisteError):
        service.criar("Quixadá", "CE", {})

    repository.create.assert_not_called()


def test_cidade_service_lista_cidades(db, monkeypatch):
    cidades = [object(), object()]
    repository = Mock()
    repository.list.return_value = cidades

    monkeypatch.setattr(
        hotel_service,
        "CidadeRepository",
        Mock(return_value=repository),
    )

    assert CidadeService(db).listar() == cidades


def test_hotel_service_cria_hotel_com_comodidades_sem_duplicar(
    db, repositorios
):
    cidades, hoteis = repositorios
    cidade_id = uuid4()
    comodidade_id = uuid4()
    cidade = object()
    hotel = SimpleNamespace(id=uuid4())

    cidades.get_by_id.return_value = cidade
    db.scalars.return_value.all.return_value = [comodidade_id]
    hoteis.create.return_value = hotel

    service = HotelService(db)

    resultado = service.criar(
        "  Hotel Central  ",
        cidade_id,
        4,
        {"type": "Point", "coordinates": [-39.0, -5.0]},
        [comodidade_id, comodidade_id],
    )

    assert resultado is hotel
    hoteis.create.assert_called_once_with(
        "Hotel Central",
        cidade_id,
        4,
        {"type": "Point", "coordinates": [-39.0, -5.0]},
        [comodidade_id],
    )


def test_hotel_service_cria_hotel_sem_comodidades(db, repositorios):
    cidades, hoteis = repositorios
    cidade_id = uuid4()
    hotel = SimpleNamespace(id=uuid4())

    cidades.get_by_id.return_value = object()
    hoteis.create.return_value = hotel

    resultado = HotelService(db).criar("Hotel", cidade_id)

    assert resultado is hotel
    db.scalars.assert_not_called()
    hoteis.create.assert_called_once_with(
        "Hotel",
        cidade_id,
        3,
        None,
        [],
    )


def test_hotel_service_rejeita_cidade_inexistente_ao_criar(
    db, repositorios
):
    cidades, hoteis = repositorios
    cidades.get_by_id.return_value = None

    with pytest.raises(CidadeNaoEncontradaError):
        HotelService(db).criar("Hotel", uuid4())

    hoteis.create.assert_not_called()


def test_hotel_service_rejeita_comodidade_inexistente(
    db, repositorios
):
    cidades, hoteis = repositorios
    cidade_id = uuid4()
    comodidade_id = uuid4()

    cidades.get_by_id.return_value = object()
    db.scalars.return_value.all.return_value = []

    with pytest.raises(ComodidadeNaoEncontradaError):
        HotelService(db).criar(
            "Hotel",
            cidade_id,
            comodidade_ids=[comodidade_id],
        )

    hoteis.create.assert_not_called()


def test_validar_comodidades_retorna_quando_lista_vazia(db, repositorios):
    service = HotelService(db)

    assert service._validar_comodidades([]) is None
    db.scalars.assert_not_called()


def test_hotel_service_lista_com_filtros(db, repositorios):
    cidades, hoteis = repositorios
    cidade_id = uuid4()
    resultado = [object()]

    cidades.get_by_id.return_value = object()
    hoteis.listar.return_value = resultado

    resposta = HotelService(db).listar_hoteis(
        cidade_id=cidade_id,
        estrelas_min=4,
        busca="Central",
    )

    assert resposta == resultado
    hoteis.listar.assert_called_once_with(
        cidade_id=cidade_id,
        estrelas_min=4,
        busca="Central",
    )


@pytest.mark.parametrize("estrelas", [0, 6, -1])
def test_hotel_service_rejeita_filtro_de_estrelas_invalido(
    db, repositorios, estrelas
):
    _, hoteis = repositorios

    with pytest.raises(ValueError, match="estrelas_min"):
        HotelService(db).listar_hoteis(estrelas_min=estrelas)

    hoteis.listar.assert_not_called()


def test_hotel_service_rejeita_cidade_inexistente_ao_listar(
    db, repositorios
):
    cidades, hoteis = repositorios
    cidades.get_by_id.return_value = None

    with pytest.raises(CidadeNaoEncontradaError):
        HotelService(db).listar_hoteis(cidade_id=uuid4())

    hoteis.listar.assert_not_called()


def test_hotel_service_obtem_hotel_existente(db, repositorios):
    _, hoteis = repositorios
    hotel = object()
    hotel_id = uuid4()
    hoteis.obter.return_value = hotel

    assert HotelService(db).obter_hotel(hotel_id) is hotel
    hoteis.obter.assert_called_once_with(hotel_id)


def test_hotel_service_rejeita_hotel_inexistente(db, repositorios):
    _, hoteis = repositorios
    hoteis.obter.return_value = None

    with pytest.raises(HotelNaoEncontradoError):
        HotelService(db).obter_hotel(uuid4())


def test_hotel_service_atualiza_hotel(db, repositorios):
    cidades, hoteis = repositorios
    hotel_id = uuid4()
    cidade_id = uuid4()
    comodidade_id = uuid4()
    hotel_atual = object()
    hotel_atualizado = SimpleNamespace(id=hotel_id)

    hoteis.obter.return_value = hotel_atual
    cidades.get_by_id.return_value = object()
    db.scalars.return_value.all.return_value = [comodidade_id]
    hoteis.update.return_value = hotel_atualizado

    resultado = HotelService(db).atualizar(
        hotel_id,
        nome="  Hotel Atualizado  ",
        cidade_id=cidade_id,
        categoria_estrelas=5,
        localizacao={"type": "Point", "coordinates": [-39.0, -5.0]},
        comodidade_ids=[comodidade_id, comodidade_id],
    )

    assert resultado is hotel_atualizado
    hoteis.update.assert_called_once_with(
        hotel_atual,
        nome="Hotel Atualizado",
        cidade_id=cidade_id,
        categoria_estrelas=5,
        localizacao={"type": "Point", "coordinates": [-39.0, -5.0]},
        comodidade_ids=[comodidade_id],
    )


def test_hotel_service_atualizacao_rejeita_cidade_inexistente(
    db, repositorios
):
    cidades, hoteis = repositorios
    hoteis.obter.return_value = object()
    cidades.get_by_id.return_value = None

    with pytest.raises(CidadeNaoEncontradaError):
        HotelService(db).atualizar(
            uuid4(),
            nome="Hotel",
            cidade_id=uuid4(),
            categoria_estrelas=3,
            localizacao=None,
        )

    hoteis.update.assert_not_called()


def test_hotel_service_remove_hotel_sem_quartos(db, repositorios):
    _, hoteis = repositorios
    hotel = SimpleNamespace(id=uuid4())
    hoteis.obter.return_value = hotel
    hoteis.delete.return_value = True

    assert HotelService(db).remover(uuid4()) is None
    hoteis.delete.assert_called_once_with(hotel)


def test_hotel_service_nao_remove_hotel_com_quartos(db, repositorios):
    _, hoteis = repositorios
    hotel = object()
    hoteis.obter.return_value = hotel
    hoteis.delete.return_value = False

    with pytest.raises(HotelComQuartosError):
        HotelService(db).remover(uuid4())


def test_hotel_para_resposta_converte_relacionamentos():
    cidade_id = uuid4()
    hotel_id = uuid4()
    comodidade_id = uuid4()

    hotel = SimpleNamespace(
        id=hotel_id,
        nome="Hotel Central",
        cidade_id=cidade_id,
        cidade=SimpleNamespace(
            id=cidade_id,
            nome="Quixadá",
            estado="CE",
            limite_territorial={"type": "FeatureCollection"},
        ),
        categoria_estrelas=4,
        localizacao={"type": "Point", "coordinates": [-39.0, -5.0]},
        comodidades=[
            SimpleNamespace(
                comodidade=SimpleNamespace(
                    id=comodidade_id,
                    nome="Wi-Fi",
                )
            )
        ],
    )

    resposta = hotel_para_resposta(hotel)

    assert resposta["id"] == hotel_id
    assert resposta["nome"] == "Hotel Central"
    assert resposta["cidade"]["nome"] == "Quixadá"
    assert resposta["cidade"]["estado"] == "CE"
    assert resposta["comodidades"] == [
        {"id": comodidade_id, "nome": "Wi-Fi"}
    ]
