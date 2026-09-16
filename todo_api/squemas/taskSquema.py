from datetime import datetime

# pyrefly: ignore [missing-import]
from pydantic import BaseModel, ConfigDict, Field


class TaskSchema(BaseModel):
    """Dados aceitos pelo usuário ao criar ou atualizar uma tarefa."""

    titulo: str = Field(
        min_length=1,
        max_length=120,
        title="Título",
        description="Título da tarefa.",
        examples=["Estudar FastAPI"],
    )
    descricao: str = Field(
        min_length=1,
        max_length=500,
        title="Descrição",
        description="Descrição da tarefa.",
        examples=["Revisar criação de APIs REST"],
    )
    concluida: bool = False
    tags: list[str] = Field(default_factory=list)


class TaskDB(TaskSchema):
    """Representação completa da tarefa armazenada."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    data_criacao: datetime
    data_atualizacao: datetime
