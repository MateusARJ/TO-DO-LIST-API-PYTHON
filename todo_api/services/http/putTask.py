from datetime import datetime
from http import HTTPStatus

# pyrefly: ignore [missing-import]
from fastapi import HTTPException

from todo_api.repository.InMemoryDB import db
from todo_api.squemas.taskSquema import TaskDB, TaskSchema


def PutTask(id: int, task: TaskSchema) -> TaskDB:
    for i, current_task in enumerate(db):
        if current_task.id == id:
            task_atualizada = TaskDB(
                id=current_task.id,
                **task.model_dump(),
                data_criacao=current_task.data_criacao,
                data_atualizacao=datetime.now(),
            )
            db[i] = task_atualizada
            return task_atualizada

    raise HTTPException(
        status_code=HTTPStatus.NOT_FOUND,
        detail="Tarefa não encontrada",
    )
