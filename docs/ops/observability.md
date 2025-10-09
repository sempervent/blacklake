# Observability

Monitoring, logging, and observability for Blacklake deployments.

## Logging

### Log Configuration

```yaml
# .bl/config.yml
server:
  logging:
    level: "INFO"
    format: "json"
    file: "/var/log/blacklake/server.log"
    rotation:
      max_size: "100MB"
      max_files: 5
      compress: true
```

### Log Levels

| Level | Description | Usage |
|-------|-------------|-------|
| `DEBUG` | Detailed information | Development |
| `INFO` | General information | Production |
| `WARNING` | Warning messages | Production |
| `ERROR` | Error messages | Production |
| `CRITICAL` | Critical errors | Production |

### Structured Logging

```python
import logging
import json

logger = logging.getLogger(__name__)

# Structured log entry
logger.info("Object stored", extra={
    "object_id": "abc123...",
    "size": 1024000,
    "storage": "s3",
    "bucket": "blacklake-data"
})
```

## Metrics

### Application Metrics

```python
from prometheus_client import Counter, Histogram, Gauge

# Request metrics
REQUEST_COUNT = Counter('blacklake_requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('blacklake_request_duration_seconds', 'Request duration')

# Object metrics
OBJECTS_STORED = Counter('blacklake_objects_stored_total', 'Objects stored')
OBJECTS_RETRIEVED = Counter('blacklake_objects_retrieved_total', 'Objects retrieved')

# Search metrics
SEARCH_QUERIES = Counter('blacklake_search_queries_total', 'Search queries')
SEARCH_DURATION = Histogram('blacklake_search_duration_seconds', 'Search duration')
```

### System Metrics

```yaml
# System monitoring
monitoring:
  cpu:
    enabled: true
    threshold: 80  # percent
  memory:
    enabled: true
    threshold: 85  # percent
  disk:
    enabled: true
    threshold: 90  # percent
```

## Health Checks

### Application Health

```python
@app.get("/health")
async def health_check():
    """Application health check."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": __version__,
        "services": {
            "database": await check_database(),
            "solr": await check_solr(),
            "s3": await check_s3()
        }
    }
```

### Service Health Checks

```python
async def check_database():
    """Check database connectivity."""
    try:
        async with get_db() as db:
            await db.execute("SELECT 1")
        return "healthy"
    except Exception:
        return "unhealthy"

async def check_solr():
    """Check Solr connectivity."""
    try:
        response = await solr_client.ping()
        return "healthy" if response.status == 200 else "unhealthy"
    except Exception:
        return "unhealthy"

async def check_s3():
    """Check S3 connectivity."""
    try:
        await s3_client.head_bucket(Bucket="blacklake-data")
        return "healthy"
    except Exception:
        return "unhealthy"
```

## Monitoring Stack

### Prometheus + Grafana

```yaml
# docker-compose.yml
version: '3.8'
services:
  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana
```

### Prometheus Configuration

```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'blacklake-api'
    static_configs:
      - targets: ['api:8000']
    metrics_path: '/metrics'
    scrape_interval: 5s

  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres:5432']

  - job_name: 'solr'
    static_configs:
      - targets: ['solr:8983']
```

## Alerting

### Alert Rules

```yaml
# alerting.yml
groups:
  - name: blacklake
    rules:
      - alert: HighErrorRate
        expr: rate(blacklake_requests_total{status="error"}[5m]) > 0.1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High error rate detected"

      - alert: HighResponseTime
        expr: histogram_quantile(0.95, rate(blacklake_request_duration_seconds_bucket[5m])) > 1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High response time detected"

      - alert: DatabaseDown
        expr: up{job="postgres"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Database is down"
```

### Alert Channels

```yaml
# alertmanager.yml
route:
  group_by: ['alertname']
  group_wait: 10s
  group_interval: 10s
  repeat_interval: 1h
  receiver: 'web.hook'

receivers:
  - name: 'web.hook'
    webhook_configs:
      - url: 'http://localhost:5001/'
        send_resolved: true

  - name: 'slack'
    slack_configs:
      - api_url: 'https://hooks.slack.com/services/...'
        channel: '#alerts'
        title: 'Blacklake Alert'
        text: '{{ range .Alerts }}{{ .Annotations.summary }}{{ end }}'
```

## Tracing

### OpenTelemetry Integration

```python
from opentelemetry import trace
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

# Configure tracing
trace.set_tracer_provider(TracerProvider())
tracer = trace.get_tracer(__name__)

# Jaeger exporter
jaeger_exporter = JaegerExporter(
    agent_host_name="jaeger",
    agent_port=6831,
)

span_processor = BatchSpanProcessor(jaeger_exporter)
trace.get_tracer_provider().add_span_processor(span_processor)
```

### Distributed Tracing

```python
@app.post("/objects")
async def create_object(
    content: bytes,
    request: Request
):
    """Create object with tracing."""
    with tracer.start_as_current_span("create_object") as span:
        span.set_attribute("object.size", len(content))
        span.set_attribute("object.type", "blob")

        # Store object
        result = await store_object(content)

        span.set_attribute("object.id", result["id"])
        span.set_attribute("object.sha256", result["sha256"])

        return result
```

## Performance Monitoring

### Key Metrics

| Metric | Description | Threshold |
|--------|-------------|-----------|
| **Request Rate** | Requests per second | > 1000 RPS |
| **Response Time** | 95th percentile latency | < 500ms |
| **Error Rate** | Error percentage | < 1% |
| **Memory Usage** | Memory consumption | < 80% |
| **CPU Usage** | CPU utilization | < 70% |
| **Disk Usage** | Disk space usage | < 85% |

### Performance Dashboards

```json
{
  "dashboard": {
    "title": "Blacklake Performance",
    "panels": [
      {
        "title": "Request Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(blacklake_requests_total[5m])",
            "legendFormat": "Requests/sec"
          }
        ]
      },
      {
        "title": "Response Time",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(blacklake_request_duration_seconds_bucket[5m]))",
            "legendFormat": "95th percentile"
          }
        ]
      }
    ]
  }
}
```

## Log Analysis

### ELK Stack

```yaml
# docker-compose.yml
version: '3.8'
services:
  elasticsearch:
    image: elasticsearch:8.0.0
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
    ports:
      - "9200:9200"

  logstash:
    image: logstash:8.0.0
    volumes:
      - ./logstash.conf:/usr/share/logstash/pipeline/logstash.conf
    ports:
      - "5044:5044"

  kibana:
    image: kibana:8.0.0
    ports:
      - "5601:5601"
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
```

### Logstash Configuration

```ruby
# logstash.conf
input {
  beats {
    port => 5044
  }
}

filter {
  if [fields][service] == "blacklake" {
    grok {
      match => { "message" => "%{TIMESTAMP_ISO8601:timestamp} %{LOGLEVEL:level} %{GREEDYDATA:message}" }
    }

    date {
      match => [ "timestamp", "ISO8601" ]
    }
  }
}

output {
  elasticsearch {
    hosts => ["elasticsearch:9200"]
    index => "blacklake-%{+YYYY.MM.dd}"
  }
}
```

## Troubleshooting

### Common Issues

**High Memory Usage**
```bash
# Check memory usage
docker stats

# Check specific container
docker exec -it blacklake-api ps aux
```

**Slow Queries**
```sql
-- Check slow queries
SELECT query, mean_time, calls
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10;
```

**Search Performance**
```bash
# Check Solr performance
curl "http://localhost:8983/solr/blacklake/admin/mbeans?stats=true"
```

### Debug Mode

```bash
# Enable debug logging
export BLACKLAKE_LOG_LEVEL=DEBUG
blacklake server

# Check debug logs
tail -f /var/log/blacklake/server.log
```

## Next Steps

- **[Security](security.md)** - Security monitoring
- **[Docker Compose](docker-compose.md)** - Monitoring setup
- **[Architecture](../architecture/overview.md)** - System overview
