"""Endpoints de cadastro, login e perfil."""

from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.dependencies import CurrentUser, UserServiceDep
from app.schemas.users import Token, UserPublic, UserSchema

router = APIRouter()


@router.post(
    '/usuarios/',
    response_model=UserPublic,
    status_code=HTTPStatus.CREATED,
    tags=['Usuários'],
    summary='Criar conta',
)
async def criar_usuario(dados: UserSchema, service: UserServiceDep):
    return await service.criar(dados)


@router.post(
    '/auth/token',
    response_model=Token,
    tags=['Autenticação'],
    summary='Entrar (o campo username recebe o e-mail)',
)
async def entrar(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    service: UserServiceDep,
):
    token = await service.autenticar(form.username, form.password)
    return Token(access_token=token)


@router.get(
    '/usuarios/me',
    response_model=UserPublic,
    tags=['Usuários'],
    summary='Meu perfil',
)
async def meu_perfil(usuario: CurrentUser):
    return usuario


@router.put(
    '/usuarios/me',
    response_model=UserPublic,
    tags=['Usuários'],
    summary='Atualizar minha conta',
)
async def atualizar_conta(
    dados: UserSchema, usuario: CurrentUser, service: UserServiceDep
):
    return await service.atualizar(usuario, dados)


@router.delete(
    '/usuarios/me',
    status_code=HTTPStatus.NO_CONTENT,
    tags=['Usuários'],
    summary='Excluir minha conta e tarefas',
)
async def excluir_conta(usuario: CurrentUser, service: UserServiceDep):
    await service.remover(usuario)
