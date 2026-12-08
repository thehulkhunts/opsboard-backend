
FROM python:3.14-slim

# Prevent Python from writing bytecode files.
ENV PYTHONDONTWRITEBYTECODE=1

# Send Python logs directly to container logs.
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Copy dependency definitions and locally downloaded wheels.
COPY requirements.txt .
COPY wheelhouse/ ./wheelhouse/

# Install dependencies without accessing the internet.
RUN pip install --no-cache-dir --no-index --find-links=./wheelhouse -r requirements.txt \
    && rm -rf ./wheelhouse

# Copy application code.
COPY app/ ./app/

# Copy Alembic configuration and migration scripts.
COPY alembic.ini .
COPY alembic/ ./alembic/

# Create a non-root user.
RUN useradd --create-home appuser \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
