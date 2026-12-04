from app.models.excecoes import DadoInvalidoError

class Jogador:

    def __init__(self, id: int, nome: str, nickname: str):
        if id <= 0:
            raise DadoInvalidoError("O ID do jogador deve ser um número positivo.")

        self._id = id
        self.nome = nome
        self.nickname = nickname

    @property
    def id(self) -> int:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, nome: str):
        if not nome or not nome.strip():
            raise DadoInvalidoError("O nome do jogador não pode ser vazio.")
        self._nome = nome.strip()

    @property
    def nickname(self) -> str:
        return self._nickname

    @nickname.setter
    def nickname(self, nickname: str):
        if not nickname or not nickname.strip():
            raise DadoInvalidoError("O nickname do jogador não pode ser vazio.")
        self._nickname = nickname.strip()

    def __repr__(self) -> str:
        return f"Jogador(id={self._id}, nickname='{self._nickname}')"
