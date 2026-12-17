import os

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool
from testcontainers.community.postgres import PostgresContainer

from app.core import rate_limit
from app.core.database import create_session_factory
from app.dependencies import get_session_factory
from app.main import app
from app.models import Base

# Valores só de teste; as variáveis de ambiente valem mais que o .env.
os.environ['SECRET_KEY'] = 'chave-exclusiva-dos-testes-com-32-caracteres'
os.environ.setdefault('DATABASE_URL', 'postgresql+psycopg://nao:usado@x/y')


@pytest.fixture(scope='session')
def engine():
    """Um PostgreSQL descartável para toda a execução."""
    with PostgresContainer('postgres:18', driver='psycopg') as postgres:
        engine = create_engine(postgres.get_connection_url())
        yield engine
        engine.dispose()


@pytest.fixture(autouse=True)
def banco(engine):
    """Tabelas novas por teste e uma sessão por requisição."""

    # NullPool: cada requisição do TestClient usa um loop de eventos novo.
    engine_async = create_async_engine(engine.url, poolclass=NullPool)

    factory = create_session_factory(engine_async)
    rate_limit.login.limpar()
    Base.metadata.create_all(engine)
    app.dependency_overrides[get_session_factory] = lambda: factory
    yield
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)


@pytest.fixture
def alembic_config(engine):
    Base.metadata.drop_all(engine)
    config = Config('alembic.ini')
    config.set_main_option(
        'sqlalchemy.url',
        engine.url.render_as_string(hide_password=False),
    )
    yield config
    command.downgrade(config, 'base')
