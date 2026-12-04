from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.controllers.jogador_controller import JogadorController
from app.data.repositorio import RepositorioJson
from app.models.excecoes import (
    ConflitoError,
    DadoInvalidoError,
    NaoEncontradoError,
)


router = APIRouter(prefix="/jogadores", tags=["Jogadores"])

repositorio = RepositorioJson("app/data/jogadores.json")
repositorio_times = RepositorioJson("app/data/times.json")
controller = JogadorController(repositorio, repositorio_times)


# Schemas Pydantic

class JogadorCadastro(BaseModel):
    id: int
    nome: str
    nickname: str


class JogadorAlteracao(BaseModel):
    nome: str
    nickname: str


# Rotas

@router.get("")
def listar_jogadores():
    return controller.listar()


@router.get("/{id}")
def buscar_jogador(id: int):
    try:
        return controller.buscar(id)

    except NaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))


@router.post("", status_code=201)
def cadastrar_jogador(jogador: JogadorCadastro):
    try:
        return controller.cadastrar(
            jogador.id,
            jogador.nome,
            jogador.nickname
        )

    except ConflitoError as erro:
        raise HTTPException(status_code=409, detail=str(erro))

    except DadoInvalidoError as erro:
        raise HTTPException(status_code=422, detail=str(erro))


@router.put("/{id}")
def alterar_jogador(id: int, jogador: JogadorAlteracao):
    try:
        return controller.alterar(
            id,
            jogador.nome,
            jogador.nickname
        )

    except NaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))

    except DadoInvalidoError as erro:
        raise HTTPException(status_code=422, detail=str(erro))


@router.delete("/{id}", status_code=204)
def remover_jogador(id: int):
    try:
        controller.remover(id)

    except NaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))

    except ConflitoError as erro:
        raise HTTPException(status_code=409, detail=str(erro))
