"""Acesso aos usuários. Importa apenas os models."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Usuario


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def buscar(self, id: int) -> Usuario | None:
        return await self.session.get(Usuario, id)

    async def buscar_por_email(self, email: str) -> Usuario | None:
        return await self.session.scalar(
            select(Usuario).where(Usuario.email == email)
        )

    async def salvar(self, usuario: Usuario) -> None:
        self.session.add(usuario)
        await self.session.flush()

    async def remover(self, usuario: Usuario) -> None:
        await self.session.delete(usuario)
