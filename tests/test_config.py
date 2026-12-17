import pytest

from todo_api.config import Settings


@pytest.mark.parametrize(
    'url',
    ['postgres://u:p@h/db', 'postgresql://u:p@h/db'],
)
def test_url_sem_driver_passa_a_usar_psycopg(url):
    assert Settings(DATABASE_URL=url).DATABASE_URL == (
        'postgresql+psycopg://u:p@h/db'
    )
