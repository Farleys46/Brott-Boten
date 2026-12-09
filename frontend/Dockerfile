FROM python:3.13-slim

RUN pip install --no-cache-dir uv

WORKDIR /app

COPY pyproject.toml uv.lock ./
COPY backend/pyproject.toml .backend/
COPY frontend/pyproject.toml ./frontend/

RUN uv sync --frozen --no-dev --no-install-workspace --package frontend

COPY frontend ./frontend
COPY frontend/.streamlit ./.streamlit

ENV PYTHONPATH=/app/frontend/src

EXPOSE 8501

CMD ["uv", "run", "--no-sync", "streamlit", "run", "frontend/src/frontend/app.py", "--server.address=0.0.0.0", "--server.port=8501"]