"""Regras de negócio das tarefas."""

from datetime import date, datetime, time

from todo_api.exceptions import (
    FiltroInvalidoError,
    TarefaNaoEncontradaError,
)
from todo_api.repository.memory import TaskRepository
from todo_api.schemas.task import (
    TaskDB,
    TaskFilter,
    TaskPage,
    TaskPatch,
    TaskSchema,
)

CAMPOS_ORDENACAO = {'id', 'titulo', 'data_criacao', 'data_atualizacao'}


def _normalizar_texto(valor: str) -> str:
    return valor.strip().lower()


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


def _no_periodo(tarefa: TaskDB, inicio: date | None, fim: date | None) -> bool:
    if inicio and tarefa.data_criacao < datetime.combine(inicio, time.min):
        return False
    return not fim or tarefa.data_criacao <= datetime.combine(fim, time.max)


def _atende(tarefa: TaskDB, filtro: TaskFilter) -> bool:
    if (
        filtro.concluida is not None
        and tarefa.concluida is not filtro.concluida
    ):
        return False

    if filtro.tag is not None:
        tag = _normalizar_texto(filtro.tag)
        if all(_normalizar_texto(t) != tag for t in tarefa.tags):
            return False

    if filtro.titulo is not None and _normalizar_texto(
        filtro.titulo
    ) not in _normalizar_texto(tarefa.titulo):
        return False

    return _no_periodo(tarefa, filtro.data_inicio, filtro.data_fim)


def listar(repo: TaskRepository, filtro: TaskFilter) -> TaskPage:
    """Lista tarefas aplicando filtros, ordenação e paginação."""
    _validar_filtro(filtro)
    tarefas = [t for t in repo.listar() if _atende(t, filtro)]

    if filtro.ordenar_por is not None:
        tarefas.sort(
            key=lambda t: getattr(t, filtro.ordenar_por),
            reverse=filtro.ordem.lower() == 'desc',
        )

    inicio = (filtro.pagina - 1) * filtro.limite
    return TaskPage(
        pagina=filtro.pagina,
        limite=filtro.limite,
        total=len(tarefas),
        tarefas=tarefas[inicio : inicio + filtro.limite],
    )


def buscar(repo: TaskRepository, id: int) -> TaskDB:
    tarefa = repo.buscar(id)
    if tarefa is None:
        raise TarefaNaoEncontradaError('Tarefa não encontrada')
    return tarefa


def criar(repo: TaskRepository, dados: TaskSchema) -> TaskDB:
    agora = datetime.now()
    return repo.salvar(
        TaskDB(
            id=repo.proximo_id(),
            **dados.model_dump(),
            data_criacao=agora,
            data_atualizacao=agora,
        )
    )


def atualizar(repo: TaskRepository, id: int, dados: TaskSchema) -> TaskDB:
    atual = buscar(repo, id)
    return repo.salvar(
        TaskDB(
            id=atual.id,
            **dados.model_dump(),
            data_criacao=atual.data_criacao,
            data_atualizacao=datetime.now(),
        )
    )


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
    if not repo.remover(id):
        raise TarefaNaoEncontradaError('Tarefa não encontrada')
