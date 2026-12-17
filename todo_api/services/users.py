"""Regras de negócio dos usuários."""

from todo_api.exceptions import CredenciaisInvalidasError
from todo_api.models import Usuario
from todo_api.repository.users import UserRepository
from todo_api.schemas.user import UserSchema
from todo_api.security import conferir_senha, criar_token, gerar_hash


def criar(repo: UserRepository, dados: UserSchema) -> Usuario:
    return repo.salvar(
        Usuario(
            nome=dados.nome,
            email=dados.email,
            senha_hash=gerar_hash(dados.senha),
        )
    )


def atualizar(
    repo: UserRepository, usuario: Usuario, dados: UserSchema
) -> Usuario:
    usuario.nome = dados.nome
    usuario.email = dados.email
    usuario.senha_hash = gerar_hash(dados.senha)
    return repo.salvar(usuario)


def autenticar(repo: UserRepository, email: str, senha: str) -> str:
    usuario = repo.buscar_por_email(email.lower())
    if not conferir_senha(senha, usuario and usuario.senha_hash):
        raise CredenciaisInvalidasError('E-mail ou senha incorretos')
    return criar_token(usuario.id)
