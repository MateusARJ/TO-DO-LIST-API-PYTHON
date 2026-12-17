"""Schemas de usuário e token."""

from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)

from todo_api.schemas.task import Texto

Email = Annotated[EmailStr, AfterValidator(str.lower)]


class UserSchema(BaseModel):
    model_config = ConfigDict(extra='forbid')

    nome: Annotated[
        Texto,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
    ]
    email: Email
    senha: str = Field(min_length=8, max_length=128)


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: str


class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'
