"""Dependências compartilhadas pelas rotas."""

from http import HTTPStatus
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from todo_api.database import get_session
from todo_api.models import Usuario
from todo_api.repository.tasks import TaskRepository
from todo_api.repository.users import UserRepository, get_user_repository
from todo_api.security import ler_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='auth/token')

Users = Annotated[UserRepository, Depends(get_user_repository)]


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], repo: Users
) -> Usuario:
    usuario_id = ler_token(token)
    usuario = None if usuario_id is None else await repo.buscar(usuario_id)
    if usuario is None:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Não foi possível validar as credenciais',
            headers={'WWW-Authenticate': 'Bearer'},
        )
    return usuario


CurrentUser = Annotated[Usuario, Depends(get_current_user)]


async def get_repository(
    usuario: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TaskRepository:
    return TaskRepository(session, usuario.id)
