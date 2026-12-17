"""Hash de senhas e tokens JWT."""

from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.core.config import Settings

ALGORITMO = 'HS256'
_hasher = PasswordHash.recommended()
# Comparado quando o e-mail não existe, para o tempo de resposta não revelar.
_HASH_FALSO = _hasher.hash('senha-inexistente')


def gerar_hash(senha: str) -> str:
    return _hasher.hash(senha)


def conferir_senha(senha: str, senha_hash: str | None) -> bool:
    confere = _hasher.verify(senha, senha_hash or _HASH_FALSO)
    return confere and senha_hash is not None


def criar_token(usuario_id: int) -> str:
    settings = Settings()
    expira = datetime.now(UTC) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    return jwt.encode(
        {'sub': str(usuario_id), 'exp': expira},
        settings.SECRET_KEY,
        algorithm=ALGORITMO,
    )


def ler_token(token: str) -> int | None:
    """Devolve o id do usuário, ou None se o token não vale."""
    try:
        dados = jwt.decode(
            token,
            Settings().SECRET_KEY,
            algorithms=[ALGORITMO],
            options={'require': ['sub', 'exp']},
        )
        return int(dados['sub'])
    except jwt.InvalidTokenError, ValueError:
        return None
