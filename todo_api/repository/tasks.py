"""Acesso às tarefas no banco."""

from datetime import datetime, time

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from todo_api.models import Tag, Tarefa, TarefaTag
from todo_api.schemas.task import TaskFilter, TaskSchema


def _condicoes(filtro: TaskFilter) -> list:
    condicoes = []

    if filtro.concluida is not None:
        condicoes.append(Tarefa.concluida == filtro.concluida)

    if filtro.tag is not None:
        tag = filtro.tag.strip().lower()
        condicoes.append(
            Tarefa.vinculos.any(TarefaTag.tag.has(func.lower(Tag.nome) == tag))
        )

    if filtro.titulo is not None:
        condicoes.append(
            Tarefa.titulo.icontains(filtro.titulo.strip(), autoescape=True)
        )

    if filtro.data_inicio is not None:
        inicio = datetime.combine(filtro.data_inicio, time.min)
        condicoes.append(Tarefa.data_criacao >= inicio)

    if filtro.data_fim is not None:
        fim = datetime.combine(filtro.data_fim, time.max)
        condicoes.append(Tarefa.data_criacao <= fim)

    return condicoes


class TaskRepository:
    """Só enxerga as tarefas de um usuário."""

    def __init__(self, session: AsyncSession, usuario_id: int) -> None:
        self.session = session
        self.usuario_id = usuario_id

    async def listar(self, filtro: TaskFilter) -> tuple[int, list[Tarefa]]:
        condicoes = [
            Tarefa.usuario_id == self.usuario_id,
            *_condicoes(filtro),
        ]
        total = await self.session.scalar(
            select(func.count()).select_from(Tarefa).where(*condicoes)
        )

        ordem = [Tarefa.id]
        if filtro.ordenar_por is not None:
            coluna = getattr(Tarefa, filtro.ordenar_por)
            if filtro.ordem.lower() == 'desc':
                coluna = coluna.desc()
            ordem.insert(0, coluna)

        tarefas = await self.session.scalars(
            select(Tarefa)
            .where(*condicoes)
            .order_by(*ordem)
            .offset((filtro.pagina - 1) * filtro.limite)
            .limit(filtro.limite)
        )
        return total, list(tarefas)

    async def buscar(self, id: int) -> Tarefa | None:
        return await self.session.scalar(
            select(Tarefa).where(
                Tarefa.id == id, Tarefa.usuario_id == self.usuario_id
            )
        )

    async def criar(self, dados: TaskSchema, agora: datetime) -> Tarefa:
        tarefa = Tarefa(
            **dados.model_dump(exclude={'tags'}),
            data_criacao=agora,
            data_atualizacao=agora,
            # Sem leitura tardia: no modo async ela não é permitida.
            vinculos=[],
            usuario_id=self.usuario_id,
        )
        await self._vincular(tarefa, dados.tags)
        self.session.add(tarefa)
        await self.session.commit()
        return tarefa

    async def atualizar(
        self, tarefa: Tarefa, dados: TaskSchema, agora: datetime
    ) -> Tarefa:
        for campo, valor in dados.model_dump(exclude={'tags'}).items():
            setattr(tarefa, campo, valor)
        tarefa.data_atualizacao = agora
        # Apaga os vínculos antes de recriar: a chave primária se repete.
        tarefa.vinculos.clear()
        await self.session.flush()
        await self._vincular(tarefa, dados.tags)
        await self.session.commit()
        return tarefa

    async def remover(self, tarefa: Tarefa) -> None:
        await self.session.delete(tarefa)
        await self.session.commit()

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
