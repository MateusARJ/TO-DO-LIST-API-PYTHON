"""Tabelas do banco: tarefas e tags em relacionamento N:N."""

from datetime import datetime

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)


class Base(DeclarativeBase):
    pass


class Usuario(Base):
    __tablename__ = 'usuarios'

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    senha_hash: Mapped[str] = mapped_column(String(255))


class Tag(Base):
    __tablename__ = 'tags'

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(30), unique=True)


class TarefaTag(Base):
    """Associação N:N; `posicao` preserva a ordem enviada."""

    __tablename__ = 'tarefas_tags'

    tarefa_id: Mapped[int] = mapped_column(
        ForeignKey('tarefas.id', ondelete='CASCADE'), primary_key=True
    )
    tag_id: Mapped[int] = mapped_column(
        ForeignKey('tags.id'), primary_key=True, index=True
    )
    posicao: Mapped[int]
    tag: Mapped[Tag] = relationship(lazy='joined')


class Tarefa(Base):
    __tablename__ = 'tarefas'

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(120))
    descricao: Mapped[str] = mapped_column(String(500))
    concluida: Mapped[bool]
    data_criacao: Mapped[datetime] = mapped_column(index=True)
    data_atualizacao: Mapped[datetime]
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey(
            'usuarios.id',
            name='tarefas_usuario_id_fkey',
            ondelete='CASCADE',
        ),
        index=True,
    )
    vinculos: Mapped[list[TarefaTag]] = relationship(
        cascade='all, delete-orphan',
        order_by=TarefaTag.posicao,
        lazy='selectin',
    )

    @property
    def tags(self) -> list[str]:
        return [vinculo.tag.nome for vinculo in self.vinculos]
