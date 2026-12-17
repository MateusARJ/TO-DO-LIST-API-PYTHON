# API de Lista de Tarefas (To-Do)

Atividade da disciplina **Programação para Internet II**

- **Aluno:** Mateus de Araujo
- **Professor:** Jonathas Jivago

API REST em Python com FastAPI e PostgreSQL, com login por conta, e o **Varal de tarefas**, um frontend em React onde cada tarefa é um folheto pendurado e carimbado ao ser concluída.

## Acesse

| O quê | Endereço |
| --- | --- |
| Frontend | https://to-do-list-api-python.vercel.app |
| Swagger (testar as rotas) | https://todo-api-e3c428-todo-api.guaracloud.com/docs |
| ReDoc (ler a documentação) | https://todo-api-e3c428-todo-api.guaracloud.com/redoc |

![Varal de tarefas com folhetos coloridos presos por pregadores](docs/imagens/varal.png)

## Tecnologias

| Parte | Ferramentas |
| --- | --- |
| API | Python 3.14, FastAPI, Pydantic |
| Banco | PostgreSQL 18, SQLAlchemy assíncrono, Alembic |
| Segurança | JWT, senhas com Argon2, limite de tentativas de login |
| Frontend | React, TypeScript, Vite |
| Qualidade | pytest, testcontainers, Ruff, mypy, Vitest |
| Execução | uv, Docker Compose, Turborepo |
| Publicação | Guara Cloud (API e banco) e Vercel (frontend) |

## Como rodar com Docker

Requer apenas o Docker.

```powershell
Copy-Item .env.example .env
docker compose up -d --build --wait
```

Antes de subir, preencha `SECRET_KEY` no `.env` com um texto aleatório de pelo menos 32 caracteres. Para gerar:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

| O quê | Endereço local |
| --- | --- |
| Frontend | http://127.0.0.1:8080 |
| Swagger | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |

Para parar: `docker compose down` (os dados continuam salvos no volume).

## Como desenvolver

Requer Python 3.14, [uv](https://docs.astral.sh/uv/), Node 22 ou mais novo e Docker.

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

`VITE_API_URL` (em `app/frontend/.env`) aponta para a API, e a API precisa listar o endereço do frontend em `CORS_ORIGINS`.

## Usando a API

1. Crie a conta em `POST /usuarios/` com `nome`, `email` e `senha` (mínimo de 8 caracteres).
2. Entre em `POST /auth/token`: formulário com `username` (o e-mail) e `password`.
3. Envie o token no cabeçalho `Authorization: Bearer <token>`. No Swagger, use o botão **Authorize**.

O token vale por 30 minutos. Cada pessoa só vê as próprias tarefas.

### Rotas

| Método | Rota | O que faz | Sucesso |
| --- | --- | --- | --- |
| `POST` | `/usuarios/` | Cria a conta | 201 |
| `POST` | `/auth/token` | Entra e devolve o token | 200 |
| `GET` `PUT` `DELETE` | `/usuarios/me` | Vê, altera ou exclui a própria conta | 200 / 204 |
| `POST` | `/tarefas/` | Cria uma tarefa | 201 |
| `GET` | `/tarefas/` | Lista, filtra, ordena e pagina | 200 |
| `GET` | `/tarefas/{id}` | Consulta uma tarefa | 200 |
| `PUT` | `/tarefas/{id}` | Substitui a tarefa | 200 |
| `PATCH` | `/tarefas/{id}` | Altera só os campos enviados (`null` é ignorado) | 200 |
| `DELETE` | `/tarefas/{id}` | Exclui a tarefa | 204 |
| `GET` | `/healthz` e `/readyz` | A API está no ar e alcança o banco | 200 |

### Criar uma tarefa

```json
{
  "titulo": "Estudar FastAPI",
  "descricao": "Revisar criação de APIs REST",
  "tags": ["python", "fastapi"]
}
```

Os campos `id`, `concluida`, `data_criacao` e `data_atualizacao` são preenchidos pela aplicação.

### Filtros, ordenação e paginação

| Parâmetro | Exemplo | Observação |
| --- | --- | --- |
| `concluida` | `false` | Situação da tarefa |
| `tag` | `python` | Ignora maiúsculas |
| `titulo` | `fast` | Texto contido no título |
| `data_inicio` e `data_fim` | `2026-09-01` | Inclui os dois dias inteiros |
| `ordenar_por` | `titulo` | `id`, `titulo`, `data_criacao` ou `data_atualizacao` |
| `ordem` | `desc` | `asc` ou `desc` |
| `pagina` e `limite` | `2` e `10` | `limite` vai até 100 |

```text
GET /tarefas/?concluida=false&tag=python&ordenar_por=data_criacao&ordem=desc&pagina=1&limite=10
```

A resposta traz `pagina`, `limite`, `total` e a lista `tarefas`.

### Validações e erros

- `titulo` (1 a 120 caracteres) e `descricao` (1 a 500) têm os espaços das pontas removidos.
- `tags`: até 10, cada uma com 1 a 30 caracteres; repetidas são removidas.

| Código | Quando acontece |
| --- | --- |
| 400 | `ordem`, `ordenar_por` ou período inválidos |
| 401 | Sem token, token vencido ou senha errada |
| 404 | A tarefa não existe ou é de outra pessoa |
| 409 | E-mail já cadastrado |
| 422 | Corpo ou parâmetro inválido ou desconhecido |
| 429 | 5 senhas erradas em 5 minutos |

## Organização

```text
├── compose.yaml              banco, API e web
├── postman_collection.json   requisições prontas
├── app/backend/              FastAPI em camadas
└── app/frontend/             React (Varal de tarefas)
```

As camadas e as regras entre elas estão em [ARCHITECTURE.md](ARCHITECTURE.md).

## Testes e qualidade

Da raiz, `npm test` roda backend e frontend. Só o backend, em `app/backend`:

```powershell
uv run task test    # lint, tipos, testes e cobertura
uv run task format  # corrige o que for possível e formata
```

Os testes sobem um PostgreSQL descartável com testcontainers, então o Docker precisa estar aberto.

## Banco de dados

Usuários, tarefas e tags ficam no PostgreSQL; tarefas e tags têm relacionamento N:N. Depois de alterar os models, em `app/backend`:

```powershell
uv run alembic revision --autogenerate -m "descrição"
uv run alembic upgrade head
```

## Publicação

A API e o banco ficam no Guara Cloud, que publica a cada atualização da `main` usando `app/backend/Dockerfile`. O frontend fica na Vercel, configurado pelo `vercel.json`, com o endereço da API em `app/frontend/.env.production`.
