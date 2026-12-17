from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from todo_api.config import CorsSettings
from todo_api.exceptions import (
    CredenciaisInvalidasError,
    EmailJaCadastradoError,
    FiltroInvalidoError,
    MuitasTentativasError,
    TarefaNaoEncontradaError,
)
from todo_api.routers.root import router as root_router
from todo_api.routers.tasks import router as tasks_router
from todo_api.routers.users import router as users_router

app = FastAPI(
    title='API de Lista de Tarefas',
    description=(
        'API REST desenvolvida para a atividade prática de '
        'Programação para Internet II.'
    ),
    version='2.3.0',
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CorsSettings().origens,
    allow_methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE'],
    allow_headers=['Authorization', 'Content-Type'],
)

app.include_router(root_router)
app.include_router(tasks_router)
app.include_router(users_router)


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


@app.exception_handler(EmailJaCadastradoError)
def tratar_email_repetido(request: Request, erro: Exception):
    return JSONResponse({'detail': str(erro)}, status_code=HTTPStatus.CONFLICT)


@app.exception_handler(CredenciaisInvalidasError)
def tratar_credenciais(request: Request, erro: Exception):
    return JSONResponse(
        {'detail': str(erro)},
        status_code=HTTPStatus.UNAUTHORIZED,
        headers={'WWW-Authenticate': 'Bearer'},
    )


@app.exception_handler(MuitasTentativasError)
def tratar_tentativas(request: Request, erro: MuitasTentativasError):
    return JSONResponse(
        {'detail': str(erro)},
        status_code=HTTPStatus.TOO_MANY_REQUESTS,
        headers={'Retry-After': str(erro.espera)},
    )
