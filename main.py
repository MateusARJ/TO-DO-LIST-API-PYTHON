# pyrefly: ignore [missing-import]
from fastapi import FastAPI

from todo_api.aplication.root import router as root_router
from todo_api.aplication.tasksRouter import routerTask

app = FastAPI(
    title='API de Lista de Tarefas',
    description=(
        'API REST desenvolvida para a atividade prática de '
        'Programação para Internet II.'
    ),
    version='1.0.0',
)

app.include_router(root_router)
app.include_router(routerTask, prefix='/tarefas', tags=['Tarefas'])
