from abc import ABC, abstractmethod

from app.models.excecoes import ConflitoError, DadoInvalidoError
from app.models.time import Time


class Partida(ABC):
    """Classe base abstrata para partidas de eSports (RN01, RN03, RN04, RN05)."""

    def __init__(self, id: int, time_a: Time, time_b: Time):
        if id <= 0:
            raise DadoInvalidoError("O ID da partida deve ser um número positivo.")
        if time_a.id == time_b.id:
            raise DadoInvalidoError("Um time não pode enfrentar a si mesmo.")
        if (
            len(time_a.jogadores) != Time.TOTAL_TITULARES
            or len(time_b.jogadores) != Time.TOTAL_TITULARES
        ):
            raise DadoInvalidoError(
                f"Apenas times completos ({Time.TOTAL_TITULARES} jogadores) podem jogar."
            )

        self._id = id
        self._time_a = time_a
        self._time_b = time_b
        self._placar_a = 0
        self._placar_b = 0
        self._finalizada = False

    @property
    def id(self) -> int:
        return self._id

    @property
    def time_a(self) -> Time:
        return self._time_a

    @property
    def time_b(self) -> Time:
        return self._time_b

    @property
    def placar_a(self) -> int:
        return self._placar_a

    @property
    def placar_b(self) -> int:
        return self._placar_b

    @property
    def placar(self) -> tuple[int, int]:
        return (self._placar_a, self._placar_b)

    @property
    def finalizada(self) -> bool:
        return self._finalizada

    def _validar_placar(self, placar_a: int, placar_b: int) -> None:
        if placar_a < 0 or placar_b < 0:
            raise DadoInvalidoError("O placar não pode conter valores negativos.")
        if placar_a == placar_b:
            raise DadoInvalidoError("Não é permitido empate em partidas competitivas.")

    def registrar_resultado(
        self, placar_a: int, placar_b: int, is_admin: bool = False
    ) -> None:
        if not is_admin:
            raise DadoInvalidoError(
                "Apenas o administrador pode registrar o resultado e distribuir pontos."
            )
        if self._finalizada:
            raise ConflitoError(
                "Esta partida já foi finalizada e o placar não pode ser alterado."
            )
        self._validar_placar(placar_a, placar_b)
        self._placar_a = placar_a
        self._placar_b = placar_b
        self._finalizada = True

    def _obter_vencedor_e_perdedor(self) -> tuple[Time, Time]:
        if not self._finalizada:
            raise ConflitoError(
                "A partida ainda não foi finalizada para calcular a pontuação."
            )
        if self._placar_a > self._placar_b:
            return (self._time_a, self._time_b)
        return (self._time_b, self._time_a)

    @abstractmethod
    def calcular_pontos(self) -> dict[int, int]:
        """Retorna um dicionário {time_id: pontos_ganhos} conforme o tipo da partida."""

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(id={self._id}, "
            f"{self._time_a.nome} {self._placar_a} x {self._placar_b} {self._time_b.nome})"
        )


class Amistosa(Partida):
    """Partida amistosa: permite empate; vitória vale 1 ponto, derrota/empate valem 0."""

    PONTOS_VITORIA = 1
    PONTOS_EMPATE = 0
    PONTOS_DERROTA = 0

    def __init__(self, id: int, time_a: Time, time_b: Time):
        super().__init__(id, time_a, time_b)

    def _validar_placar(self, placar_a: int, placar_b: int) -> None:
        if placar_a < 0 or placar_b < 0:
            raise DadoInvalidoError("O placar não pode conter valores negativos.")

    def calcular_pontos(self) -> dict[int, int]:
        if not self._finalizada:
            raise ConflitoError(
                "A partida ainda não foi finalizada para calcular a pontuação."
            )
        if self._placar_a == self._placar_b:
            return {
                self._time_a.id: self.PONTOS_EMPATE,
                self._time_b.id: self.PONTOS_EMPATE,
            }
        vencedor, perdedor = self._obter_vencedor_e_perdedor()
        return {
            vencedor.id: self.PONTOS_VITORIA,
            perdedor.id: self.PONTOS_DERROTA,
        }


class Classificatoria(Partida):
    """Partida classificatória: não permite empate; vitória vale 3 pontos, derrota vale 0."""

    PONTOS_VITORIA = 3
    PONTOS_DERROTA = 0

    def __init__(self, id: int, time_a: Time, time_b: Time):
        super().__init__(id, time_a, time_b)

    def calcular_pontos(self) -> dict[int, int]:
        vencedor, perdedor = self._obter_vencedor_e_perdedor()
        return {
            vencedor.id: self.PONTOS_VITORIA,
            perdedor.id: self.PONTOS_DERROTA,
        }


class Final(Partida):
    """Partida final: não permite empate; vitória vale 5 pontos, derrota vale 1."""

    PONTOS_VITORIA = 5
    PONTOS_DERROTA = 1

    def __init__(self, id: int, time_a: Time, time_b: Time):
        super().__init__(id, time_a, time_b)

    def calcular_pontos(self) -> dict[int, int]:
        vencedor, perdedor = self._obter_vencedor_e_perdedor()
        return {
            vencedor.id: self.PONTOS_VITORIA,
            perdedor.id: self.PONTOS_DERROTA,
        }
