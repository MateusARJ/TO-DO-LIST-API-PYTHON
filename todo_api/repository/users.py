"""Acesso aos usuários no banco."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from todo_api.database import get_session
from todo_api.exceptions import EmailJaCadastradoError
from todo_api.models import Usuario


class UserRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def buscar(self, id: int) -> Usuario | None:
        return self.session.get(Usuario, id)

    def buscar_por_email(self, email: str) -> Usuario | None:
        return self.session.scalar(
            select(Usuario).where(Usuario.email == email)
        )

    def salvar(self, usuario: Usuario) -> Usuario:
        self.session.add(usuario)
        try:
            self.session.commit()
        except IntegrityError as erro:
            self.session.rollback()
            raise EmailJaCadastradoError('E-mail já cadastrado') from erro
        return usuario

    def remover(self, usuario: Usuario) -> None:
        self.session.delete(usuario)
        self.session.commit()


def get_user_repository(
    session: Annotated[Session, Depends(get_session)],
) -> UserRepository:
    return UserRepository(session)
