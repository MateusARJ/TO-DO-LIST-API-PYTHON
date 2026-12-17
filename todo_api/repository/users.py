"""Acesso aos usuários no banco."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from todo_api.database import get_session
from todo_api.exceptions import EmailJaCadastradoError
from todo_api.models import Usuario


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def buscar(self, id: int) -> Usuario | None:
        return await self.session.get(Usuario, id)

    async def buscar_por_email(self, email: str) -> Usuario | None:
        return await self.session.scalar(
            select(Usuario).where(Usuario.email == email)
        )

    async def salvar(self, usuario: Usuario) -> Usuario:
        self.session.add(usuario)
        try:
            await self.session.commit()
        except IntegrityError as erro:
            await self.session.rollback()
            raise EmailJaCadastradoError('E-mail já cadastrado') from erro
        return usuario

    async def remover(self, usuario: Usuario) -> None:
        await self.session.delete(usuario)
        await self.session.commit()


def get_user_repository(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserRepository:
    return UserRepository(session)
