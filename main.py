from fastapi import FastAPI

from app.routes.jogador_routes import router as jogador_router
from app.routes.partida_routes import (
    classificacao_router,
    router as partida_router,
)
from app.routes.time_routes import router as time_router

app = FastAPI(
    title="Campeonato de eSports",
    description="Gerenciamento de campeonato de eSports (POO).",
    version="1.0.0",
)

app.include_router(jogador_router)
app.include_router(time_router)
app.include_router(partida_router)
app.include_router(classificacao_router)


@app.get("/")
def health_check() -> dict[str, str]:
    return {"status": "ok", "mensagem": "Campeonato de eSports ativo"}
