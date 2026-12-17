"""Regras de negócio dos usuários."""

from asyncio import to_thread

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import rate_limit
from app.core.exceptions import (
    CredenciaisInvalidasError,
    EmailJaCadastradoError,
)
from app.core.security import conferir_senha, criar_token, gerar_hash
from app.models import Usuario
from app.repositories.user import UserRepository
from app.schemas.users import UserSchema


class UserService:
    def __init__(
        self, session: AsyncSession, usuarios: UserRepository
    ) -> None:
        self.session = session
        self.usuarios = usuarios

    async def criar(self, dados: UserSchema) -> Usuario:
        # Argon2 é lento de propósito: fora do loop de eventos.
        senha_hash = await to_thread(gerar_hash, dados.senha)
        return await self._gravar(
            Usuario(nome=dados.nome, email=dados.email, senha_hash=senha_hash)
        )

    async def atualizar(self, usuario: Usuario, dados: UserSchema) -> Usuario:
        usuario.senha_hash = await to_thread(gerar_hash, dados.senha)
        usuario.nome = dados.nome
        usuario.email = dados.email
        return await self._gravar(usuario)

    async def autenticar(self, email: str, senha: str) -> str:
        email = email.lower()
        rate_limit.login.registrar(email)
        usuario = await self.usuarios.buscar_por_email(email)
        senha_hash = None if usuario is None else usuario.senha_hash
        confere = await to_thread(conferir_senha, senha, senha_hash)
        if usuario is None or not confere:
            raise CredenciaisInvalidasError('E-mail ou senha incorretos')
        rate_limit.login.limpar(email)
        return criar_token(usuario.id)

    async def buscar(self, id: int) -> Usuario | None:
        return await self.usuarios.buscar(id)

    async def remover(self, usuario: Usuario) -> None:
        await self.usuarios.remover(usuario)
        await self.session.commit()

    async def _gravar(self, usuario: Usuario) -> Usuario:
        try:
            await self.usuarios.salvar(usuario)
            await self.session.commit()
        except IntegrityError as erro:
            await self.session.rollback()
            raise EmailJaCadastradoError('E-mail já cadastrado') from erro
        return usuario
