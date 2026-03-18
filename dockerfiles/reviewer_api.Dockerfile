FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.6.10 /uv /bin/
ENV UV_LINK_MODE=copy

WORKDIR /app

COPY pyproject.toml uv.lock run.py ./
COPY reviewer_api ./reviewer_api

RUN uv sync --frozen
ENV PATH="/app/.venv/bin:$PATH"
