from http import HTTPStatus

import pytest

from tests.auxiliares import novo_cliente
from todo_api.config import CorsSettings

client = novo_cliente()


@pytest.mark.parametrize(
    ('origem', 'liberada'),
    [('http://localhost:5173', True), ('https://intruso.example', False)],
)
def test_so_o_frontend_pode_chamar_pelo_navegador(origem, liberada):
    response = client.options(
        '/tarefas/',
        headers={
            'Origin': origem,
            'Access-Control-Request-Method': 'PATCH',
            'Access-Control-Request-Headers': 'authorization',
        },
    )

    assert (response.status_code == HTTPStatus.OK) is liberada
    assert ('access-control-allow-origin' in response.headers) is liberada


def test_lista_de_origens_ignora_espacos_e_barra_final():
    settings = CorsSettings(CORS_ORIGINS=' https://a.app/ , https://b.app,')
    assert settings.origens == ['https://a.app', 'https://b.app']
