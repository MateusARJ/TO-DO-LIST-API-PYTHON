"""Acesso às tarefas. Importa apenas os models."""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Tag, Tarefa, TarefaTag


@dataclass(frozen=True)
class Consulta:
    """Filtros, ordem e recorte de uma listagem."""

    concluida: bool | None = None
    tag: str | None = None
    titulo: str | None = None
    criada_de: datetime | None = None
    criada_ate: datetime | None = None
    ordenar_por: str | None = None
    decrescente: bool = False
    offset: int = 0
    limit: int = 10


def _condicoes(consulta: Consulta) -> list:
    condicoes = []

    if consulta.concluida is not None:
        condicoes.append(Tarefa.concluida == consulta.concluida)

    if consulta.tag is not None:
        tag = consulta.tag.strip().lower()
        condicoes.append(
            Tarefa.vinculos.any(TarefaTag.tag.has(func.lower(Tag.nome) == tag))
        )

    if consulta.titulo is not None:
        condicoes.append(
            Tarefa.titulo.icontains(consulta.titulo.strip(), autoescape=True)
        )

    if consulta.criada_de is not None:
        condicoes.append(Tarefa.data_criacao >= consulta.criada_de)

    if consulta.criada_ate is not None:
        condicoes.append(Tarefa.data_criacao <= consulta.criada_ate)

    return condicoes


class TaskRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def listar(
        self, usuario_id: int, consulta: Consulta
    ) -> tuple[int, list[Tarefa]]:
        condicoes = [
            Tarefa.usuario_id == usuario_id,
            *_condicoes(consulta),
        ]
        total = await self.session.scalar(
            select(func.count()).select_from(Tarefa).where(*condicoes)
        )

        ordem = [Tarefa.id.asc()]
        if consulta.ordenar_por is not None:
            coluna = getattr(Tarefa, consulta.ordenar_por)
            ordem.insert(
                0, coluna.desc() if consulta.decrescente else coluna.asc()
            )

        tarefas = await self.session.scalars(
            select(Tarefa)
            .where(*condicoes)
            .order_by(*ordem)
            .offset(consulta.offset)
            .limit(consulta.limit)
        )
        return total or 0, list(tarefas)

    async def buscar(self, usuario_id: int, id: int) -> Tarefa | None:
        return await self.session.scalar(
            select(Tarefa).where(
                Tarefa.id == id, Tarefa.usuario_id == usuario_id
            )
        )

    async def adicionar(self, tarefa: Tarefa, tags: list[str]) -> None:
        await self._vincular(tarefa, tags)
        self.session.add(tarefa)
        await self.session.flush()

    async def trocar_tags(self, tarefa: Tarefa, tags: list[str]) -> None:
        # Apaga os vínculos antes de recriar: a chave primária se repete.
        tarefa.vinculos.clear()
        await self.session.flush()
        await self._vincular(tarefa, tags)

    async def remover(self, tarefa: Tarefa) -> None:
        await self.session.delete(tarefa)

    async def _vincular(self, tarefa: Tarefa, nomes: list[str]) -> None:
        if not nomes:
            return

        # ON CONFLICT evita erro quando duas requisições criam a mesma tag.
        await self.session.execute(
            insert(Tag)
            .values([{'nome': nome} for nome in sorted(nomes)])
            .on_conflict_do_nothing(index_elements=[Tag.nome])
        )
        tags = {
            tag.nome: tag
            for tag in await self.session.scalars(
                select(Tag).where(Tag.nome.in_(nomes))
            )
        }
        tarefa.vinculos.extend(
            TarefaTag(tag=tags[nome], posicao=posicao)
            for posicao, nome in enumerate(nomes)
        )
