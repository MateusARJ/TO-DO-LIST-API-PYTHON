from http import HTTPStatus

import pytest

from tests.auxiliares import novo_cliente

client = novo_cliente()


@pytest.mark.parametrize('url', ['/healthz', '/readyz'])
def test_probes_respondem_sem_login(url):
    response = client.get(url)

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'status': 'ok'}
