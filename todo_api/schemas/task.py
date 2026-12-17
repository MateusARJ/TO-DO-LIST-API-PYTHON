from datetime import date, datetime

# pyrefly: ignore [missing-import]
from pydantic import BaseModel, ConfigDict, Field


class TaskSchema(BaseModel):
    """Dados aceitos pelo usuário ao criar ou atualizar uma tarefa."""

    titulo: str = Field(
        min_length=1,
        max_length=120,
        title='Título',
        description='Título da tarefa.',
        examples=['Estudar FastAPI'],
    )
    descricao: str = Field(
        min_length=1,
        max_length=500,
        title='Descrição',
        description='Descrição da tarefa.',
        examples=['Revisar criação de APIs REST'],
    )
    concluida: bool = False
    tags: list[str] = Field(default_factory=list)


class TaskDB(TaskSchema):
    """Representação completa da tarefa armazenada."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    data_criacao: datetime
    data_atualizacao: datetime


class TaskFilter(BaseModel):
    """Parâmetros de consulta da listagem."""

    concluida: bool | None = Field(
        None, description='Filtra pela situação da tarefa.'
    )
    tag: str | None = Field(None, description='Filtra pela tag informada.')
    titulo: str | None = Field(
        None, description='Procura o texto dentro do título.'
    )
    ordenar_por: str | None = Field(
        None,
        description='Aceita: id, titulo, data_criacao ou data_atualizacao.',
    )
    ordem: str = Field('asc', description='Pode ser asc ou desc.')
    pagina: int = Field(1, ge=1, description='Número da página.')
    limite: int = Field(10, ge=1, le=100, description='Tarefas por página.')
    data_inicio: date | None = Field(None, description='Formato YYYY-MM-DD.')
    data_fim: date | None = Field(None, description='Formato YYYY-MM-DD.')


class TaskPage(BaseModel):
    """Página de resultados da listagem."""

    pagina: int
    limite: int
    total: int
    tarefas: list[TaskDB]
