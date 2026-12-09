FROM python:3.13-slim

RUN pip install --no-cache-dir uv

WORKDIR /app

COPY pyproject.toml uv.lock ./
COPY backend/pyproject.toml ./backend/
COPY frontend/pyproject.toml ./frontend/


RUN uv sync --frozen --no-dev --no-install-workspace --package backend

COPY backend ./backend

ENV PYTHONPATH=/app/backend/src

EXPOSE 8000

CMD ["uv", "run", "--no-sync", "uvicorn", "backend.api:app", "--host", "0.0.0.0", "--port", "8000"]