from http import HTTPStatus

# pyrefly: ignore [missing-import]
from fastapi import HTTPException

from todo_api.repository.InMemoryDB import db
from todo_api.squemas.taskSquema import TaskDB


def GetTaskById(id: int) -> TaskDB:
    for task in db:
        if task.id == id:
            return task

    raise HTTPException(
        status_code=HTTPStatus.NOT_FOUND,
        detail="Tarefa não encontrada",
    )
