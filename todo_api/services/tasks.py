"""Regras de negócio das tarefas."""

from datetime import datetime

from todo_api.exceptions import (
    FiltroInvalidoError,
    TarefaNaoEncontradaError,
)
from todo_api.models import Tarefa
from todo_api.repository.tasks import TaskRepository
from todo_api.schemas.task import (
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


def listar(repo: TaskRepository, filtro: TaskFilter) -> TaskPage:
    """Lista tarefas aplicando filtros, ordenação e paginação."""
    _validar_filtro(filtro)
    total, tarefas = repo.listar(filtro)
    return TaskPage(
        pagina=filtro.pagina,
        limite=filtro.limite,
        total=total,
        tarefas=tarefas,
    )


def _obter(repo: TaskRepository, id: int) -> Tarefa:
    tarefa = repo.buscar(id)
    if tarefa is None:
        raise TarefaNaoEncontradaError('Tarefa não encontrada')
    return tarefa


def buscar(repo: TaskRepository, id: int) -> TaskDB:
    return TaskDB.model_validate(_obter(repo, id))


def criar(repo: TaskRepository, dados: TaskSchema) -> TaskDB:
    return TaskDB.model_validate(repo.criar(dados, datetime.now()))


def atualizar(repo: TaskRepository, id: int, dados: TaskSchema) -> TaskDB:
    tarefa = repo.atualizar(_obter(repo, id), dados, datetime.now())
    return TaskDB.model_validate(tarefa)


def atualizar_parcial(
    repo: TaskRepository, id: int, dados: TaskPatch
) -> TaskDB:
    """Aplica os campos enviados; `null` é ignorado."""
    atual = buscar(repo, id)
    campos = TaskSchema.model_fields.keys()
    completo = TaskSchema.model_validate(
        atual.model_dump(include=set(campos))
        | dados.model_dump(exclude_unset=True, exclude_none=True)
    )
    return atualizar(repo, id, completo)


def remover(repo: TaskRepository, id: int) -> None:
    repo.remover(_obter(repo, id))
