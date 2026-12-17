from asyncio import SelectorEventLoop

from fastapi.testclient import TestClient

from app.main import app

SENHA = 'senha-segura'


def novo_cliente() -> TestClient:
    # No Windows, o psycopg assíncrono não roda no loop padrão.
    return TestClient(app, backend_options={'loop_factory': SelectorEventLoop})


def entrar(email: str) -> dict[str, str]:
    """Cadastra o usuário e devolve o cabeçalho de autorização."""
    client = novo_cliente()
    client.post(
        '/usuarios/', json={'nome': 'Teste', 'email': email, 'senha': SENHA}
    )
    token = client.post(
        '/auth/token', data={'username': email, 'password': SENHA}
    ).json()['access_token']
    return {'Authorization': f'Bearer {token}'}
