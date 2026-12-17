"""Endpoints de tarefas."""

from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query

from todo_api.repository.tasks import TaskRepository
from todo_api.routers.dependencies import get_repository
from todo_api.schemas.task import (
    TaskDB,
    TaskFilter,
    TaskPage,
    TaskPatch,
    TaskSchema,
)
from todo_api.services import tasks as service

router = APIRouter(prefix='/tarefas', tags=['Tarefas'])

Repo = Annotated[TaskRepository, Depends(get_repository)]
# Limite do INTEGER do PostgreSQL.
TaskId = Annotated[int, Path(ge=1, le=2_147_483_647)]


@router.get('/', response_model=TaskPage, summary='Listar tarefas')
async def listar_tarefas(repo: Repo, filtro: Annotated[TaskFilter, Query()]):
    return await service.listar(repo, filtro)


@router.get('/{id}', response_model=TaskDB, summary='Consultar tarefa por ID')
async def consultar_tarefa(id: TaskId, repo: Repo):
    return await service.buscar(repo, id)


@router.post(
    '/',
    response_model=TaskDB,
    status_code=HTTPStatus.CREATED,
    summary='Criar tarefa',
)
async def criar_tarefa(dados: TaskSchema, repo: Repo):
    return await service.criar(repo, dados)


@router.put('/{id}', response_model=TaskDB, summary='Atualizar tarefa')
async def atualizar_tarefa(id: TaskId, dados: TaskSchema, repo: Repo):
    return await service.atualizar(repo, id, dados)


@router.patch(
    '/{id}', response_model=TaskDB, summary='Atualizar parte da tarefa'
)
async def atualizar_parte_da_tarefa(id: TaskId, dados: TaskPatch, repo: Repo):
    return await service.atualizar_parcial(repo, id, dados)


@router.delete(
    '/{id}', status_code=HTTPStatus.NO_CONTENT, summary='Excluir tarefa'
)
async def excluir_tarefa(id: TaskId, repo: Repo):
    await service.remover(repo, id)
