# Arquitetura

Segue a organização do projeto Guia do Turista Inteligente IV.

```text
app/
├── backend/
│   ├── app/
│   │   ├── main.py          aplicação, lifespan, CORS e erros
│   │   ├── dependencies.py  composição: sessão → repository → service
│   │   ├── core/            configuração, banco, segurança, exceções
│   │   ├── models/          tabelas
│   │   ├── schemas/         contratos HTTP
│   │   ├── repositories/    consultas
│   │   ├── services/        regras e transações
│   │   └── routers/         endpoints
│   ├── migrations/
│   └── tests/
└── frontend/
    └── src/
        ├── components/      telas e peças
        ├── hooks/           estado e efeitos
        ├── services/        chamadas à API
        ├── types/           contratos
        └── styles/
```

## Dependências entre módulos

| Módulo | Pode importar |
| --- | --- |
| `routers` | `dependencies`, `schemas` |
| `dependencies` | todos, exceto `routers` |
| `services` | `repositories`, `models`, `schemas`, `core` |
| `repositories` | `models` |
| `models` | nenhum módulo da aplicação |
| `schemas` | só `schemas` |
| `core` | só `core` |

A transação é do serviço: o repository só consulta e faz `flush`.

## Sessão

A engine nasce no `lifespan` e é encerrada no desligamento. Os testes substituem apenas `get_session_factory`.

## Execução

No Compose há três serviços: `banco`, `api` e `web` (nginx, que repassa `/api` à API). Em produção, a API e o PostgreSQL ficam no Guara Cloud.

## Diferenças para a referência

- As rotas não têm o prefixo `/api/v1`, para manter o contrato da atividade.
- O frontend usa Vite puro, não Vite+.
- Não há Husky, commitlint nem fábricas de teste.
