import pytest

from app.models.jogador import Jogador
from app.models.time import Time
from app.models.excecoes import (
    ConflitoError,
    DadoInvalidoError,
    NaoEncontradoError,
)
from app.controllers.time_controller import TimeController
from app.data.repositorio import RepositorioJson


@pytest.fixture
def jogadores() -> list[Jogador]:
    return [
        Jogador(i, f"Jogador {i}", f"Player{i}")
        for i in range(1, 7)
    ]


@pytest.fixture
def time() -> Time:
    return Time(1, "Alpha")


@pytest.fixture
def controller(tmp_path, jogadores) -> TimeController:
    repositorio = RepositorioJson(tmp_path / "times.json")
    repositorio_jogadores = RepositorioJson(
        tmp_path / "jogadores.json"
    )
    repositorio_partidas = RepositorioJson(
        tmp_path / "partidas.json"
    )

    for jogador in jogadores:
        repositorio_jogadores.salvar({
            "id": jogador.id,
            "nome": jogador.nome,
            "nickname": jogador.nickname,
        })

    return TimeController(
        repositorio,
        repositorio_jogadores,
        repositorio_partidas
    )


# Testes do Model

def test_criar_time(time: Time):
    assert time.id == 1
    assert time.nome == "Alpha"
    assert time.jogadores == []


def test_id_invalido():
    with pytest.raises(DadoInvalidoError):
        Time(0, "Alpha")


def test_nome_vazio():
    with pytest.raises(DadoInvalidoError):
        Time(1, "")


def test_alterar_nome(time: Time):
    time.nome = "Beta"

    assert time.nome == "Beta"


def test_alteracao_nome_invalido(time: Time):
    with pytest.raises(DadoInvalidoError):
        time.nome = ""

    assert time.nome == "Alpha"


# RN01 - Composição dos times

def test_time_completo(time: Time, jogadores):
    for jogador in jogadores[:5]:
        time.adicionar_jogador(jogador)

    assert len(time.jogadores) == 5
    assert time.esta_completo() is True


def test_time_incompleto(time: Time, jogadores):
    for jogador in jogadores[:4]:
        time.adicionar_jogador(jogador)

    assert len(time.jogadores) == 4
    assert time.esta_completo() is False


def test_limite_de_jogadores(time: Time, jogadores):
    for jogador in jogadores[:5]:
        time.adicionar_jogador(jogador)

    with pytest.raises(ConflitoError):
        time.adicionar_jogador(jogadores[5])

    assert len(time.jogadores) == 5


# RN02 - Exclusividade de jogadores

def test_jogador_duplicado(time: Time, jogadores):
    time.adicionar_jogador(jogadores[0])

    with pytest.raises(ConflitoError):
        time.adicionar_jogador(jogadores[0])

    assert len(time.jogadores) == 1


def test_jogador_em_dois_times(jogadores):
    time_alpha = Time(1, "Alpha")
    time_beta = Time(2, "Beta")

    time_alpha.adicionar_jogador(jogadores[0])

    with pytest.raises(ConflitoError):
        time_beta.validar_exclusividade(
            jogadores[0],
            [time_alpha, time_beta]
        )


def test_remover_jogador(time: Time, jogadores):
    time.adicionar_jogador(jogadores[0])
    time.remover_jogador(jogadores[0])

    assert time.jogadores == []


def test_remover_jogador_inexistente(time: Time, jogadores):
    with pytest.raises(NaoEncontradoError):
        time.remover_jogador(jogadores[0])


# Testes do Controller

def test_cadastrar_time(controller: TimeController):
    controller.cadastrar(1, "Alpha", [1, 2, 3, 4, 5])

    assert controller.buscar(1) == {
        "id": 1,
        "nome": "Alpha",
        "jogadores": [1, 2, 3, 4, 5],
    }


def test_cadastro_time_duplicado(controller: TimeController):
    controller.cadastrar(1, "Alpha", [])

    with pytest.raises(ConflitoError):
        controller.cadastrar(1, "Beta", [])


def test_buscar_time_inexistente(controller: TimeController):
    with pytest.raises(NaoEncontradoError):
        controller.buscar(99)


def test_cadastrar_com_jogador_inexistente(
    controller: TimeController
):
    with pytest.raises(NaoEncontradoError):
        controller.cadastrar(1, "Alpha", [99])

    assert controller.listar() == []


def test_impedir_jogador_em_dois_times(
    controller: TimeController
):
    controller.cadastrar(1, "Alpha", [1, 2])

    with pytest.raises(ConflitoError):
        controller.cadastrar(2, "Beta", [1])

    assert len(controller.listar()) == 1


def test_alterar_time(controller: TimeController):
    controller.cadastrar(1, "Alpha", [1, 2])

    controller.alterar(1, "Beta", [1, 2, 3])

    assert controller.buscar(1) == {
        "id": 1,
        "nome": "Beta",
        "jogadores": [1, 2, 3],
    }


def test_impedir_alteracao_com_jogador_de_outro_time(
    controller: TimeController
):
    controller.cadastrar(1, "Alpha", [1, 2])
    controller.cadastrar(2, "Beta", [3, 4])

    with pytest.raises(ConflitoError):
        controller.alterar(2, "Beta", [1, 3, 4])

    assert controller.buscar(2)["jogadores"] == [3, 4]


def test_remover_time(controller: TimeController):
    controller.cadastrar(1, "Alpha", [])

    controller.remover(1)

    with pytest.raises(NaoEncontradoError):
        controller.buscar(1)


def test_impedir_exclusao_time_vinculado(
    controller: TimeController, tmp_path
):
    controller.cadastrar(1, "Alpha", [1])
    controller.cadastrar(2, "Beta", [2])

    repositorio_partidas = RepositorioJson(
        tmp_path / "partidas.json"
    )

    repositorio_partidas.salvar({
        "id": 1,
        "time_a_id": 1,
        "time_b_id": 2,
    })

    with pytest.raises(ConflitoError):
        controller.remover(1)

    assert controller.buscar(1)["id"] == 1