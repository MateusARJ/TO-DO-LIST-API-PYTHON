# Atividade de Programação para Internet II
 - Professor: Jonathas Jivago
 - Aluno: Mateus de Araujo
 - Matricula: 2025116TADS0039

# API de Lista de Tarefas (To-Do)

API REST desenvolvida em Python com FastAPI.

A implementação foi organizada com base no estilo dos repositórios de referência fornecidos: rotas FastAPI separadas dos serviços HTTP, repositório em memória e schemas Pydantic. Também foram usadas práticas vistas no material de aula, como `HTTPStatus`, `Annotated`, `Query`, `response_model` e `model_dump()`.

## Requisitos

- Python 3.10+
- pip

## Instalação no Windows / PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Caso o PowerShell bloqueie a ativação do ambiente virtual, é possível executar o servidor pelo Python do ambiente virtual:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

## Execução

```powershell
python -m uvicorn main:app --reload
```

Depois acesse:

- API: http://127.0.0.1:8000/
- Swagger: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Estrutura

```text
atividade_to_do_api/
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
├── .python-version
├── tests/
│   └── test_tarefas.py
└── todo_api/
    ├── __init__.py
    ├── aplication/
    │   ├── __init__.py
    │   ├── root.py
    │   └── tasksRouter.py
    ├── repository/
    │   ├── __init__.py
    │   └── InMemoryDB.py
    ├── services/
    │   ├── __init__.py
    │   └── http/
    │       ├── __init__.py
    │       ├── deleteTask.py
    │       ├── getAllTask.py
    │       ├── getTaskById.py
    │       ├── postTask.py
    │       └── putTask.py
    └── squemas/
        ├── __init__.py
        └── taskSquema.py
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

## Testes

```powershell
pytest -q
```

## Observação importante

A persistência está propositalmente em memória para acompanhar as práticas dos repositórios de referência e deixar a atividade focada em FastAPI, métodos HTTP, parâmetros, manipulação de dados e organização da aplicação. Ao reiniciar a API, os dados cadastrados são perdidos.
