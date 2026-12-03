from app.data.repositorio import Repositorio
from app.models.time import Time
from app.models.jogador import Jogador
from app.models.excecoes import ConflitoError, NaoEncontradoError


class TimeController:

    def __init__(
        self,
        repositorio: Repositorio,
        repositorio_jogadores: Repositorio,
        repositorio_partidas: Repositorio
    ):
        self._repositorio = repositorio
        self._repositorio_jogadores = repositorio_jogadores
        self._repositorio_partidas = repositorio_partidas

    def _carregar_jogador(self, id: int) -> Jogador:
        dados = self._repositorio_jogadores.buscar_por_id(id)

        if dados is None:
            raise NaoEncontradoError("Jogador não encontrado.")

        return Jogador(
            dados["id"],
            dados["nome"],
            dados["nickname"]
        )

    def _carregar_time(self, dados: dict) -> Time:
        jogadores = [
            self._carregar_jogador(id)
            for id in dados["jogadores"]
        ]

        return Time(
            dados["id"],
            dados["nome"],
            jogadores
        )

    def _converter_dados(self, time: Time) -> dict:
        return {
            "id": time.id,
            "nome": time.nome,
            "jogadores": [j.id for j in time.jogadores]
        }

    def listar(self) -> list:
        return self._repositorio.listar()

    def buscar(self, id: int) -> dict:
        time = self._repositorio.buscar_por_id(id)

        if time is None:
            raise NaoEncontradoError("Time não encontrado.")

        return time

    def cadastrar(self, id: int, nome: str, jogadores: list[int]) -> dict:
        if self._repositorio.buscar_por_id(id) is not None:
            raise ConflitoError("Já existe um time com esse ID.")

        time = Time(id, nome)

        times = [
            self._carregar_time(dados)
            for dados in self.listar()
        ]

        for jogador_id in jogadores:
            jogador = self._carregar_jogador(jogador_id)

            time.validar_exclusividade(jogador, times)
            time.adicionar_jogador(jogador)

        dados = self._converter_dados(time)

        return self._repositorio.salvar(dados)

    def alterar(self, id: int, nome: str, jogadores: list[int]) -> dict:
        self.buscar(id)

        time = Time(id, nome)

        times = [
            self._carregar_time(dados)
            for dados in self.listar()
        ]

        for jogador_id in jogadores:
            jogador = self._carregar_jogador(jogador_id)

            time.validar_exclusividade(jogador, times)
            time.adicionar_jogador(jogador)

        dados = self._converter_dados(time)

        return self._repositorio.salvar(dados)

    def remover(self, id: int) -> None:
        self.buscar(id)

        for partida in self._repositorio_partidas.listar():
            if id in (partida["time_a_id"], partida["time_b_id"]):
                raise ConflitoError(
                    "Não é possível excluir um time vinculado a uma partida."
                )

        self._repositorio.remover(id)