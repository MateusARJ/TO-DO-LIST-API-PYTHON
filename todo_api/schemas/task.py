from datetime import date, datetime
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
)


def _sem_nulo(valor: str) -> str:
    if '\x00' in valor:
        raise ValueError('o caractere nulo não é permitido')
    return valor


# O PostgreSQL recusa o caractere nulo em colunas de texto.
Texto = Annotated[str, AfterValidator(_sem_nulo)]
Tag = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=30),
    AfterValidator(_sem_nulo),
]


class TaskSchema(BaseModel):
    """Dados aceitos pelo usuário ao criar ou atualizar uma tarefa."""

    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)

    titulo: Texto = Field(
        min_length=1,
        max_length=120,
        title='Título',
        description='Título da tarefa.',
        examples=['Estudar FastAPI'],
    )
    descricao: Texto = Field(
        min_length=1,
        max_length=500,
        title='Descrição',
        description='Descrição da tarefa.',
        examples=['Revisar criação de APIs REST'],
    )
    concluida: bool = False
    tags: list[Tag] = Field(default_factory=list, max_length=10)

    @field_validator('tags')
    @classmethod
    def remover_repetidas(cls, tags: list[str]) -> list[str]:
        return list(dict.fromkeys(tags))


class TaskPatch(BaseModel):
    """Atualização parcial: só os campos enviados mudam."""

    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)

    titulo: Texto | None = Field(None, min_length=1, max_length=120)
    descricao: Texto | None = Field(None, min_length=1, max_length=500)
    concluida: bool | None = None
    tags: list[Tag] | None = Field(None, max_length=10)


class TaskDB(TaskSchema):
    """Representação completa da tarefa armazenada."""

    model_config = ConfigDict(from_attributes=True, extra='ignore')

    id: int
    data_criacao: datetime
    data_atualizacao: datetime


class TaskFilter(BaseModel):
    """Parâmetros de consulta da listagem."""

    model_config = ConfigDict(extra='forbid')

    concluida: bool | None = Field(
        None, description='Filtra pela situação da tarefa.'
    )
    tag: Texto | None = Field(None, description='Filtra pela tag informada.')
    titulo: Texto | None = Field(
        None, description='Procura o texto dentro do título.'
    )
    ordenar_por: str | None = Field(
        None,
        description='Aceita: id, titulo, data_criacao ou data_atualizacao.',
    )
    ordem: str = Field('asc', description='Pode ser asc ou desc.')
    pagina: int = Field(
        1, ge=1, le=1_000_000_000, description='Número da página.'
    )
    limite: int = Field(10, ge=1, le=100, description='Tarefas por página.')
    data_inicio: date | None = Field(None, description='Formato YYYY-MM-DD.')
    data_fim: date | None = Field(None, description='Formato YYYY-MM-DD.')


class TaskPage(BaseModel):
    """Página de resultados da listagem."""

    pagina: int
    limite: int
    total: int
    tarefas: list[TaskDB]
