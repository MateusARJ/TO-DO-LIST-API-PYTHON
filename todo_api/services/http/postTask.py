from datetime import datetime

from todo_api.repository.InMemoryDB import db
from todo_api.squemas.taskSquema import TaskDB, TaskSchema


def PostTask(request: TaskSchema) -> TaskDB:
    """Cria uma tarefa e preenche os campos automáticos."""
    agora = datetime.now()
    task_with_id = TaskDB(
        id=max((task.id for task in db), default=0) + 1,
        **request.model_dump(),
        data_criacao=agora,
        data_atualizacao=agora,
    )
    db.append(task_with_id)
    return task_with_id
