FROM python:3.13-slim

RUN apt-get update -y && \
    apt-get install -y git nodejs npm && \
    rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:0.6.10 /uv /bin/
ENV UV_LINK_MODE=copy

RUN npm install -g @openai/codex@latest

WORKDIR /app

COPY pyproject.toml uv.lock run.py ./
COPY reviewer_api ./reviewer_api

RUN uv sync --frozen
ENV PATH="/app/.venv/bin:$PATH"

RUN git init
