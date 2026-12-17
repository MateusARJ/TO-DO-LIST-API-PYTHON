from datetime import date
from http import HTTPStatus
from typing import Annotated

# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Query

from todo_api import (
    DeleteTask,
    GetTask,
    GetTaskById,
    PostTask,
    PutTask,
    TaskDB,
    TaskSchema,
)

routerTask = APIRouter()


@routerTask.get('/', summary='Listar tarefas')
def GetAll(
    concluida: Annotated[
        bool | None,
        Query(
            title='Concluída', description='Filtra pela situação da tarefa.'
        ),
    ] = None,
    tag: Annotated[
        str | None,
        Query(
            title='Tag',
            description='Filtra pelas tarefas que possuem a tag informada.',
        ),
    ] = None,
    titulo: Annotated[
        str | None,
        Query(
            title='Título',
            description='Procura o texto informado dentro do título.',
        ),
    ] = None,
    ordenar_por: Annotated[
        str | None,
        Query(
            title='Campo de ordenação',
            description=(
                'Aceita: id, titulo, data_criacao ou data_atualizacao.'
            ),
        ),
    ] = None,
    ordem: Annotated[
        str, Query(title='Ordem', description='Pode ser asc ou desc.')
    ] = 'asc',
    pagina: Annotated[
        int, Query(title='Página', description='Número da página.', ge=1)
    ] = 1,
    limite: Annotated[
        int,
        Query(
            title='Limite',
            description='Quantidade máxima de tarefas por página.',
            ge=1,
            le=100,
        ),
    ] = 10,
    data_inicio: Annotated[
        date | None,
        Query(
            title='Data inicial',
            description='Data inicial no formato YYYY-MM-DD.',
        ),
    ] = None,
    data_fim: Annotated[
        date | None,
        Query(
            title='Data final', description='Data final no formato YYYY-MM-DD.'
        ),
    ] = None,
):
    return GetTask(
        concluida=concluida,
        tag=tag,
        titulo=titulo,
        ordenar_por=ordenar_por,
        ordem=ordem,
        pagina=pagina,
        limite=limite,
        data_inicio=data_inicio,
        data_fim=data_fim,
    )


@routerTask.get(
    '/{id}', status_code=HTTPStatus.OK, summary='Consultar tarefa por ID'
)
def GetById(id: int):
    return GetTaskById(id)


@routerTask.post(
    '/',
    response_model=TaskDB,
    status_code=HTTPStatus.CREATED,
    summary='Criar tarefa',
)
def Post(task: TaskSchema):
    return PostTask(task)


@routerTask.put(
    '/{id}',
    response_model=TaskDB,
    status_code=HTTPStatus.OK,
    summary='Atualizar tarefa',
)
def Put(id: int, task: TaskSchema):
    return PutTask(id=id, task=task)


@routerTask.delete(
    '/{id}', status_code=HTTPStatus.NO_CONTENT, summary='Excluir tarefa'
)
def Delete(id: int):
    DeleteTask(id=id)
