# Atividade de Programação para Internet II
 - Professor: Jonathas Jivago
 - Aluno: Mateus de Araujo

# API de Lista de Tarefas (To-Do)

API REST desenvolvida em Python com FastAPI.

A implementação foi organizada com base no estilo dos repositórios de referência fornecidos: rotas FastAPI separadas dos serviços HTTP, repositório de dados e schemas Pydantic. Também foram usadas práticas vistas no material de aula, como `HTTPStatus`, `Annotated`, `Query`, `response_model` e `model_dump()`.

## Requisitos

- Python 3.14 e [uv](https://docs.astral.sh/uv/)
- Node 22 ou mais novo
- Docker

## Tudo com Docker

```powershell
Copy-Item .env.example .env   # preencha SECRET_KEY
docker compose up -d --build --wait
```

Frontend em http://127.0.0.1:8080 e API em http://127.0.0.1:8000/docs. Para parar: `docker compose down` (os dados continuam no volume).

Gere a chave com:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

## Desenvolvimento

Backend (o `.env` fica na raiz do repositório):

```powershell
docker compose up -d --wait banco
cd app/backend
uv sync
uv run alembic upgrade head
uv run task run      # http://127.0.0.1:8000/docs
```

No Windows, o psycopg assíncrono exige outro loop de eventos. O `task run` já cuida disso; chamando o uvicorn direto, acrescente `--loop asyncio:SelectorEventLoop`.

Frontend, a partir da raiz:

```powershell
npm install
npm run dev --workspace @todo/frontend   # http://localhost:5173
```

`VITE_API_URL` (em `app/frontend/.env`) aponta para a API, e a API precisa listar o endereço do frontend em `CORS_ORIGINS`. Atalhos na tela: **N** para uma nova tarefa e **/** para buscar.

## Estrutura

Monorepo com npm workspaces e Turborepo. As camadas estão descritas em [ARCHITECTURE.md](ARCHITECTURE.md).

```text
├── compose.yaml        # banco, API e web
├── app/backend/        # FastAPI
└── app/frontend/       # React (Varal de tarefas)
```

## Produção

A API está publicada no Guara Cloud, com deploy automático a cada merge na `main`: https://todo-api-e3c428-todo-api.guaracloud.com/docs

O frontend é publicado na Vercel a partir do `vercel.json`; o endereço da API usado no build está em `app/frontend/.env.production`.

## Saúde

`GET /healthz` indica que a API está no ar; `GET /readyz`, que ela alcança o banco.

## Contas e autenticação

Todas as rotas de `/tarefas` exigem login, e cada pessoa só vê as próprias tarefas.

- `POST /usuarios/`: cria a conta com `nome`, `email` e `senha` (mínimo de 8 caracteres).
- `POST /auth/token`: formulário com `username` (o e-mail) e `password`; devolve o token.
- `GET`, `PUT` e `DELETE /usuarios/me`: vê, altera ou exclui a própria conta.

Envie o token no cabeçalho `Authorization: Bearer <token>` (no Swagger, botão **Authorize**). Ele vale por 30 minutos.

Depois de 5 senhas erradas em 5 minutos, o login daquele e-mail responde `429` por um tempo.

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

Da raiz, `npm test` roda backend e frontend. Só o backend, em `app/backend`:

```powershell
uv run task test    # lint, tipos, testes e cobertura
uv run task format  # corrige o que for possível e formata
```

Os testes sobem um PostgreSQL descartável com testcontainers, então o Docker precisa estar aberto.

## Banco de dados

As tarefas ficam no PostgreSQL; as tags, em uma tabela própria (relacionamento N:N). Depois de alterar os models, em `app/backend`:

```powershell
uv run alembic revision --autogenerate -m "descrição"
uv run alembic upgrade head
```
