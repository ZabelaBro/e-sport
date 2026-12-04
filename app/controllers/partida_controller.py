from typing import Any

from app.data.repositorio import Repositorio
from app.models.excecoes import ConflitoError, DadoInvalidoError, NaoEncontradoError
from app.models.jogador import Jogador
from app.models.partida import Amistosa, Classificatoria, Final, Partida
from app.models.time import Time


TIPOS_PARTIDA: dict[str, type[Partida]] = {
    "amistosa": Amistosa,
    "classificatoria": Classificatoria,
    "final": Final,
}


class PartidaController:
    """Controlador CRUD de partidas e cálculo polimórfico da classificação (RN06)."""

    def __init__(
        self,
        repositorio: Repositorio,
        repositorio_times: Repositorio,
        repositorio_jogadores: Repositorio,
    ):
        self._repositorio = repositorio
        self._repositorio_times = repositorio_times
        self._repositorio_jogadores = repositorio_jogadores

    def _normalizar_tipo(self, tipo: str) -> str:
        tipo_normalizado = tipo.strip().lower()
        if tipo_normalizado not in TIPOS_PARTIDA:
            tipos_validos = ", ".join(TIPOS_PARTIDA.keys())
            raise DadoInvalidoError(
                f"Tipo de partida inválido: '{tipo}'. Use um dos valores: {tipos_validos}."
            )
        return tipo_normalizado

    def _carregar_jogador(self, id: int) -> Jogador:
        dados = self._repositorio_jogadores.buscar_por_id(id)
        if dados is None:
            raise NaoEncontradoError(f"Jogador {id} não encontrado.")
        return Jogador(dados["id"], dados["nome"], dados["nickname"])

    def _carregar_time(self, id: int) -> Time:
        dados = self._repositorio_times.buscar_por_id(id)
        if dados is None:
            raise NaoEncontradoError(f"Time {id} não encontrado.")
        jogadores = [self._carregar_jogador(j_id) for j_id in dados["jogadores"]]
        return Time(dados["id"], dados["nome"], jogadores)

    def _reconstruir_partida(self, dados: dict[str, Any]) -> Partida:
        tipo = self._normalizar_tipo(dados["tipo"])
        classe_partida = TIPOS_PARTIDA[tipo]
        time_a = self._carregar_time(dados["time_a_id"])
        time_b = self._carregar_time(dados["time_b_id"])
        partida = classe_partida(dados["id"], time_a, time_b)
        if dados.get("finalizada"):
            partida.registrar_resultado(
                dados["placar_a"],
                dados["placar_b"],
                is_admin=True,
            )
        return partida

    def _converter_dados(self, partida: Partida, tipo: str) -> dict[str, Any]:
        return {
            "id": partida.id,
            "tipo": tipo,
            "time_a_id": partida.time_a.id,
            "time_b_id": partida.time_b.id,
            "placar_a": partida.placar_a,
            "placar_b": partida.placar_b,
            "finalizada": partida.finalizada,
        }

    def listar(self, tipo: str | None = None) -> list[dict[str, Any]]:
        partidas = self._repositorio.listar()
        if tipo is None:
            return partidas
        tipo_normalizado = self._normalizar_tipo(tipo)
        return [
            p for p in partidas if str(p.get("tipo", "")).strip().lower() == tipo_normalizado
        ]

    def buscar(self, id: int) -> dict[str, Any]:
        partida = self._repositorio.buscar_por_id(id)
        if partida is None:
            raise NaoEncontradoError("Partida não encontrada.")
        return partida

    def cadastrar(
        self,
        id: int,
        tipo: str,
        time_a_id: int,
        time_b_id: int,
    ) -> dict[str, Any]:
        if self._repositorio.buscar_por_id(id) is not None:
            raise ConflitoError("Já existe uma partida com esse ID.")

        tipo_normalizado = self._normalizar_tipo(tipo)
        classe_partida = TIPOS_PARTIDA[tipo_normalizado]
        time_a = self._carregar_time(time_a_id)
        time_b = self._carregar_time(time_b_id)

        partida = classe_partida(id, time_a, time_b)
        dados = self._converter_dados(partida, tipo_normalizado)
        return self._repositorio.salvar(dados)

    def registrar_resultado(
        self,
        id: int,
        placar_a: int,
        placar_b: int,
        is_admin: bool = False,
    ) -> dict[str, Any]:
        dados_existentes = self.buscar(id)
        tipo_normalizado = self._normalizar_tipo(dados_existentes["tipo"])
        partida = self._reconstruir_partida(dados_existentes)

        partida.registrar_resultado(placar_a, placar_b, is_admin=is_admin)
        dados_atualizados = self._converter_dados(partida, tipo_normalizado)
        return self._repositorio.salvar(dados_atualizados)

    def remover(self, id: int) -> None:
        self.buscar(id)
        self._repositorio.remover(id)

    def calcular_classificacao(self) -> list[dict[str, Any]]:
        """Calcula a tabela de classificação usando polimorfismo em Partida.calcular_pontos() (RN06)."""
        tabela: dict[int, dict[str, Any]] = {}
        for time_dados in self._repositorio_times.listar():
            tabela[time_dados["id"]] = {
                "time_id": time_dados["id"],
                "nome": time_dados["nome"],
                "pontos": 0,
                "partidas_jogadas": 0,
                "vitorias": 0,
                "empates": 0,
                "derrotas": 0,
                "saldo_placar": 0,
            }

        for dados_partida in self._repositorio.listar():
            if not dados_partida.get("finalizada"):
                continue

            partida = self._reconstruir_partida(dados_partida)
            pontos_partida = partida.calcular_pontos()

            time_a_id = partida.time_a.id
            time_b_id = partida.time_b.id

            if time_a_id in tabela:
                tabela[time_a_id]["pontos"] += pontos_partida.get(time_a_id, 0)
                tabela[time_a_id]["partidas_jogadas"] += 1
                tabela[time_a_id]["saldo_placar"] += partida.placar_a - partida.placar_b

            if time_b_id in tabela:
                tabela[time_b_id]["pontos"] += pontos_partida.get(time_b_id, 0)
                tabela[time_b_id]["partidas_jogadas"] += 1
                tabela[time_b_id]["saldo_placar"] += partida.placar_b - partida.placar_a

            if partida.placar_a > partida.placar_b:
                if time_a_id in tabela:
                    tabela[time_a_id]["vitorias"] += 1
                if time_b_id in tabela:
                    tabela[time_b_id]["derrotas"] += 1
            elif partida.placar_b > partida.placar_a:
                if time_b_id in tabela:
                    tabela[time_b_id]["vitorias"] += 1
                if time_a_id in tabela:
                    tabela[time_a_id]["derrotas"] += 1
            else:
                if time_a_id in tabela:
                    tabela[time_a_id]["empates"] += 1
                if time_b_id in tabela:
                    tabela[time_b_id]["empates"] += 1

        ordenados = sorted(
            tabela.values(),
            key=lambda item: (
                -item["pontos"],
                -item["vitorias"],
                -item["saldo_placar"],
                item["nome"].lower(),
            ),
        )

        return [
            {"posicao": indice, **item}
            for indice, item in enumerate(ordenados, start=1)
        ]
