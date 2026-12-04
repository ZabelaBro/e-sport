from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field

from app.controllers.time_controller import TimeController
from app.data.repositorio import RepositorioJson
from app.models.excecoes import (
    ConflitoError,
    DadoInvalidoError,
    NaoEncontradoError,
)


router = APIRouter(prefix="/times", tags=["Times"])

repositorio = RepositorioJson("app/data/times.json")
repositorio_jogadores = RepositorioJson("app/data/jogadores.json")

repositorio_partidas = RepositorioJson("app/data/partidas.json")
controller = TimeController(repositorio, repositorio_jogadores, repositorio_partidas)


# Schemas Pydantic

class TimeCadastro(BaseModel):
    id: int
    nome: str
    jogadores: list[int] = Field(default_factory=list)


class TimeAlteracao(BaseModel):
    nome: str
    jogadores: list[int]


# Rotas

@router.get("")
def listar_times():
    return controller.listar()


@router.get("/{id}")
def buscar_time(id: int):
    try:
        return controller.buscar(id)

    except NaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))


@router.post("", status_code=201)
def cadastrar_time(time: TimeCadastro):
    try:
        return controller.cadastrar(
            time.id,
            time.nome,
            time.jogadores
        )

    except NaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))

    except ConflitoError as erro:
        raise HTTPException(status_code=409, detail=str(erro))

    except DadoInvalidoError as erro:
        raise HTTPException(status_code=422, detail=str(erro))


@router.put("/{id}")
def alterar_time(id: int, time: TimeAlteracao):
    try:
        return controller.alterar(
            id,
            time.nome,
            time.jogadores
        )

    except NaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))

    except ConflitoError as erro:
        raise HTTPException(status_code=409, detail=str(erro))

    except DadoInvalidoError as erro:
        raise HTTPException(status_code=422, detail=str(erro))


@router.delete("/{id}", status_code=204)
def remover_time(id: int):
    try:
        controller.remover(id)
        return Response(status_code=204)

    except NaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))

    except ConflitoError as erro:
        raise HTTPException(status_code=409, detail=str(erro))
