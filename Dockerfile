FROM python:3.12-slim-bookworm
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvbin/uv

WORKDIR /workspace
COPY pyproject.toml uv.lock* ./
RUN /uvbin/uv sync --no-cache

COPY app/ ./app/
ENV PATH="/workspace/.venv/bin:$PATH"

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
