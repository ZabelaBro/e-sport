from pathlib import Path

import pytest
from fastapi import HTTPException

from app.controllers.partida_controller import PartidaController
from app.data.repositorio import RepositorioJson
from app.routes import partida_routes
from main import app


def _popular_times(
    repo_jogadores: RepositorioJson,
    repo_times: RepositorioJson,
) -> None:
    for i in range(1, 6):
        repo_jogadores.salvar({"id": i, "nome": f"Alpha {i}", "nickname": f"a{i}"})
    for i in range(6, 11):
        repo_jogadores.salvar({"id": i, "nome": f"Beta {i}", "nickname": f"b{i}"})
    for i in range(11, 15):
        repo_jogadores.salvar({"id": i, "nome": f"Gamma {i}", "nickname": f"g{i}"})

    repo_times.salvar({"id": 1, "nome": "Alpha", "jogadores": [1, 2, 3, 4, 5]})
    repo_times.salvar({"id": 2, "nome": "Beta", "jogadores": [6, 7, 8, 9, 10]})
    repo_times.salvar({"id": 3, "nome": "Gamma Incompleto", "jogadores": [11, 12, 13, 14]})


@pytest.fixture
def setup_rotas(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> PartidaController:
    repo_jogadores = RepositorioJson(tmp_path / "jogadores.json")
    repo_times = RepositorioJson(tmp_path / "times.json")
    repo_partidas = RepositorioJson(tmp_path / "partidas.json")
    _popular_times(repo_jogadores, repo_times)

    controller_teste = PartidaController(repo_partidas, repo_times, repo_jogadores)
    monkeypatch.setattr(partida_routes, "controller", controller_teste)
    return controller_teste


def test_rotas_registradas_no_app():
    caminhos = set(app.openapi()["paths"].keys())
    assert "/partidas" in caminhos
    assert "/partidas/{id}" in caminhos
    assert "/classificacao" in caminhos


def test_crud_partidas_e_filtro_por_tipo(setup_rotas: PartidaController):
    # Criar partidas de diferentes tipos
    p1 = partida_routes.cadastrar_partida(
        partida_routes.PartidaCadastro(id=1, tipo="amistosa", time_a_id=1, time_b_id=2)
    )
    assert p1["tipo"] == "amistosa"
    assert p1["finalizada"] is False

    partida_routes.cadastrar_partida(
        partida_routes.PartidaCadastro(id=2, tipo="classificatoria", time_a_id=1, time_b_id=2)
    )
    partida_routes.cadastrar_partida(
        partida_routes.PartidaCadastro(id=3, tipo="final", time_a_id=2, time_b_id=1)
    )

    # ID duplicado -> 409
    with pytest.raises(HTTPException) as exc_dup:
        partida_routes.cadastrar_partida(
            partida_routes.PartidaCadastro(id=1, tipo="amistosa", time_a_id=1, time_b_id=2)
        )
    assert exc_dup.value.status_code == 409

    # Listar todas
    todas = partida_routes.listar_partidas(tipo=None)
    assert len(todas) == 3

    # Filtrar por ?tipo=
    apenas_final = partida_routes.listar_partidas(tipo="final")
    assert [p["id"] for p in apenas_final] == [3]

    # Tipo inválido -> 422
    with pytest.raises(HTTPException) as exc_tipo:
        partida_routes.listar_partidas(tipo="torneio")
    assert exc_tipo.value.status_code == 422

    # Buscar por ID
    busca = partida_routes.buscar_partida(2)
    assert busca["tipo"] == "classificatoria"

    # Buscar inexistente -> 404
    with pytest.raises(HTTPException) as exc_404:
        partida_routes.buscar_partida(999)
    assert exc_404.value.status_code == 404

    # Registrar resultado sem admin -> 422
    with pytest.raises(HTTPException) as exc_admin:
        partida_routes.registrar_resultado_partida(
            2,
            partida_routes.PartidaResultado(placar_a=2, placar_b=0, is_admin=False),
        )
    assert exc_admin.value.status_code == 422

    # Registrar resultado válido
    atualizada = partida_routes.registrar_resultado_partida(
        2,
        partida_routes.PartidaResultado(placar_a=2, placar_b=0, is_admin=True),
    )
    assert atualizada["finalizada"] is True
    assert atualizada["placar_a"] == 2

    # Alterar partida já finalizada -> 409
    with pytest.raises(HTTPException) as exc_fin:
        partida_routes.registrar_resultado_partida(
            2,
            partida_routes.PartidaResultado(placar_a=3, placar_b=1, is_admin=True),
        )
    assert exc_fin.value.status_code == 409

    # Remover partida
    resp_del = partida_routes.remover_partida(1)
    assert resp_del.status_code == 204
    with pytest.raises(HTTPException) as exc_removida:
        partida_routes.buscar_partida(1)
    assert exc_removida.value.status_code == 404


def test_bloqueio_time_incompleto_na_rota(setup_rotas: PartidaController):
    with pytest.raises(HTTPException) as exc_inc:
        partida_routes.cadastrar_partida(
            partida_routes.PartidaCadastro(id=10, tipo="classificatoria", time_a_id=1, time_b_id=3)
        )
    assert exc_inc.value.status_code == 422


def test_calculo_classificacao_polimorfico_rn06(setup_rotas: PartidaController):
    # Amistosa: Alpha 2 x 1 Beta -> Alpha +1, Beta +0
    partida_routes.cadastrar_partida(
        partida_routes.PartidaCadastro(id=1, tipo="amistosa", time_a_id=1, time_b_id=2)
    )
    partida_routes.registrar_resultado_partida(
        1, partida_routes.PartidaResultado(placar_a=2, placar_b=1, is_admin=True)
    )

    # Classificatória: Alpha 2 x 0 Beta -> Alpha +3, Beta +0
    partida_routes.cadastrar_partida(
        partida_routes.PartidaCadastro(id=2, tipo="classificatoria", time_a_id=1, time_b_id=2)
    )
    partida_routes.registrar_resultado_partida(
        2, partida_routes.PartidaResultado(placar_a=2, placar_b=0, is_admin=True)
    )

    # Final: Beta 3 x 2 Alpha -> Beta +5, Alpha +1
    partida_routes.cadastrar_partida(
        partida_routes.PartidaCadastro(id=3, tipo="final", time_a_id=2, time_b_id=1)
    )
    partida_routes.registrar_resultado_partida(
        3, partida_routes.PartidaResultado(placar_a=3, placar_b=2, is_admin=True)
    )

    # Partida não finalizada não deve contar
    partida_routes.cadastrar_partida(
        partida_routes.PartidaCadastro(id=4, tipo="classificatoria", time_a_id=1, time_b_id=2)
    )

    tabela = partida_routes.obter_classificacao()

    # Alpha: 1 + 3 + 1 = 5 pts, 2 vitórias, saldo +2
    # Beta:  0 + 0 + 5 = 5 pts, 1 vitória,  saldo -2
    # Alpha fica em 1º no desempate por vitórias
    assert tabela[0]["time_id"] == 1
    assert tabela[0]["posicao"] == 1
    assert tabela[0]["pontos"] == 5
    assert tabela[0]["vitorias"] == 2
    assert tabela[0]["partidas_jogadas"] == 3

    assert tabela[1]["time_id"] == 2
    assert tabela[1]["posicao"] == 2
    assert tabela[1]["pontos"] == 5
    assert tabela[1]["vitorias"] == 1
    assert tabela[1]["partidas_jogadas"] == 3
