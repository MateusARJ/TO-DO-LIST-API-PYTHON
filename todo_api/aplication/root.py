# pyrefly: ignore [missing-import]
from fastapi import APIRouter

router = APIRouter()


@router.get("/", summary="Rota inicial")
def raiz():
    return {
        "mensagem": "API de Lista de Tarefas funcionando!",
        "docs": "/docs",
    }
