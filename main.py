from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from todo_api.exceptions import (
    FiltroInvalidoError,
    TarefaNaoEncontradaError,
)
from todo_api.routers.root import router as root_router
from todo_api.routers.tasks import router as tasks_router

app = FastAPI(
    title='API de Lista de Tarefas',
    description=(
        'API REST desenvolvida para a atividade prática de '
        'Programação para Internet II.'
    ),
    version='1.1.0',
)

app.include_router(root_router)
app.include_router(tasks_router)


@app.exception_handler(TarefaNaoEncontradaError)
def tratar_nao_encontrada(request: Request, erro: Exception):
    return JSONResponse(
        {'detail': str(erro)}, status_code=HTTPStatus.NOT_FOUND
    )


@app.exception_handler(FiltroInvalidoError)
def tratar_filtro_invalido(request: Request, erro: Exception):
    return JSONResponse(
        {'detail': str(erro)}, status_code=HTTPStatus.BAD_REQUEST
    )
