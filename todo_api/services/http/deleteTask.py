from http import HTTPStatus

# pyrefly: ignore [missing-import]
from fastapi import HTTPException

from todo_api.repository.InMemoryDB import db


def DeleteTask(id: int) -> None:
    for i, task in enumerate(db):
        if task.id == id:
            del db[i]
            return

    raise HTTPException(
        status_code=HTTPStatus.NOT_FOUND,
        detail="Tarefa não encontrada",
    )
