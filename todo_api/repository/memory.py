"""Persistência das tarefas em memória."""

from itertools import count

from todo_api.schemas.task import TaskDB


class TaskRepository:
    def __init__(self) -> None:
        self._tarefas: dict[int, TaskDB] = {}
        self._ids = count(1)

    def listar(self) -> list[TaskDB]:
        return list(self._tarefas.values())

    def buscar(self, id: int) -> TaskDB | None:
        return self._tarefas.get(id)

    def proximo_id(self) -> int:
        return next(self._ids)

    def salvar(self, tarefa: TaskDB) -> TaskDB:
        self._tarefas[tarefa.id] = tarefa
        return tarefa

    def remover(self, id: int) -> bool:
        return self._tarefas.pop(id, None) is not None

    def limpar(self) -> None:
        self._tarefas.clear()
        self._ids = count(1)


repository = TaskRepository()


def get_repository() -> TaskRepository:
    return repository
