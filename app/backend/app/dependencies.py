"""Composição: sessão → repository → service."""

from collections.abc import AsyncIterator
from http import HTTPStatus
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.security import ler_token
from app.models import Usuario
from app.repositories.task import TaskRepository
from app.repositories.user import UserRepository
from app.services.tasks import TaskService
from app.services.users import UserService


def get_session_factory(
    request: Request,
) -> async_sessionmaker[AsyncSession]:
    return request.app.state.session_factory


SessionFactoryDep = Annotated[
    async_sessionmaker[AsyncSession], Depends(get_session_factory)
]


async def get_session(
    factory: SessionFactoryDep,
) -> AsyncIterator[AsyncSession]:
    async with factory() as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_user_service(session: SessionDep) -> UserService:
    return UserService(session, UserRepository(session))


UserServiceDep = Annotated[UserService, Depends(get_user_service)]

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='auth/token')


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], service: UserServiceDep
) -> Usuario:
    usuario_id = ler_token(token)
    usuario = None if usuario_id is None else await service.buscar(usuario_id)
    if usuario is None:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Não foi possível validar as credenciais',
            headers={'WWW-Authenticate': 'Bearer'},
        )
    return usuario


CurrentUser = Annotated[Usuario, Depends(get_current_user)]


def get_task_service(session: SessionDep, usuario: CurrentUser) -> TaskService:
    return TaskService(session, TaskRepository(session), usuario.id)


TaskServiceDep = Annotated[TaskService, Depends(get_task_service)]
