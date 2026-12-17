#!/bin/sh
set -e

alembic upgrade head

# exec: a API vira o processo 1 e recebe o sinal de parada.
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
