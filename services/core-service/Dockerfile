
FROM python:3.11-slim

WORKDIR /app

RUN groupadd --system appuser && useradd --system --gid appuser --home-dir /app --shell /usr/sbin/nologin appuser

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV POETRY_VIRTUALENVS_CREATE=false

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        curl \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

# Instala o Poetry
RUN pip install --no-cache-dir poetry

# Não cria ambiente virtual dentro do container
RUN poetry config virtualenvs.create false

# Copia somente os arquivos de dependências
COPY pyproject.toml poetry.lock ./

# Instala as dependências travadas no poetry.lock
RUN poetry install --no-interaction --no-ansi --no-root

# Copia somente os arquivos necessários da aplicação
COPY --chown=appuser:appuser app/ ./app/
COPY --chown=appuser:appuser alembic/ ./alembic/
COPY --chown=appuser:appuser tests/ ./tests/
COPY --chown=appuser:appuser alembic.ini ./

RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

CMD ["poetry", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
