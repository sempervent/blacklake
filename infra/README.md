# Infrastructure Configuration

This directory contains configuration files for Blacklake's infrastructure components.

## Migration Notice

**⚠️ DEPRECATED**: The multi-file Docker Compose setup has been replaced with a unified profile-driven approach.

### Old Setup (Deprecated)
- `docker-compose.db.yml` - Database infrastructure
- `docker-compose.monitoring.yml` - Monitoring stack

### New Setup (Current)
- `../docker-compose.yml` - Unified profile-driven configuration
- Use `make up-core`, `make up-app`, etc. for service management

## Configuration Files

### Database Components
- `patroni/` - Patroni HA cluster configuration
  - `patroni-pg0.yml` - Primary node configuration
  - `patroni-pg1.yml` - Replica node configuration
  - `init.sql` - Database initialization script
- `pgbouncer/` - Connection pooling configuration
  - `pgbouncer.ini` - PgBouncer settings
  - `auth_query.sql` - Authentication query
- `haproxy/` - Load balancer configuration
  - `haproxy.cfg` - HAProxy settings
- `pgbackrest/` - Backup configuration
  - `pgbackrest.conf` - pgBackRest settings

### Backup Scripts
- `cron/` - Automated backup scripts
  - `backup.sh` - Full backup with Blacklake integration

## Usage

### Using the New Profile System

```bash
# Start database infrastructure
make up-core

# Start application
make up-app

# Start monitoring
make up-monitoring

# Start everything
make up-all
```

### Legacy Multi-File Usage (Deprecated)

```bash
# These commands are deprecated
docker compose -f infra/docker-compose.db.yml up -d
docker compose -f infra/docker-compose.monitoring.yml up -d
```

## Configuration Management

All configuration files are mounted as read-only volumes in the unified `docker-compose.yml`:

```yaml
volumes:
  - ./infra/patroni/patroni-pg0.yml:/config/patroni.yml:ro
  - ./infra/pgbouncer/pgbouncer.ini:/etc/pgbouncer/pgbouncer.ini:ro
  - ./infra/haproxy/haproxy.cfg:/usr/local/etc/haproxy/haproxy.cfg:ro
  - ./infra/pgbackrest/pgbackrest.conf:/etc/pgbackrest/pgbackrest.conf:ro
```

## Migration Guide

### From Multi-File to Profiles

1. **Stop old services**:
   ```bash
   docker compose -f infra/docker-compose.db.yml down
   docker compose -f infra/docker-compose.monitoring.yml down
   ```

2. **Copy environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Start new services**:
   ```bash
   make up-core
   make up-app
   make up-monitoring
   ```

### Data Migration

The new setup uses the same volume names, so existing data will be preserved:

- `pg0-data` - Primary PostgreSQL data
- `pg1-data` - Replica PostgreSQL data
- `minio-data` - MinIO object storage
- `solr-data` - Solr search data
- `prometheus-data` - Prometheus metrics
- `grafana-data` - Grafana dashboards

## Benefits of the New System

1. **Unified Configuration**: Single `docker-compose.yml` file
2. **Profile-Based**: Start only what you need
3. **Make Integration**: Simple commands with `make`
4. **Better Health Checks**: Comprehensive service monitoring
5. **Simplified Management**: One command for all operations

## Troubleshooting

### Configuration Issues
```bash
# Validate configuration
docker compose config

# Check service status
make ps

# View logs
make logs
```

### Legacy File Cleanup
```bash
# Remove old compose files (optional)
rm infra/docker-compose.db.yml
rm infra/docker-compose.monitoring.yml
```

## Next Steps

- **[Docker Compose Setup](../ops/docker-compose.md)** - Complete setup guide
- **[PostgreSQL HA](postgres-ha.md)** - Database high availability
- **[Connection Pooling](pooling.md)** - PgBouncer configuration
- **[Backups](backups.md)** - Backup and recovery
