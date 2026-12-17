FROM python:3.14-slim

COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /bin/uv

WORKDIR /app

# Dependências antes do código, para aproveitar o cache de camadas.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

COPY . .

ENV PATH="/app/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1

RUN useradd --system --no-create-home api
USER api

EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]
