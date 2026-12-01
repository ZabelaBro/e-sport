from app.models.excecoes import DadoInvalidoError


class Jogador:
    """Representa um jogador participante de um time de eSports."""

    def __init__(self, id: int, nome: str, nickname: str):
        if id <= 0:
            raise DadoInvalidoError("O ID do jogador deve ser um número positivo.")
        if not nome or not nome.strip():
            raise DadoInvalidoError("O nome do jogador não pode ser vazio.")
        if not nickname or not nickname.strip():
            raise DadoInvalidoError("O nickname do jogador não pode ser vazio.")

        self._id = id
        self._nome = nome.strip()
        self._nickname = nickname.strip()

    @property
    def id(self) -> int:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def nickname(self) -> str:
        return self._nickname

    def __repr__(self) -> str:
        return f"Jogador(id={self._id}, nickname='{self._nickname}')"
