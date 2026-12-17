"""Endpoints de tarefas."""

from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Path, Query

from app.dependencies import TaskServiceDep
from app.schemas.tasks import (
    TaskDB,
    TaskFilter,
    TaskPage,
    TaskPatch,
    TaskSchema,
)

router = APIRouter(prefix='/tarefas', tags=['Tarefas'])

# Limite do INTEGER do PostgreSQL.
TaskId = Annotated[int, Path(ge=1, le=2_147_483_647)]


@router.get('/', response_model=TaskPage, summary='Listar tarefas')
async def listar_tarefas(
    service: TaskServiceDep, filtro: Annotated[TaskFilter, Query()]
):
    return await service.listar(filtro)


@router.get('/{id}', response_model=TaskDB, summary='Consultar tarefa por ID')
async def consultar_tarefa(id: TaskId, service: TaskServiceDep):
    return await service.buscar(id)


@router.post(
    '/',
    response_model=TaskDB,
    status_code=HTTPStatus.CREATED,
    summary='Criar tarefa',
)
async def criar_tarefa(dados: TaskSchema, service: TaskServiceDep):
    return await service.criar(dados)


@router.put('/{id}', response_model=TaskDB, summary='Atualizar tarefa')
async def atualizar_tarefa(
    id: TaskId, dados: TaskSchema, service: TaskServiceDep
):
    return await service.atualizar(id, dados)


@router.patch(
    '/{id}', response_model=TaskDB, summary='Atualizar parte da tarefa'
)
async def atualizar_parte_da_tarefa(
    id: TaskId, dados: TaskPatch, service: TaskServiceDep
):
    return await service.atualizar_parcial(id, dados)


@router.delete(
    '/{id}', status_code=HTTPStatus.NO_CONTENT, summary='Excluir tarefa'
)
async def excluir_tarefa(id: TaskId, service: TaskServiceDep):
    await service.remover(id)
