from fastapi import FastAPI

app = FastAPI(
    title="Campeonato de eSports",
    description="Gerenciamento de campeonato de eSports (POO).",
    version="1.0.0",
)


@app.get("/")
def health_check() -> dict[str, str]:
    return {"status": "ok", "mensagem": "Campeonato de eSports ativo"}
