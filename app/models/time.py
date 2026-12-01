from app.models.excecoes import ConflitoError, DadoInvalidoError, NaoEncontradoError
from app.models.jogador import Jogador


class Time:
    """Representa um time de eSports composto por até 5 jogadores titulares."""

    TOTAL_TITULARES = 5

    def __init__(self, id: int, nome: str, jogadores: list[Jogador] | None = None):
        if id <= 0:
            raise DadoInvalidoError("O ID do time deve ser um número positivo.")
        if not nome or not nome.strip():
            raise DadoInvalidoError("O nome do time não pode ser vazio.")

        self._id = id
        self._nome = nome.strip()
        self._jogadores: list[Jogador] = []

        if jogadores is not None:
            for jogador in jogadores:
                self.adicionar_jogador(jogador)

    @property
    def id(self) -> int:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def jogadores(self) -> list[Jogador]:
        return list(self._jogadores)

    def adicionar_jogador(self, jogador: Jogador) -> None:
        if len(self._jogadores) >= self.TOTAL_TITULARES:
            raise ConflitoError(
                f"O time já atingiu o limite de {self.TOTAL_TITULARES} jogadores titulares."
            )
        if any(j.id == jogador.id for j in self._jogadores):
            raise ConflitoError("Este jogador já faz parte do time.")
        self._jogadores.append(jogador)

    def remover_jogador(self, jogador: Jogador) -> None:
        for indice, existente in enumerate(self._jogadores):
            if existente.id == jogador.id:
                self._jogadores.pop(indice)
                return
        raise NaoEncontradoError("Jogador não encontrado neste time.")

    def esta_completo(self) -> bool:
        return len(self._jogadores) == self.TOTAL_TITULARES

    def __repr__(self) -> str:
        return f"Time(id={self._id}, nome='{self._nome}', jogadores={len(self._jogadores)})"
