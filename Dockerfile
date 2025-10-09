FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY pyproject.toml .
COPY src/ src/
COPY alembic/ alembic/
COPY alembic.ini .
COPY .bl/ .bl/

# Install Python dependencies
RUN pip install --no-cache-dir -e ".[server]"

# Expose port
EXPOSE 8000

# Default command
CMD ["uvicorn", "blacklake.server.app:app", "--host", "0.0.0.0", "--port", "8000"]
