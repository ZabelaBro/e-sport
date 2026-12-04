from app.data.repositorio import Repositorio
from app.models.jogador import Jogador
from app.models.excecoes import ConflitoError, NaoEncontradoError


class JogadorController:

    def __init__(
        self,
        repositorio: Repositorio,
        repositorio_times: Repositorio
    ):
        self._repositorio = repositorio
        self._repositorio_times = repositorio_times

    def listar(self) -> list:
        return self._repositorio.listar()

    def buscar(self, id: int) -> dict:
        jogador = self._repositorio.buscar_por_id(id)

        if jogador is None:
            raise NaoEncontradoError("Jogador não encontrado.")

        return jogador

    def cadastrar(self, id: int, nome: str, nickname: str) -> dict:
        if self._repositorio.buscar_por_id(id) is not None:
            raise ConflitoError("Já existe um jogador com esse ID.")

        jogador = Jogador(id, nome, nickname)

        dados = {
            "id": jogador.id,
            "nome": jogador.nome,
            "nickname": jogador.nickname
        }

        return self._repositorio.salvar(dados)

    def alterar(self, id: int, nome: str, nickname: str) -> dict:
        dados = self.buscar(id)

        jogador = Jogador(
            dados["id"],
            dados["nome"],
            dados["nickname"]
        )

        jogador.nome = nome
        jogador.nickname = nickname

        dados = {
            "id": jogador.id,
            "nome": jogador.nome,
            "nickname": jogador.nickname
        }

        return self._repositorio.salvar(dados)

    def remover(self, id: int) -> None:
        self.buscar(id)

        for time in self._repositorio_times.listar():
            if id in time["jogadores"]:
                raise ConflitoError(
                    "Não é possível excluir um jogador vinculado a um time."
                )

        self._repositorio.remover(id)
