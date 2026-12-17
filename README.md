# Atividade de Programação para Internet II
 - Professor: Jonathas Jivago
 - Aluno: Mateus de Araujo

# API de Lista de Tarefas (To-Do)

API REST desenvolvida em Python com FastAPI.

A implementação foi organizada com base no estilo dos repositórios de referência fornecidos: rotas FastAPI separadas dos serviços HTTP, repositório em memória e schemas Pydantic. Também foram usadas práticas vistas no material de aula, como `HTTPStatus`, `Annotated`, `Query`, `response_model` e `model_dump()`.

## Requisitos

- Python 3.14
- [uv](https://docs.astral.sh/uv/)

## Instalação

```powershell
uv sync
```

## Execução

```powershell
uv run task run
```

Depois acesse:

- API: http://127.0.0.1:8000/
- Swagger: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Estrutura

```text
TO-DO-LIST-API-PYTHON/
├── main.py
├── pyproject.toml
├── uv.lock
├── tests/
└── todo_api/
    ├── exceptions.py   # erros de domínio
    ├── routers/        # endpoints
    ├── schemas/        # entrada e saída (Pydantic)
    ├── services/       # regras de negócio
    └── repository/     # persistência em memória
```

## Endpoints obrigatórios

### Criar

`POST /tarefas/`

```json
{
  "titulo": "Estudar FastAPI",
  "descricao": "Revisar criação de APIs REST",
  "tags": ["python", "fastapi", "backend"]
}
```

Os campos `id`, `concluida`, `data_criacao` e `data_atualizacao` são preenchidos pela aplicação.

### Listar

`GET /tarefas/`

### Consultar por ID

`GET /tarefas/{id}`

### Atualizar

`PUT /tarefas/{id}`

```json
{
  "titulo": "Estudar FastAPI",
  "descricao": "Estudar rotas, parâmetros e respostas",
  "concluida": true,
  "tags": ["python", "fastapi"]
}
```

A `data_atualizacao` é renovada automaticamente.

### Atualizar parte da tarefa

`PATCH /tarefas/{id}`

```json
{
  "concluida": true
}
```

Só os campos enviados mudam; campos com `null` são ignorados.

### Validações

- `titulo` (1 a 120 caracteres) e `descricao` (1 a 500) têm os espaços das pontas removidos.
- `tags`: até 10, cada uma com 1 a 30 caracteres; repetidas são removidas.
- Campos e parâmetros desconhecidos, ou `id` menor que 1, retornam `422`.
- `ordem`, `ordenar_por` ou período inválidos retornam `400`.

### Excluir

`DELETE /tarefas/{id}`

## Filtros

Situação:

`GET /tarefas/?concluida=false`

Tag:

`GET /tarefas/?tag=python`

Título contendo texto:

`GET /tarefas/?titulo=python`

Combinação:

`GET /tarefas/?concluida=false&tag=python`

## Ordenação

`GET /tarefas/?ordenar_por=id&ordem=asc`

`GET /tarefas/?ordenar_por=titulo&ordem=desc`

`GET /tarefas/?ordenar_por=data_criacao&ordem=desc`

Campos aceitos: `id`, `titulo`, `data_criacao`, `data_atualizacao`.

A ordem aceita `asc` e `desc`.

## Paginação

`GET /tarefas/?pagina=2&limite=10`

Resposta:

```json
{
  "pagina": 2,
  "limite": 10,
  "total": 35,
  "tarefas": []
}
```

## Consulta por período

`GET /tarefas/?data_inicio=2026-09-01&data_fim=2026-09-09`

O filtro considera todo o dia inicial e todo o dia final.

## Exemplo completo

```text
GET /tarefas/?concluida=false&tag=python&ordenar_por=data_criacao&ordem=desc&pagina=1&limite=10
```

## Testes e qualidade

```powershell
uv run task test    # lint, testes e relatório de cobertura (htmlcov/)
uv run task format  # corrige o que for possível e formata
uv run task lint    # apenas verifica
```

## Observação importante

A persistência está propositalmente em memória para acompanhar as práticas dos repositórios de referência e deixar a atividade focada em FastAPI, métodos HTTP, parâmetros, manipulação de dados e organização da aplicação. Ao reiniciar a API, os dados cadastrados são perdidos.
