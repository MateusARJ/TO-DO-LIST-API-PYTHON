"""Regras de negócio das tarefas."""

from datetime import date, datetime, time

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    FiltroInvalidoError,
    TarefaNaoEncontradaError,
)
from app.models import Tarefa
from app.repositories.task import Consulta, TaskRepository
from app.schemas.tasks import (
    TaskDB,
    TaskFilter,
    TaskPage,
    TaskPatch,
    TaskSchema,
)

CAMPOS_ORDENACAO = {'id', 'titulo', 'data_criacao', 'data_atualizacao'}


def _validar_filtro(filtro: TaskFilter) -> None:
    if filtro.ordem.lower() not in {'asc', 'desc'}:
        raise FiltroInvalidoError(
            "O parâmetro 'ordem' deve ser 'asc' ou 'desc'."
        )

    if (
        filtro.ordenar_por is not None
        and filtro.ordenar_por not in CAMPOS_ORDENACAO
    ):
        raise FiltroInvalidoError(
            "O parâmetro 'ordenar_por' é inválido. "
            'Use: id, titulo, data_criacao ou data_atualizacao.'
        )

    if (
        filtro.data_inicio is not None
        and filtro.data_fim is not None
        and filtro.data_inicio > filtro.data_fim
    ):
        raise FiltroInvalidoError(
            'A data_inicio não pode ser posterior à data_fim.'
        )


def _no_dia(dia: date | None, hora: time) -> datetime | None:
    return None if dia is None else datetime.combine(dia, hora)


class TaskService:
    """Opera sempre sobre as tarefas de um único usuário."""

    def __init__(
        self,
        session: AsyncSession,
        tarefas: TaskRepository,
        usuario_id: int,
    ) -> None:
        self.session = session
        self.tarefas = tarefas
        self.usuario_id = usuario_id

    async def listar(self, filtro: TaskFilter) -> TaskPage:
        _validar_filtro(filtro)
        total, tarefas = await self.tarefas.listar(
            self.usuario_id,
            Consulta(
                concluida=filtro.concluida,
                tag=filtro.tag,
                titulo=filtro.titulo,
                criada_de=_no_dia(filtro.data_inicio, time.min),
                criada_ate=_no_dia(filtro.data_fim, time.max),
                ordenar_por=filtro.ordenar_por,
                decrescente=filtro.ordem.lower() == 'desc',
                offset=(filtro.pagina - 1) * filtro.limite,
                limit=filtro.limite,
            ),
        )
        return TaskPage(
            pagina=filtro.pagina,
            limite=filtro.limite,
            total=total,
            tarefas=[TaskDB.model_validate(t) for t in tarefas],
        )

    async def buscar(self, id: int) -> TaskDB:
        return TaskDB.model_validate(await self._obter(id))

    async def criar(self, dados: TaskSchema) -> TaskDB:
        agora = datetime.now()
        tarefa = Tarefa(
            **dados.model_dump(exclude={'tags'}),
            data_criacao=agora,
            data_atualizacao=agora,
            usuario_id=self.usuario_id,
            # Sem leitura tardia: no modo async ela não é permitida.
            vinculos=[],
        )
        await self.tarefas.adicionar(tarefa, dados.tags)
        await self.session.commit()
        return TaskDB.model_validate(tarefa)

    async def atualizar(self, id: int, dados: TaskSchema) -> TaskDB:
        return await self._gravar(await self._obter(id), dados)

    async def atualizar_parcial(self, id: int, dados: TaskPatch) -> TaskDB:
        """Aplica os campos enviados; `null` é ignorado."""
        tarefa = await self._obter(id)
        campos = set(TaskSchema.model_fields)
        completo = TaskSchema.model_validate(
            TaskDB.model_validate(tarefa).model_dump(include=campos)
            | dados.model_dump(exclude_unset=True, exclude_none=True)
        )
        return await self._gravar(tarefa, completo)

    async def remover(self, id: int) -> None:
        await self.tarefas.remover(await self._obter(id))
        await self.session.commit()

    async def _obter(self, id: int) -> Tarefa:
        tarefa = await self.tarefas.buscar(self.usuario_id, id)
        if tarefa is None:
            raise TarefaNaoEncontradaError('Tarefa não encontrada')
        return tarefa

    async def _gravar(self, tarefa: Tarefa, dados: TaskSchema) -> TaskDB:
        for campo, valor in dados.model_dump(exclude={'tags'}).items():
            setattr(tarefa, campo, valor)
        tarefa.data_atualizacao = datetime.now()
        await self.tarefas.trocar_tags(tarefa, dados.tags)
        await self.session.commit()
        return TaskDB.model_validate(tarefa)
