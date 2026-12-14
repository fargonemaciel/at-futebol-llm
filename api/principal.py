from fastapi import FastAPI

from api.rotas import roteador


app = FastAPI(
    title="Análise de partidas de futebol",
    description="Consulta de perfis e geração de textos sobre partidas.",
    version="0.1.0",
)

app.include_router(roteador)
