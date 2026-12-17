from http import HTTPStatus

import pytest
from fastapi.testclient import TestClient

from main import app
from tests.auxiliares import entrar

client = TestClient(app)


@pytest.fixture(autouse=True)
def usuario_logado(banco):
    client.headers.update(entrar('ana@escola.br'))
    yield
    client.headers.pop('Authorization', None)


def criar(titulo: str, descricao: str, concluida: bool = False, tags=None):
    response = client.post(
        '/tarefas/',
        json={
            'titulo': titulo,
            'descricao': descricao,
            'concluida': concluida,
            'tags': tags or [],
        },
    )
    return response


def test_criar_tarefa_preenche_campos_automaticos():
    response = client.post(
        '/tarefas/',
        json={
            'titulo': 'Estudar FastAPI',
            'descricao': 'Revisar APIs REST',
            'tags': ['python', 'fastapi'],
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data['id'] == 1
    assert data['concluida'] is False
    assert data['data_criacao']
    assert data['data_atualizacao']


def test_get_por_id_inexistente_retorna_404():
    response = client.get('/tarefas/99')
    assert response.status_code == 404


def test_filtros_e_ordenacao():
    criar('Aprender Python', 'Curso', False, ['python'])
    criar('Projeto FastAPI', 'API', False, ['python', 'fastapi'])
    criar('Projeto concluído', 'Finalizar', True, ['fastapi'])

    response = client.get(
        '/tarefas/',
        params={
            'concluida': False,
            'tag': 'python',
            'titulo': 'projeto',
            'ordenar_por': 'titulo',
            'ordem': 'asc',
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data['total'] == 1
    assert data['tarefas'][0]['titulo'] == 'Projeto FastAPI'


def test_paginacao():
    for i in range(5):
        criar(f'Tarefa {i}', 'Descrição')

    response = client.get('/tarefas/?pagina=2&limite=2')
    assert response.status_code == 200
    data = response.json()
    assert data['total'] == 5
    assert len(data['tarefas']) == 2


def test_put_atualiza_data_de_atualizacao():
    response = criar('Antigo', 'Descrição antiga')
    tarefa = response.json()

    update = client.put(
        f'/tarefas/{tarefa["id"]}',
        json={
            'titulo': 'Novo',
            'descricao': 'Descrição nova',
            'concluida': True,
            'tags': ['atualizada'],
        },
    )

    assert update.status_code == 200
    data = update.json()
    assert data['titulo'] == 'Novo'
    assert data['concluida'] is True
    assert data['data_criacao'] == tarefa['data_criacao']
    assert data['data_atualizacao'] >= tarefa['data_atualizacao']


def test_consulta_por_periodo_inclui_data_final():
    tarefa = criar('Tarefa do período', 'Descrição').json()
    dia = tarefa['data_criacao'][:10]
    response = client.get(
        '/tarefas/',
        params={'data_inicio': dia, 'data_fim': dia},
    )
    assert response.status_code == 200
    assert response.json()['total'] == 1


def test_parametros_invalidos_retorna_400():
    response = client.get('/tarefas/?ordem=qualquer')
    assert response.status_code == 400

    response = client.get('/tarefas/?ordenar_por=qualquer')
    assert response.status_code == 400


def test_delete_remove_tarefa():
    response = criar('Excluir', 'Depois apagar')
    tarefa_id = response.json()['id']

    delete = client.delete(f'/tarefas/{tarefa_id}')
    assert delete.status_code == 204

    get = client.get(f'/tarefas/{tarefa_id}')
    assert get.status_code == 404


@pytest.mark.parametrize(
    'corpo',
    [
        {'titulo': '   ', 'descricao': 'ok'},
        {'titulo': 'ok', 'descricao': 'ok', 'tags': ['  ']},
        {'titulo': 'ok', 'descricao': 'ok', 'tags': ['x' * 31]},
        {'titulo': 'ok', 'descricao': 'ok', 'tags': list('abcdefghijk')},
        {'titulo': 'ok', 'descricao': 'ok', 'id': 7},
    ],
)
def test_corpo_invalido_retorna_422(corpo):
    response = client.post('/tarefas/', json=corpo)
    assert response.status_code == HTTPStatus.UNPROCESSABLE_CONTENT


def test_texto_e_aparado_e_tags_repetidas_saem():
    data = criar('  Estudar  ', 'API', tags=['python', ' python ']).json()
    assert data['titulo'] == 'Estudar'
    assert data['tags'] == ['python']


@pytest.mark.parametrize('url', ['/tarefas/0', '/tarefas/?title=x'])
def test_id_ou_parametro_invalido_retorna_422(url):
    response = client.get(url)
    assert response.status_code == HTTPStatus.UNPROCESSABLE_CONTENT


def test_periodo_invertido_retorna_400():
    response = client.get(
        '/tarefas/?data_inicio=2026-02-01&data_fim=2026-01-01'
    )
    assert response.status_code == HTTPStatus.BAD_REQUEST


def test_id_excluido_nao_e_reutilizado():
    primeiro = criar('Primeira', 'x').json()['id']
    client.delete(f'/tarefas/{primeiro}')
    assert criar('Segunda', 'x').json()['id'] == primeiro + 1


def test_patch_altera_so_o_que_foi_enviado():
    tarefa = criar('Estudar', 'API', tags=['python']).json()

    response = client.patch(
        f'/tarefas/{tarefa["id"]}', json={'concluida': True, 'titulo': None}
    )

    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert data['concluida'] is True
    assert data['titulo'] == 'Estudar'
    assert data['tags'] == ['python']


def test_patch_de_tarefa_inexistente_retorna_404():
    response = client.patch('/tarefas/99', json={'concluida': True})
    assert response.status_code == HTTPStatus.NOT_FOUND


def test_tags_mantem_a_ordem_apos_atualizar():
    primeira = criar('A', 'x', tags=['b', 'a']).json()
    criar('B', 'x', tags=['a'])

    response = client.patch(
        f'/tarefas/{primeira["id"]}', json={'tags': ['c', 'a', 'b']}
    )

    assert response.json()['tags'] == ['c', 'a', 'b']
    assert client.get('/tarefas/?tag=A').json()['total'] == 2


def test_busca_por_titulo_ignora_caixa_e_nao_usa_curinga():
    criar('Revisar ÁLGEBRA 100%', 'x')
    criar('Outra', 'x')

    assert client.get('/tarefas/?titulo=álgebra').json()['total'] == 1
    assert client.get('/tarefas/', params={'titulo': '%'}).json()['total'] == 1


@pytest.mark.parametrize(
    'url',
    [
        '/tarefas/2147483648',
        '/tarefas/?pagina=99999999999999999999',
        '/tarefas/?titulo=%00',
        '/tarefas/?tag=%00',
    ],
)
def test_valores_que_o_banco_recusaria_retornam_422(url):
    response = client.get(url)
    assert response.status_code == HTTPStatus.UNPROCESSABLE_CONTENT
