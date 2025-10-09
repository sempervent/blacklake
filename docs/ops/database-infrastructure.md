# Blacklake Database Infrastructure

Complete production-ready database infrastructure with high availability, connection pooling, backups, and monitoring.

## Overview

Blacklake includes a comprehensive database infrastructure designed for production workloads:

- **🔄 High Availability**: Patroni cluster with automatic failover
- **🏊 Connection Pooling**: PgBouncer for optimal performance
- **💾 Reliable Backups**: pgBackRest with S3 integration and Blacklake metadata
- **📊 Monitoring**: Prometheus metrics and Grafana dashboards
- **🔍 Health Checks**: Application-level health monitoring

## Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        APP[Blacklake App]
        PGB[PgBouncer Pooler]
    end

    subgraph "Load Balancer"
        HA[HAProxy VIP]
    end

    subgraph "PostgreSQL HA Cluster"
        PG0[Patroni PG0<br/>Primary]
        PG1[Patroni PG1<br/>Replica]
    end

    subgraph "Coordination"
        ETCD[etcd DCS]
    end

    subgraph "Backup System"
        PBR[pgBackRest]
        S3[S3/MinIO Storage]
    end

    subgraph "Monitoring"
        PROM[Prometheus]
        GRAF[Grafana]
        EXP[Exporters]
    end

    APP --> PGB
    PGB --> HA
    HA --> PG0
    HA --> PG1
    PG0 --> PG1
    PG0 --> ETCD
    PG1 --> ETCD
    PG0 --> PBR
    PBR --> S3
    PG0 --> EXP
    PGB --> EXP
    EXP --> PROM
    PROM --> GRAF
```

## Quick Start

### 1. Start Database Infrastructure
```bash
# Start the complete database stack
docker compose -f infra/docker-compose.db.yml up -d

# Check cluster health
curl http://localhost:8008/health  # Patroni PG0
curl http://localhost:8009/health  # Patroni PG1
```

### 2. Test Infrastructure
```bash
# Run comprehensive tests
./scripts/test-db-infrastructure.sh
```

### 3. Start Monitoring (Optional)
```bash
# Start monitoring stack
docker compose -f infra/docker-compose.monitoring.yml up -d

# Access Grafana
open http://localhost:3000  # admin/admin
```

## Components

### High Availability (Patroni)
- **Automatic Failover**: Detects failures and promotes replica
- **Synchronous Replication**: Data consistency with `synchronous_mode: true`
- **Configuration Management**: Centralized via etcd
- **Health Monitoring**: REST API endpoints for cluster status

**Configuration**: `infra/patroni/patroni-pg0.yml`, `infra/patroni/patroni-pg1.yml`

### Connection Pooling (PgBouncer)
- **Transaction Pooling**: Optimal for high-throughput workloads
- **Connection Management**: Reduces PostgreSQL connection overhead
- **Authentication**: Secure user lookup with SCRAM-SHA-256
- **Performance Tuning**: Configurable pool sizes and timeouts

**Configuration**: `infra/pgbouncer/pgbouncer.ini`

### Load Balancing (HAProxy)
- **Virtual IP**: Stable endpoint for applications
- **Health Checks**: Monitors Patroni REST API
- **Failover**: Automatic routing to healthy primary
- **Statistics**: Real-time connection and performance metrics

**Configuration**: `infra/haproxy/haproxy.cfg`

### Backups (pgBackRest)
- **Full Backups**: Weekly with 4-week retention
- **Differential Backups**: Daily with 2-week retention
- **WAL Archiving**: Continuous for point-in-time recovery
- **S3 Integration**: Compressed backups to S3-compatible storage
- **Blacklake Integration**: Backup metadata registered in Blacklake

**Configuration**: `infra/pgbackrest/pgbackrest.conf`

### Monitoring
- **PostgreSQL Metrics**: Connection, performance, and replication metrics
- **PgBouncer Metrics**: Pool utilization and query performance
- **System Metrics**: CPU, memory, and disk usage
- **Health Checks**: Application-level database and HA monitoring

**Configuration**: `monitoring/prometheus.yml`, `monitoring/grafana/`

## Application Integration

### Database Connection
```python
# PgBouncer connection with transaction pooling
DATABASE_URL = "postgresql+psycopg://app_user:password@pgbouncer:6432/blacklake?prepare_threshold=0"

# SQLAlchemy engine configuration
engine = create_engine(
    DATABASE_URL,
    poolclass=NullPool,  # PgBouncer handles pooling
    connect_args={
        "options": "-c statement_timeout=30000 -c idle_in_transaction_session_timeout=30000"
    }
)
```

### Health Endpoints
```python
# Database health check
@app.get("/health/db")
async def health_database():
    return {"status": "healthy", "database": "connected"}

# HA cluster health check
@app.get("/health/ha")
async def health_ha():
    return {"status": "healthy", "ha": "cluster_healthy"}
```

## Operations

### Starting Services
```bash
# Start database infrastructure
docker compose -f infra/docker-compose.db.yml up -d

# Start monitoring stack
docker compose -f infra/docker-compose.monitoring.yml up -d
```

### Checking Status
```bash
# Check Patroni cluster
curl http://localhost:8008/cluster

# Check PgBouncer pools
psql -h localhost -p 6432 -U pgbouncer_admin -d pgbouncer -c "SHOW POOLS;"

# Check HAProxy stats
curl http://localhost:8404/stats
```

### Manual Failover
```bash
# Trigger switchover (planned)
curl -X POST http://localhost:8008/switchover

# Force failover (emergency)
curl -X POST http://localhost:8009/failover
```

### Backup Operations
```bash
# Create full backup
docker exec blacklake-pgbackrest /scripts/backup.sh

# Check backup status
docker exec blacklake-pgbackrest pgbackrest --stanza=blacklake info

# Restore from backup
docker exec blacklake-pgbackrest pgbackrest --stanza=blacklake restore
```

## Monitoring

### Metrics Endpoints
- **PostgreSQL**: `http://localhost:9187/metrics`
- **PgBouncer**: `http://localhost:9128/metrics`
- **HAProxy**: `http://localhost:8404/stats`
- **Prometheus**: `http://localhost:9090`
- **Grafana**: `http://localhost:3000`

### Key Metrics
- **Database Connections**: Active connections and limits
- **Query Performance**: Query duration and throughput
- **Replication Lag**: Replica synchronization
- **Pool Utilization**: PgBouncer connection usage
- **System Resources**: CPU, memory, and disk usage

### Health Checks
- **Application**: `GET /health/db` - Database connectivity
- **HA Cluster**: `GET /health/ha` - Patroni cluster health
- **Patroni**: `GET /health` - Individual node health
- **PgBouncer**: Connection test to port 6432

## Security

### Authentication
- **SCRAM-SHA-256**: Strong password authentication
- **Role-based Access**: Separate roles for application, admin, and monitoring
- **TLS Encryption**: SSL/TLS for all connections
- **Network Isolation**: Separate database network

### Access Control
- **PgBouncer Users**: `pgbouncer_auth`, `pgbouncer_admin`
- **Application User**: `app_user` with limited privileges
- **Monitoring User**: `exporter` for metrics collection
- **Admin Users**: `postgres` for administration

## Performance Tuning

### PostgreSQL Settings
```sql
-- Memory settings
shared_buffers = 1GB
work_mem = 64MB
maintenance_work_mem = 256MB

-- Connection settings
max_connections = 200
shared_preload_libraries = 'pg_stat_statements'

-- Logging settings
log_min_duration_statement = 1000
log_checkpoints = on
log_connections = on
```

### PgBouncer Settings
```ini
# Pool configuration
default_pool_size = 50
min_pool_size = 5
reserve_pool_size = 20

# Timeout settings
server_idle_timeout = 60
query_timeout = 0
client_idle_timeout = 0
```

## Troubleshooting

### Common Issues

#### 1. Connection Exhaustion
**Symptoms**: "too many connections" errors
**Resolution**:
```bash
# Check connection usage
psql -h localhost -p 6432 -U pgbouncer_admin -d pgbouncer -c "SHOW POOLS;"

# Increase pool size
psql -h localhost -p 6432 -U pgbouncer_admin -d pgbouncer -c "ALTER DATABASE blacklake SET pool_size = 100;"
```

#### 2. Replication Lag
**Symptoms**: Replica falling behind
**Resolution**:
```bash
# Check replication status
curl http://localhost:8009/replica

# Check WAL generation
docker exec blacklake-patroni-pg0 psql -U postgres -c "SELECT pg_current_wal_lsn();"
```

#### 3. Backup Failures
**Symptoms**: pgBackRest backup failures
**Resolution**:
```bash
# Check pgBackRest status
docker exec blacklake-pgbackrest pgbackrest --stanza=blacklake check

# Test S3 connectivity
docker exec blacklake-pgbackrest aws s3 ls s3://blacklake-backups/
```

### Debugging Commands
```bash
# Check Patroni logs
docker logs blacklake-patroni-pg0
docker logs blacklake-patroni-pg1

# Check PgBouncer logs
docker logs blacklake-pgbouncer

# Check HAProxy logs
docker logs blacklake-haproxy

# Check pgBackRest logs
docker exec blacklake-pgbackrest tail -f /var/log/pgbackrest/blacklake-backup.log
```

## Documentation

### Detailed Guides
- **[PostgreSQL HA](postgres-ha.md)** - Patroni cluster setup and operations
- **[Connection Pooling](pooling.md)** - PgBouncer configuration and tuning
- **[Backups](backups.md)** - pgBackRest setup and restore procedures
- **[Observability](observability.md)** - Monitoring and alerting setup

### API Reference
- **[Server API](../server/api.md)** - FastAPI endpoints and health checks
- **[CLI Reference](../cli/index.md)** - Command-line interface

## Next Steps

1. **Production Deployment**: Review security settings and network configuration
2. **Monitoring Setup**: Configure alerting and dashboards
3. **Backup Testing**: Verify backup and restore procedures
4. **Load Testing**: Test performance under load
5. **Documentation**: Update runbooks and procedures

## Support

For issues and questions:
- **Documentation**: [https://sempervent.github.io/blacklake](https://sempervent.github.io/blacklake)
- **Issues**: [GitHub Issues](https://github.com/sempervent/blacklake/issues)
- **Community**: [GitHub Discussions](https://github.com/sempervent/blacklake/discussions)
