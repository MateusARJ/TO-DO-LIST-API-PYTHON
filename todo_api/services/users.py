"""Regras de negócio dos usuários."""

from asyncio import to_thread

from todo_api import rate_limit
from todo_api.exceptions import CredenciaisInvalidasError
from todo_api.models import Usuario
from todo_api.repository.users import UserRepository
from todo_api.schemas.user import UserSchema
from todo_api.security import conferir_senha, criar_token, gerar_hash


async def criar(repo: UserRepository, dados: UserSchema) -> Usuario:
    # Argon2 é lento de propósito: fora do loop de eventos.
    senha_hash = await to_thread(gerar_hash, dados.senha)
    return await repo.salvar(
        Usuario(
            nome=dados.nome,
            email=dados.email,
            senha_hash=senha_hash,
        )
    )


async def atualizar(
    repo: UserRepository, usuario: Usuario, dados: UserSchema
) -> Usuario:
    usuario.nome = dados.nome
    usuario.email = dados.email
    usuario.senha_hash = await to_thread(gerar_hash, dados.senha)
    return await repo.salvar(usuario)


async def autenticar(repo: UserRepository, email: str, senha: str) -> str:
    email = email.lower()
    rate_limit.login.registrar(email)
    usuario = await repo.buscar_por_email(email)
    senha_hash = usuario and usuario.senha_hash
    if not await to_thread(conferir_senha, senha, senha_hash):
        raise CredenciaisInvalidasError('E-mail ou senha incorretos')
    rate_limit.login.limpar(email)
    return criar_token(usuario.id)
