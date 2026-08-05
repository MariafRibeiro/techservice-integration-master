from fastapi import FastAPI

from app.api.clientes import router as clientes_router
from app.database import testar_conexao

app = FastAPI(
    title="TechService Integration API",
    description="API da UC00614 — Integração de Sistemas de Informação",
    version="1.2.0",
)

app.include_router(clientes_router)


@app.get("/", tags=["Sistema"], summary="Início")
def inicio() -> dict[str, str]:
    return {
        "sistema": "TechService Integration",
        "versao": "1.3.0",
        "mensagem": "API em funcionamento",
    }


@app.get("/api/status", tags=["Sistema"], summary="Consultar status")
def status() -> dict[str, str]:
    base_dados = "conectada" if testar_conexao() else "indisponível"

    return {
        "api": "online",
        "base_dados": base_dados,
        "ambiente": "Maria Ribeiro",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8001, reload=True)