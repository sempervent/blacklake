#!/bin/bash
# Integration test script for Blacklake
# This script starts the required services and runs integration tests

set -e

echo "🚀 Starting Blacklake Integration Tests"

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ docker-compose is required but not installed"
    exit 1
fi

# Check if blacklake is installed
if ! command -v blacklake &> /dev/null; then
    echo "❌ blacklake is required but not installed. Run: pip install -e ."
    exit 1
fi

echo "📦 Starting services with docker-compose..."
docker-compose up -d

echo "⏳ Waiting for services to be ready..."
# Wait for PostgreSQL
timeout 30 bash -c 'until docker-compose exec -T postgres pg_isready -U blacklake -d blacklake; do sleep 2; done'
echo "✅ PostgreSQL is ready"

# Wait for Solr
timeout 30 bash -c 'until curl -f http://localhost:8983/solr/blacklake/admin/ping; do sleep 2; done'
echo "✅ Solr is ready"

# Wait for MinIO
timeout 30 bash -c 'until curl -f http://localhost:9000/minio/health/live; do sleep 2; done'
echo "✅ MinIO is ready"

echo "🧪 Running integration tests..."

# Set environment variables for integration tests
export DATABASE_URL="postgresql://blacklake:blacklake@localhost:5432/blacklake"
export SOLR_URL="http://localhost:8983/solr/blacklake"
export S3_ENDPOINT="http://localhost:9000"
export S3_BUCKET="blacklake-test"
export S3_ACCESS_KEY="minioadmin"
export S3_SECRET_KEY="minioadmin"

# Run integration tests
pytest tests/integration/ -v --timeout=300

echo "✅ Integration tests completed successfully"

echo "🧹 Cleaning up services..."
docker-compose down -v

echo "🎉 All integration tests passed!"
