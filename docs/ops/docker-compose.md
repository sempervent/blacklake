# Docker Compose

Complete local development environment with all services.

## Quick Start

```bash
# Clone repository
git clone https://github.com/sempervent/blacklake.git
cd blacklake

# Start all services
docker-compose up -d

# Check service status
docker-compose ps
```

## Services

### MinIO (S3-Compatible Storage)

```yaml
minio:
  image: minio/minio:latest
  ports:
    - "9000:9000"
    - "9001:9001"
  environment:
    MINIO_ROOT_USER: minioadmin
    MINIO_ROOT_PASSWORD: minioadmin
  command: server /data --console-address ":9001"
  volumes:
    - minio_data:/data
  healthcheck:
    test: ["CMD", "curl", "-f", "http://localhost:9000/minio/health/live"]
    interval: 30s
    timeout: 20s
    retries: 3
```

### PostgreSQL Database

```yaml
postgres:
  image: postgres:15
  ports:
    - "5432:5432"
  environment:
    POSTGRES_DB: blacklake
    POSTGRES_USER: blacklake
    POSTGRES_PASSWORD: blacklake
  volumes:
    - postgres_data:/var/lib/postgresql/data
    - ./init.sql:/docker-entrypoint-initdb.d/init.sql
  healthcheck:
    test: ["CMD-SHELL", "pg_isready -U blacklake -d blacklake"]
    interval: 10s
    timeout: 5s
    retries: 5
```

### Solr Search

```yaml
solr:
  image: solr:9
  ports:
    - "8983:8983"
  environment:
    SOLR_HEAP: 1g
  volumes:
    - solr_data:/var/solr
    - ./solr-config:/opt/solr/server/solr/configsets/blacklake
  command:
    - solr-foreground
    - -Dsolr.lock.type=none
  healthcheck:
    test: ["CMD", "curl", "-f", "http://localhost:8983/solr/admin/ping"]
    interval: 30s
    timeout: 10s
    retries: 3
```

### Blacklake API Server

```yaml
api:
  build: .
  ports:
    - "8000:8000"
  environment:
    DATABASE_URL: postgresql://blacklake:blacklake@postgres:5432/blacklake
    SOLR_URL: http://solr:8983/solr/blacklake
    S3_ENDPOINT: http://minio:9000
    S3_BUCKET: blacklake-data
    S3_ACCESS_KEY: minioadmin
    S3_SECRET_KEY: minioadmin
  depends_on:
    postgres:
      condition: service_healthy
    solr:
      condition: service_healthy
    minio:
      condition: service_healthy
  volumes:
    - ./src:/app/src
  command: uvicorn blacklake.server.app:app --host 0.0.0.0 --port 8000 --reload
```

## Complete docker-compose.yml

```yaml
version: '3.8'

services:
  minio:
    image: minio/minio:latest
    ports:
      - "9000:9000"
      - "9001:9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    command: server /data --console-address ":9001"
    volumes:
      - minio_data:/data
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9000/minio/health/live"]
      interval: 30s
      timeout: 20s
      retries: 3

  postgres:
    image: postgres:15
    ports:
      - "5432:5432"
    environment:
      POSTGRES_DB: blacklake
      POSTGRES_USER: blacklake
      POSTGRES_PASSWORD: blacklake
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U blacklake -d blacklake"]
      interval: 10s
      timeout: 5s
      retries: 5

  solr:
    image: solr:9
    ports:
      - "8983:8983"
    environment:
      SOLR_HEAP: 1g
    volumes:
      - solr_data:/var/solr
      - ./solr-config:/opt/solr/server/solr/configsets/blacklake
    command:
      - solr-foreground
      - -Dsolr.lock.type=none
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8983/solr/admin/ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://blacklake:blacklake@postgres:5432/blacklake
      SOLR_URL: http://solr:8983/solr/blacklake
      S3_ENDPOINT: http://minio:9000
      S3_BUCKET: blacklake-data
      S3_ACCESS_KEY: minioadmin
      S3_SECRET_KEY: minioadmin
    depends_on:
      postgres:
        condition: service_healthy
      solr:
        condition: service_healthy
      minio:
        condition: service_healthy
    volumes:
      - ./src:/app/src
    command: uvicorn blacklake.server.app:app --host 0.0.0.0 --port 8000 --reload

volumes:
  minio_data:
  postgres_data:
  solr_data:
```

## Environment Configuration

### .env File

```bash
# Database
POSTGRES_DB=blacklake
POSTGRES_USER=blacklake
POSTGRES_PASSWORD=blacklake

# MinIO
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin

# Solr
SOLR_HEAP=1g

# Blacklake
DATABASE_URL=postgresql://blacklake:blacklake@postgres:5432/blacklake
SOLR_URL=http://solr:8983/solr/blacklake
S3_ENDPOINT=http://minio:9000
S3_BUCKET=blacklake-data
S3_ACCESS_KEY=minioadmin
S3_SECRET_KEY=minioadmin
```

### Production Environment

```bash
# Production .env
POSTGRES_DB=blacklake_prod
POSTGRES_USER=blacklake_prod
POSTGRES_PASSWORD=secure_password

MINIO_ROOT_USER=admin
MINIO_ROOT_PASSWORD=secure_password

SOLR_HEAP=4g

DATABASE_URL=postgresql://blacklake_prod:secure_password@postgres:5432/blacklake_prod
SOLR_URL=http://solr:8983/solr/blacklake_prod
S3_ENDPOINT=https://s3.amazonaws.com
S3_BUCKET=company-data-lake
S3_ACCESS_KEY=${AWS_ACCESS_KEY_ID}
S3_SECRET_KEY=${AWS_SECRET_ACCESS_KEY}
```

## Service URLs

| Service | URL | Credentials |
|---------|-----|-------------|
| **MinIO Console** | http://localhost:9001 | minioadmin / minioadmin |
| **PostgreSQL** | localhost:5432 | blacklake / blacklake |
| **Solr Admin** | http://localhost:8983/solr | - |
| **Blacklake API** | http://localhost:8000 | - |
| **API Docs** | http://localhost:8000/docs | - |

## Initialization

### Database Setup

```sql
-- init.sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create database if not exists
SELECT 'CREATE DATABASE blacklake'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'blacklake')\gexec
```

### Solr Core Setup

```bash
# Create Solr core
docker-compose exec solr solr create -c blacklake -d /opt/solr/server/solr/configsets/blacklake

# Upload schema
curl -X POST -H 'Content-type:application/json' \
  --data-binary @SOLR_SCHEMA.json \
  http://localhost:8983/solr/blacklake/schema
```

### MinIO Bucket Setup

```bash
# Create bucket
docker-compose exec minio mc mb /data/blacklake-data

# Set bucket policy
docker-compose exec minio mc policy set public /data/blacklake-data
```

## Development

### Start Services

```bash
# Start all services
docker-compose up -d

# Start with logs
docker-compose up

# Start specific service
docker-compose up postgres solr
```

### Stop Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Stop specific service
docker-compose stop postgres
```

### View Logs

```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs postgres
docker-compose logs solr
docker-compose logs minio
docker-compose logs api

# Follow logs
docker-compose logs -f api
```

## Health Checks

### Service Status

```bash
# Check all services
docker-compose ps

# Expected output
NAME                IMAGE               STATUS
blacklake-api-1     blacklake:latest    Up (healthy)
blacklake-minio-1   minio/minio:latest  Up (healthy)
blacklake-postgres-1 postgres:15        Up (healthy)
blacklake-solr-1    solr:9             Up (healthy)
```

### Manual Health Checks

```bash
# MinIO health
curl -I http://localhost:9000/minio/health/live

# PostgreSQL health
docker-compose exec postgres pg_isready -U blacklake -d blacklake

# Solr health
curl -I http://localhost:8983/solr/blacklake/admin/ping

# API health
curl -I http://localhost:8000/health
```

## Troubleshooting

### Common Issues

**Services Not Starting**
```bash
# Check logs
docker-compose logs

# Restart services
docker-compose restart

# Rebuild containers
docker-compose up --build
```

**Database Connection Issues**
```bash
# Check PostgreSQL logs
docker-compose logs postgres

# Test connection
docker-compose exec postgres psql -U blacklake -d blacklake -c "SELECT 1;"
```

**Solr Connection Issues**
```bash
# Check Solr logs
docker-compose logs solr

# Test Solr
curl http://localhost:8983/solr/blacklake/admin/ping
```

**MinIO Connection Issues**
```bash
# Check MinIO logs
docker-compose logs minio

# Test MinIO
curl http://localhost:9000/minio/health/live
```

### Port Conflicts

```bash
# Check port usage
netstat -tlnp | grep -E ':(5432|8000|8983|9000|9001)'

# Change ports in docker-compose.yml
ports:
  - "5433:5432"  # PostgreSQL
  - "8001:8000"  # API
  - "8984:8983"  # Solr
  - "9002:9000"  # MinIO
  - "9003:9001"  # MinIO Console
```

### Volume Issues

```bash
# List volumes
docker volume ls

# Remove volumes
docker volume rm blacklake_minio_data blacklake_postgres_data blacklake_solr_data

# Recreate volumes
docker-compose up -d
```

## Production Deployment

### Docker Swarm

```yaml
# docker-stack.yml
version: '3.8'

services:
  minio:
    image: minio/minio:latest
    deploy:
      replicas: 1
      placement:
        constraints:
          - node.role == manager
    environment:
      MINIO_ROOT_USER: ${MINIO_ROOT_USER}
      MINIO_ROOT_PASSWORD: ${MINIO_ROOT_PASSWORD}
    command: server /data --console-address ":9001"
    volumes:
      - minio_data:/data

  postgres:
    image: postgres:15
    deploy:
      replicas: 1
      placement:
        constraints:
          - node.role == manager
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data

  solr:
    image: solr:9
    deploy:
      replicas: 1
      placement:
        constraints:
          - node.role == manager
    environment:
      SOLR_HEAP: 4g
    volumes:
      - solr_data:/var/solr

  api:
    image: sempervent/blacklake:latest
    deploy:
      replicas: 3
      placement:
        constraints:
          - node.role == worker
    environment:
      DATABASE_URL: ${DATABASE_URL}
      SOLR_URL: ${SOLR_URL}
      S3_ENDPOINT: ${S3_ENDPOINT}
      S3_BUCKET: ${S3_BUCKET}
      S3_ACCESS_KEY: ${S3_ACCESS_KEY}
      S3_SECRET_KEY: ${S3_SECRET_KEY}

volumes:
  minio_data:
  postgres_data:
  solr_data:
```

### Kubernetes

```yaml
# k8s-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: blacklake-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: blacklake-api
  template:
    metadata:
      labels:
        app: blacklake-api
    spec:
      containers:
      - name: api
        image: sempervent/blacklake:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: blacklake-secrets
              key: database-url
        - name: SOLR_URL
          valueFrom:
            configMapKeyRef:
              name: blacklake-config
              key: solr-url
        - name: S3_ENDPOINT
          valueFrom:
            configMapKeyRef:
              name: blacklake-config
              key: s3-endpoint
```

## Next Steps

- **[Security](security.md)** - Production security guidelines
- **[Observability](observability.md)** - Monitoring and logging
- **[Server API](../server/api.md)** - API documentation
