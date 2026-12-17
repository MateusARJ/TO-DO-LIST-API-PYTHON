from http import HTTPStatus

from tests.auxiliares import SENHA, entrar, novo_cliente
from todo_api import rate_limit

client = novo_cliente()


def tentar(email: str, senha: str):
    return client.post(
        '/auth/token', data={'username': email, 'password': senha}
    )


def test_bloqueia_depois_de_cinco_senhas_erradas():
    entrar('ana@escola.br')
    for _ in range(rate_limit.MAXIMO):
        assert tentar('ana@escola.br', 'errada').status_code == (
            HTTPStatus.UNAUTHORIZED
        )

    response = tentar('ANA@escola.br', SENHA)

    assert response.status_code == HTTPStatus.TOO_MANY_REQUESTS
    assert 0 < int(response.headers['Retry-After']) <= rate_limit.JANELA + 1


def test_login_certo_zera_a_contagem():
    entrar('ana@escola.br')
    for _ in range(rate_limit.MAXIMO - 1):
        tentar('ana@escola.br', 'errada')
    assert tentar('ana@escola.br', SENHA).status_code == HTTPStatus.OK

    assert tentar('ana@escola.br', 'errada').status_code == (
        HTTPStatus.UNAUTHORIZED
    )


def test_libera_quando_a_janela_passa(monkeypatch):
    agora = [1000.0]
    monkeypatch.setattr(rate_limit, 'monotonic', lambda: agora[0])
    for _ in range(rate_limit.MAXIMO):
        tentar('ninguem@escola.br', 'errada')

    agora[0] += rate_limit.JANELA

    assert tentar('ninguem@escola.br', 'errada').status_code == (
        HTTPStatus.UNAUTHORIZED
    )
