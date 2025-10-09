#!/bin/bash
set -euo pipefail

echo "Testing Blacklake Database Infrastructure..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    local status=$1
    local message=$2
    if [ "$status" = "OK" ]; then
        echo -e "${GREEN}✓${NC} $message"
    elif [ "$status" = "WARN" ]; then
        echo -e "${YELLOW}⚠${NC} $message"
    else
        echo -e "${RED}✗${NC} $message"
    fi
}

# Check if Docker is running
if ! docker info >/dev/null 2>&1; then
    print_status "ERROR" "Docker is not running"
    exit 1
fi

# Start database infrastructure
echo "Starting database infrastructure..."
docker compose -f infra/docker-compose.db.yml up -d

# Wait for services to be ready
echo "Waiting for services to start..."
timeout 300 bash -c 'until docker compose -f infra/docker-compose.db.yml ps | grep -q "healthy"; do sleep 5; done'

# Test etcd
echo "Testing etcd..."
if curl -f http://localhost:2379/health >/dev/null 2>&1; then
    print_status "OK" "etcd is healthy"
else
    print_status "ERROR" "etcd health check failed"
fi

# Test Patroni nodes
echo "Testing Patroni nodes..."
if curl -f http://localhost:8008/health >/dev/null 2>&1; then
    print_status "OK" "Patroni PG0 is healthy"
else
    print_status "ERROR" "Patroni PG0 health check failed"
fi

if curl -f http://localhost:8009/health >/dev/null 2>&1; then
    print_status "OK" "Patroni PG1 is healthy"
else
    print_status "ERROR" "Patroni PG1 health check failed"
fi

# Test HAProxy
echo "Testing HAProxy..."
if curl -f http://localhost:8404/stats >/dev/null 2>&1; then
    print_status "OK" "HAProxy is healthy"
else
    print_status "ERROR" "HAProxy health check failed"
fi

# Test PgBouncer
echo "Testing PgBouncer..."
if docker exec blacklake-pgbouncer psql -h localhost -p 6432 -U app_user -d blacklake -c "SELECT 1;" >/dev/null 2>&1; then
    print_status "OK" "PgBouncer connection successful"
else
    print_status "ERROR" "PgBouncer connection failed"
fi

# Test PostgreSQL direct connection
echo "Testing PostgreSQL direct connection..."
if docker exec blacklake-patroni-pg0 psql -U app_user -d blacklake -c "SELECT 1;" >/dev/null 2>&1; then
    print_status "OK" "PostgreSQL direct connection successful"
else
    print_status "ERROR" "PostgreSQL direct connection failed"
fi

# Test metrics endpoints
echo "Testing metrics endpoints..."
if curl -f http://localhost:9187/metrics >/dev/null 2>&1; then
    print_status "OK" "PostgreSQL metrics available"
else
    print_status "WARN" "PostgreSQL metrics not available"
fi

if curl -f http://localhost:9128/metrics >/dev/null 2>&1; then
    print_status "OK" "PgBouncer metrics available"
else
    print_status "WARN" "PgBouncer metrics not available"
fi

# Test MinIO
echo "Testing MinIO..."
if curl -f http://localhost:9000/minio/health/live >/dev/null 2>&1; then
    print_status "OK" "MinIO is healthy"
else
    print_status "ERROR" "MinIO health check failed"
fi

# Test pgBackRest
echo "Testing pgBackRest..."
if docker exec blacklake-pgbackrest pgbackrest --stanza=blacklake --log-level-console=info stanza-create >/dev/null 2>&1; then
    print_status "OK" "pgBackRest stanza created"
else
    print_status "WARN" "pgBackRest stanza creation failed (may already exist)"
fi

# Test application health endpoints
echo "Testing application health endpoints..."
export DATABASE_URL="postgresql+psycopg://app_user:app123@localhost:6432/blacklake?prepare_threshold=0"

# Start FastAPI server in background
python -m blacklake.server.app &
SERVER_PID=$!

# Wait for server to start
sleep 10

# Test health endpoints
if curl -f http://localhost:8000/health/db >/dev/null 2>&1; then
    print_status "OK" "Database health endpoint working"
else
    print_status "ERROR" "Database health endpoint failed"
fi

if curl -f http://localhost:8000/health/ha >/dev/null 2>&1; then
    print_status "OK" "HA health endpoint working"
else
    print_status "WARN" "HA health endpoint failed"
fi

# Stop server
kill $SERVER_PID 2>/dev/null || true

# Test failover
echo "Testing Patroni failover..."
echo "Triggering switchover..."
curl -X POST http://localhost:8008/switchover >/dev/null 2>&1

# Wait for switchover
sleep 30

# Check if failover worked
if curl -f http://localhost:8008/health >/dev/null 2>&1; then
    print_status "OK" "Failover test completed"
else
    print_status "WARN" "Failover test had issues"
fi

echo ""
echo "Database infrastructure test completed!"
echo ""
echo "Services running:"
echo "- etcd: http://localhost:2379"
echo "- Patroni PG0: http://localhost:8008"
echo "- Patroni PG1: http://localhost:8009"
echo "- HAProxy: http://localhost:8404"
echo "- PgBouncer: localhost:6432"
echo "- MinIO: http://localhost:9000"
echo "- PostgreSQL metrics: http://localhost:9187"
echo "- PgBouncer metrics: http://localhost:9128"
echo ""
echo "To stop services:"
echo "docker compose -f infra/docker-compose.db.yml down -v"
