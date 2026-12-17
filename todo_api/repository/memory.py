"""Persistência das tarefas em memória."""

from todo_api.schemas.task import TaskDB


class TaskRepository:
    def __init__(self) -> None:
        self._tarefas: dict[int, TaskDB] = {}

    def listar(self) -> list[TaskDB]:
        return list(self._tarefas.values())

    def buscar(self, id: int) -> TaskDB | None:
        return self._tarefas.get(id)

    def proximo_id(self) -> int:
        return max(self._tarefas, default=0) + 1

    def salvar(self, tarefa: TaskDB) -> TaskDB:
        self._tarefas[tarefa.id] = tarefa
        return tarefa

    def remover(self, id: int) -> bool:
        return self._tarefas.pop(id, None) is not None

    def limpar(self) -> None:
        self._tarefas.clear()


repository = TaskRepository()


def get_repository() -> TaskRepository:
    return repository
