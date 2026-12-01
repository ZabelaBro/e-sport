import pytest

from app.models.excecoes import ConflitoError, DadoInvalidoError
from app.models.jogador import Jogador
from app.models.partida import Amistosa, Classificatoria, Final, Partida
from app.models.time import Time


def _criar_time_completo(time_id: int, nome: str, id_inicial_jogador: int) -> Time:
    jogadores = [
        Jogador(id_inicial_jogador + i, f"Jogador {i + 1}", f"{nome}_p{i + 1}")
        for i in range(Time.TOTAL_TITULARES)
    ]
    return Time(time_id, nome, jogadores)


@pytest.fixture
def time_alpha() -> Time:
    return _criar_time_completo(1, "Alpha", 1)


@pytest.fixture
def time_beta() -> Time:
    return _criar_time_completo(2, "Beta", 10)


@pytest.fixture
def time_incompleto() -> Time:
    jogadores = [
        Jogador(100 + i, f"Incompleto {i + 1}", f"inc_{i + 1}")
        for i in range(Time.TOTAL_TITULARES - 1)
    ]
    return Time(3, "Incompleto", jogadores)


def test_partida_abstrata_nao_pode_ser_instanciada(time_alpha: Time, time_beta: Time):
    with pytest.raises(TypeError):
        Partida(1, time_alpha, time_beta)  # type: ignore[abstract]


def test_bloqueio_de_times_incompletos(time_alpha: Time, time_incompleto: Time):
    with pytest.raises(DadoInvalidoError, match="times completos"):
        Classificatoria(1, time_alpha, time_incompleto)

    with pytest.raises(DadoInvalidoError, match="times completos"):
        Amistosa(2, time_incompleto, time_alpha)


def test_bloqueio_mesmo_time(time_alpha: Time):
    with pytest.raises(DadoInvalidoError, match="si mesmo"):
        Final(1, time_alpha, time_alpha)


def test_encapsulamento_e_regras_registrar_resultado(time_alpha: Time, time_beta: Time):
    partida = Classificatoria(1, time_alpha, time_beta)

    assert partida.placar_a == 0
    assert partida.placar_b == 0
    assert partida.placar == (0, 0)
    assert partida.finalizada is False

    # Propriedades são somente leitura
    with pytest.raises(AttributeError):
        partida.placar_a = 10  # type: ignore[misc]

    # Apenas administrador pode registrar resultado
    with pytest.raises(DadoInvalidoError, match="administrador"):
        partida.registrar_resultado(2, 1, is_admin=False)

    # Placar negativo não é permitido
    with pytest.raises(DadoInvalidoError, match="negativos"):
        partida.registrar_resultado(-1, 2, is_admin=True)

    # Registro válido pelo administrador
    partida.registrar_resultado(2, 0, is_admin=True)
    assert partida.placar == (2, 0)
    assert partida.finalizada is True

    # Não permite alterar partida já finalizada
    with pytest.raises(ConflitoError, match="já foi finalizada"):
        partida.registrar_resultado(2, 1, is_admin=True)


def test_proibicao_de_empate_em_partidas_competitivas(time_alpha: Time, time_beta: Time):
    classificatoria = Classificatoria(1, time_alpha, time_beta)
    with pytest.raises(DadoInvalidoError, match="empate"):
        classificatoria.registrar_resultado(1, 1, is_admin=True)

    final = Final(2, time_alpha, time_beta)
    with pytest.raises(DadoInvalidoError, match="empate"):
        final.registrar_resultado(2, 2, is_admin=True)


def test_amistosa_permite_empate_e_calcula_pontos(time_alpha: Time, time_beta: Time):
    amistosa_empate = Amistosa(1, time_alpha, time_beta)
    amistosa_empate.registrar_resultado(1, 1, is_admin=True)
    assert amistosa_empate.calcular_pontos() == {time_alpha.id: 0, time_beta.id: 0}

    amistosa_vitoria = Amistosa(2, time_alpha, time_beta)
    amistosa_vitoria.registrar_resultado(2, 1, is_admin=True)
    assert amistosa_vitoria.calcular_pontos() == {time_alpha.id: 1, time_beta.id: 0}


def test_classificatoria_calcula_pontos(time_alpha: Time, time_beta: Time):
    partida = Classificatoria(1, time_alpha, time_beta)
    partida.registrar_resultado(0, 2, is_admin=True)
    assert partida.calcular_pontos() == {time_beta.id: 3, time_alpha.id: 0}


def test_final_calcula_pontos(time_alpha: Time, time_beta: Time):
    partida = Final(1, time_alpha, time_beta)
    partida.registrar_resultado(3, 2, is_admin=True)
    assert partida.calcular_pontos() == {time_alpha.id: 5, time_beta.id: 1}


def test_polimorfismo_calcular_pontos_sem_verificar_tipo(
    time_alpha: Time, time_beta: Time
):
    partidas: list[Partida] = [
        Amistosa(1, time_alpha, time_beta),
        Classificatoria(2, time_alpha, time_beta),
        Final(3, time_alpha, time_beta),
    ]
    for partida in partidas:
        partida.registrar_resultado(2, 1, is_admin=True)

    resultados = [partida.calcular_pontos() for partida in partidas]
    assert resultados == [
        {time_alpha.id: 1, time_beta.id: 0},
        {time_alpha.id: 3, time_beta.id: 0},
        {time_alpha.id: 5, time_beta.id: 1},
    ]
