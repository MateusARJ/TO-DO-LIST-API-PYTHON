"""Verificações de saúde para o Docker e a plataforma."""

from http import HTTPStatus

from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.dependencies import SessionDep

router = APIRouter(tags=['Saúde'])


@router.get('/healthz', summary='A API está no ar')
async def healthz():
    return {'status': 'ok'}


@router.get('/readyz', summary='A API alcança o banco')
async def readyz(session: SessionDep):
    try:
        await session.execute(text('SELECT 1'))
    except (SQLAlchemyError, OSError) as erro:
        raise HTTPException(
            status_code=HTTPStatus.SERVICE_UNAVAILABLE,
            detail='Banco indisponível',
        ) from erro
    return {'status': 'ok'}
