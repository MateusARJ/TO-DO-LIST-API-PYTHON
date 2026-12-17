from datetime import date, datetime, time
from http import HTTPStatus

# pyrefly: ignore [missing-import]
from fastapi import HTTPException

from todo_api.repository.InMemoryDB import db


CAMPOS_ORDENACAO = {'id', 'titulo', 'data_criacao', 'data_atualizacao'}


def Includes(lista: list[str], tag: str) -> bool:
    """Verifica se uma tag existe na lista."""
    return tag in lista


def _normalizar_texto(valor: str) -> str:
    return valor.strip().lower()


def GetTask(
    concluida: bool | None,
    tag: str | None,
    titulo: str | None,
    ordenar_por: str | None,
    ordem: str,
    pagina: int,
    limite: int,
    data_inicio: date | None,
    data_fim: date | None,
):
    """Lista tarefas aplicando filtros, ordenação, período e paginação."""
    if ordem.lower() not in {'asc', 'desc'}:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail="O parâmetro 'ordem' deve ser 'asc' ou 'desc'.",
        )

    if ordenar_por is not None and ordenar_por not in CAMPOS_ORDENACAO:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail=(
                "O parâmetro 'ordenar_por' é inválido. "
                'Use: id, titulo, data_criacao ou data_atualizacao.'
            ),
        )

    if (
        data_inicio is not None
        and data_fim is not None
        and data_inicio > data_fim
    ):
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail='A data_inicio não pode ser posterior à data_fim.',
        )

    lista_resultado = list(db)

    if concluida is not None:
        lista_resultado = [
            task for task in lista_resultado if task.concluida is concluida
        ]

    if tag is not None:
        tag_normalizada = _normalizar_texto(tag)
        lista_resultado = [
            task
            for task in lista_resultado
            if any(
                _normalizar_texto(tg) == tag_normalizada for tg in task.tags
            )
        ]

    if titulo is not None:
        titulo_normalizado = _normalizar_texto(titulo)
        lista_resultado = [
            task
            for task in lista_resultado
            if titulo_normalizado in _normalizar_texto(task.titulo)
        ]

    if data_inicio is not None:
        inicio = datetime.combine(data_inicio, time.min)
        lista_resultado = [
            task for task in lista_resultado if task.data_criacao >= inicio
        ]

    if data_fim is not None:
        fim = datetime.combine(data_fim, time.max)
        lista_resultado = [
            task for task in lista_resultado if task.data_criacao <= fim
        ]

    if ordenar_por is not None:
        lista_resultado = sorted(
            lista_resultado,
            key=lambda task: getattr(task, ordenar_por),
            reverse=ordem.lower() == 'desc',
        )

    total = len(lista_resultado)
    inicio = (pagina - 1) * limite
    pagina_resultado = lista_resultado[inicio : inicio + limite]

    return {
        'pagina': pagina,
        'limite': limite,
        'total': total,
        'tarefas': pagina_resultado,
    }
