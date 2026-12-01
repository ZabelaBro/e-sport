from abc import ABC, abstractmethod
import json
from pathlib import Path
from typing import Any


class Repositorio(ABC):
    """Contrato abstrato de persistência."""

    @abstractmethod
    def listar(self) -> list[dict[str, Any]]:
        """Retorna todos os registros armazenados."""

    @abstractmethod
    def buscar_por_id(self, id: int) -> dict[str, Any] | None:
        """Busca um registro pelo seu identificador."""

    @abstractmethod
    def salvar(self, registro: dict[str, Any]) -> dict[str, Any]:
        """Insere ou atualiza um registro e retorna o item persistido."""

    @abstractmethod
    def remover(self, id: int) -> bool:
        """Remove um registro pelo ID. Retorna True se removido, False caso contrário."""


class RepositorioJson(Repositorio):
    """Implementação de persistência em arquivo JSON em app/data/*.json."""

    def __init__(self, caminho_arquivo: str | Path):
        self._caminho = Path(caminho_arquivo)
        self._caminho.parent.mkdir(parents=True, exist_ok=True)
        if not self._caminho.exists():
            self._escrever_arquivo([])

    @property
    def caminho(self) -> Path:
        return self._caminho

    def _ler_arquivo(self) -> list[dict[str, Any]]:
        if not self._caminho.exists():
            return []
        conteudo = self._caminho.read_text(encoding="utf-8").strip()
        if not conteudo:
            return []
        return json.loads(conteudo)

    def _escrever_arquivo(self, dados: list[dict[str, Any]]) -> None:
        self._caminho.write_text(
            json.dumps(dados, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def listar(self) -> list[dict[str, Any]]:
        return self._ler_arquivo()

    def buscar_por_id(self, id: int) -> dict[str, Any] | None:
        for item in self._ler_arquivo():
            if item.get("id") == id:
                return item
        return None

    def salvar(self, registro: dict[str, Any]) -> dict[str, Any]:
        dados = self._ler_arquivo()
        for indice, item in enumerate(dados):
            if item.get("id") == registro.get("id"):
                dados[indice] = registro
                self._escrever_arquivo(dados)
                return registro
        dados.append(registro)
        self._escrever_arquivo(dados)
        return registro

    def remover(self, id: int) -> bool:
        dados = self._ler_arquivo()
        novos_dados = [item for item in dados if item.get("id") != id]
        if len(novos_dados) == len(dados):
            return False
        self._escrever_arquivo(novos_dados)
        return True
