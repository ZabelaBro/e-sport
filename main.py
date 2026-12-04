from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.models.excecoes import (
    ConflitoError,
    DadoInvalidoError,
    ErroNegocio,
    NaoEncontradoError,
)
from app.routes.jogador_routes import router as jogador_router
from app.routes.time_routes import router as time_router

app = FastAPI(
    title="Campeonato de eSports",
    description="Gerenciamento de campeonato de eSports (POO).",
    version="1.0.0",
)

CODIGOS_HTTP = {
    NaoEncontradoError: 404,
    ConflitoError: 409,
    DadoInvalidoError: 422,
}


@app.exception_handler(ErroNegocio)
def tratar_erro_negocio(request: Request, erro: ErroNegocio) -> JSONResponse:
    codigo = CODIGOS_HTTP.get(type(erro), 400)
    return JSONResponse(status_code=codigo, content={"detail": str(erro)})


app.include_router(jogador_router)
app.include_router(time_router)


@app.get("/")
def health_check() -> dict[str, str]:
    return {"status": "ok", "mensagem": "Campeonato de eSports ativo"}
