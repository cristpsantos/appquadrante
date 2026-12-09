
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import (
    pessoas,
    vinculos_conjugais,
    encontros,
    equipes,
    equipes_encontros,
    inscricoes,
    alocacoes_equipes,
    coordenacoes_equipes
)

app = FastAPI(
    title="API QUADRANTE",
    root_path="/api"
)

# Permite a comunicação com o frontend React
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pessoas.router)
app.include_router(vinculos_conjugais.router)
app.include_router(encontros.router)
app.include_router(equipes.router)
app.include_router(equipes_encontros.router)
app.include_router(inscricoes.router)
app.include_router(alocacoes_equipes.router)
app.include_router(coordenacoes_equipes.router)


@app.get("/")
def inicio():
    return {"mensagem": "API QUADRANTE funcionando!"}

