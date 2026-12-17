"""Engine única por aplicação e uma sessão por requisição."""

from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session

from todo_api.config import Settings


@lru_cache
def get_engine() -> Engine:
    return create_engine(Settings().DATABASE_URL)


def get_session():
    with Session(get_engine(), expire_on_commit=False) as session:
        yield session
