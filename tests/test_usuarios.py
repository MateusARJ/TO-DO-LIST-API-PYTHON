from datetime import UTC, datetime, timedelta
from http import HTTPStatus

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from main import app
from tests.auxiliares import SENHA, entrar
from todo_api.config import Settings
from todo_api.models import Tarefa, Usuario

client = TestClient(app)
ANA = {'nome': 'Ana', 'email': 'ana@escola.br', 'senha': SENHA}
TAREFA = {'titulo': 'Só minha', 'descricao': 'x'}


def test_cadastro_grava_hash_e_nao_devolve_senha(engine):
    response = client.post('/usuarios/', json=ANA)

    assert response.status_code == HTTPStatus.CREATED
    assert response.json() == {
        'id': 1,
        'nome': 'Ana',
        'email': 'ana@escola.br',
    }
    with Session(engine) as session:
        usuario = session.scalar(select(Usuario))
        assert usuario.senha_hash.startswith('$argon2')


def test_email_repetido_retorna_409_mesmo_com_outra_caixa():
    client.post('/usuarios/', json=ANA)
    response = client.post('/usuarios/', json=ANA | {'email': 'ANA@escola.br'})
    assert response.status_code == HTTPStatus.CONFLICT


@pytest.mark.parametrize(
    ('email', 'senha'),
    [('ana@escola.br', 'errada-errada'), ('ninguem@escola.br', SENHA)],
)
def test_login_invalido_retorna_401(email, senha):
    client.post('/usuarios/', json=ANA)
    response = client.post(
        '/auth/token', data={'username': email, 'password': senha}
    )
    assert response.status_code == HTTPStatus.UNAUTHORIZED


@pytest.mark.parametrize('url', ['/tarefas/', '/usuarios/me'])
def test_sem_token_retorna_401(url):
    assert client.get(url).status_code == HTTPStatus.UNAUTHORIZED


@pytest.mark.parametrize(
    'claims',
    [
        {'sub': '1', 'exp': datetime.now(UTC) - timedelta(minutes=1)},
        {'sub': '1'},
        {'sub': 'abc', 'exp': datetime.now(UTC) + timedelta(minutes=5)},
        {'sub': '999', 'exp': datetime.now(UTC) + timedelta(minutes=5)},
    ],
)
def test_token_vencido_ou_incompleto_retorna_401(claims):
    client.post('/usuarios/', json=ANA)
    token = jwt.encode(claims, Settings().SECRET_KEY, algorithm='HS256')

    response = client.get(
        '/usuarios/me', headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


@pytest.mark.parametrize(
    ('metodo', 'corpo'),
    [
        ('GET', None),
        ('PUT', TAREFA),
        ('PATCH', {'concluida': True}),
        ('DELETE', None),
    ],
)
def test_tarefa_de_outro_usuario_retorna_404(metodo, corpo):
    ana, bia = entrar('ana@escola.br'), entrar('bia@escola.br')
    id = client.post('/tarefas/', json=TAREFA, headers=ana).json()['id']

    response = client.request(
        metodo, f'/tarefas/{id}', json=corpo, headers=bia
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert client.get('/tarefas/', headers=bia).json()['total'] == 0
    assert client.get(f'/tarefas/{id}', headers=ana).status_code == (
        HTTPStatus.OK
    )


def test_excluir_conta_remove_as_tarefas_e_invalida_o_token(engine):
    ana = entrar('ana@escola.br')
    client.post('/tarefas/', json=TAREFA | {'tags': ['a']}, headers=ana)

    response = client.delete('/usuarios/me', headers=ana)

    assert response.status_code == HTTPStatus.NO_CONTENT
    assert client.get('/usuarios/me', headers=ana).status_code == (
        HTTPStatus.UNAUTHORIZED
    )
    with Session(engine) as session:
        assert session.scalar(select(Tarefa)) is None


def test_atualizar_conta_troca_a_senha():
    ana = entrar('ana@escola.br')
    client.put(
        '/usuarios/me',
        json=ANA | {'senha': 'outra-senha-boa'},
        headers=ana,
    )

    response = client.post(
        '/auth/token',
        data={'username': ANA['email'], 'password': 'outra-senha-boa'},
    )

    assert response.status_code == HTTPStatus.OK
