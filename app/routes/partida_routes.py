from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import BaseModel

from ..controllers.partida_controller import PartidaController
from ..data.repositorio import RepositorioJson
from ..models.excecoes import (
    ConflitoError,
    DadoInvalidoError,
    NaoEncontradoError,
)


router = APIRouter(prefix="/partidas", tags=["Partidas"])
classificacao_router = APIRouter(tags=["Classificação"])

repositorio = RepositorioJson("app/data/partidas.json")
repositorio_times = RepositorioJson("app/data/times.json")
repositorio_jogadores = RepositorioJson("app/data/jogadores.json")

controller = PartidaController(
    repositorio,
    repositorio_times,
    repositorio_jogadores,
)


# Schemas Pydantic

class PartidaCadastro(BaseModel):
    id: int
    tipo: str
    time_a_id: int
    time_b_id: int


class PartidaResultado(BaseModel):
    placar_a: int
    placar_b: int
    is_admin: bool = False


# Rotas CRUD de /partidas

@router.get("")
def listar_partidas(
    tipo: str | None = Query(
        default=None,
        description="Filtra partidas por tipo: amistosa, classificatoria ou final.",
    ),
):
    try:
        return controller.listar(tipo=tipo)
    except DadoInvalidoError as erro:
        raise HTTPException(status_code=422, detail=str(erro))


@router.get("/{id}")
def buscar_partida(id: int):
    try:
        return controller.buscar(id)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))


@router.post("", status_code=201)
def cadastrar_partida(partida: PartidaCadastro):
    try:
        return controller.cadastrar(
            partida.id,
            partida.tipo,
            partida.time_a_id,
            partida.time_b_id,
        )
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))
    except ConflitoError as erro:
        raise HTTPException(status_code=409, detail=str(erro))
    except DadoInvalidoError as erro:
        raise HTTPException(status_code=422, detail=str(erro))


@router.put("/{id}")
def registrar_resultado_partida(id: int, resultado: PartidaResultado):
    try:
        return controller.registrar_resultado(
            id,
            resultado.placar_a,
            resultado.placar_b,
            is_admin=resultado.is_admin,
        )
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))
    except ConflitoError as erro:
        raise HTTPException(status_code=409, detail=str(erro))
    except DadoInvalidoError as erro:
        raise HTTPException(status_code=422, detail=str(erro))


@router.delete("/{id}", status_code=204)
def remover_partida(id: int):
    try:
        controller.remover(id)
        return Response(status_code=204)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))
    except ConflitoError as erro:
        raise HTTPException(status_code=409, detail=str(erro))


# Rota de Cálculo (RN06)

@classificacao_router.get("/classificacao")
def obter_classificacao():
    try:
        return controller.calcular_classificacao()
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))
    except ConflitoError as erro:
        raise HTTPException(status_code=409, detail=str(erro))
    except DadoInvalidoError as erro:
        raise HTTPException(status_code=422, detail=str(erro))
