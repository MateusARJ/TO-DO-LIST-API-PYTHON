from contextlib import asynccontextmanager
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import CorsSettings, Settings
from app.core.database import create_engine, create_session_factory
from app.core.exceptions import (
    CredenciaisInvalidasError,
    EmailJaCadastradoError,
    FiltroInvalidoError,
    MuitasTentativasError,
    TarefaNaoEncontradaError,
)
from app.routers import probes
from app.routers.root import router as root_router
from app.routers.tasks import router as tasks_router
from app.routers.users import router as users_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Criar a engine não abre conexão; ela é encerrada no desligamento.
    engine = create_engine(Settings().DATABASE_URL)
    app.state.session_factory = create_session_factory(engine)
    yield
    await engine.dispose()


app = FastAPI(
    lifespan=lifespan,
    title='API de Lista de Tarefas',
    description=(
        'API REST desenvolvida para a atividade prática de '
        'Programação para Internet II.'
    ),
    version='2.4.0',
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CorsSettings().origens,
    allow_methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE'],
    allow_headers=['Authorization', 'Content-Type'],
)

app.include_router(root_router)
app.include_router(probes.router)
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
