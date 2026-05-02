FROM python:3.13-alpine AS final

WORKDIR /app

COPY --from=docker.io/astral/uv:latest /uv /uvx /bin/
COPY uv.lock pyproject.toml ./

RUN uv sync --no-dev --no-cache --frozen

COPY anydive /app/anydive/

ENTRYPOINT [ "/app/.venv/bin/uvicorn", "anydive.main:app", "--host=0.0.0.0", "--port=8000" ]
