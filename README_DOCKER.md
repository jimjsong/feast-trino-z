# Docker Development Environment for feast-trino

This directory contains a complete Docker Compose environment for developing and testing the feast-trino integration.

## Quick Start

### 1. Start the Environment

```bash
# Start all services
docker-compose up -d

# Check service status
docker-compose ps
```

### 2. Run Tests

```bash
# Run Trino connection tests
docker-compose exec feast-test python test_scripts/test_trino_connection.py

# Run feast-trino integration tests
docker-compose exec feast-test python test_scripts/test_feast_integration.py

# Run all project tests
docker-compose exec feast-test pytest tests/
```

### 3. Interactive Development

```bash
# Get a shell in the test container
docker-compose exec feast-test bash

# Or start a Python REPL
docker-compose exec feast-test python
```

## Services

### Trino Server
- **Image**: trinodb/trino:475
- **Port**: 8080
- **Catalogs**: memory, tpcds, tpch, postgresql
- **URL**: http://localhost:8080

### PostgreSQL Database
- **Image**: postgres:15
- **Port**: 5432
- **Database**: feast
- **User/Password**: feast/feast
- **Contains**: Sample test data

### Feast Test Container
- **Image**: Custom Python 3.12 with feast-trino
- **Contains**: All dependencies and test scripts
- **Working Dir**: /workspace

## Test Data

The PostgreSQL database is automatically populated with sample data:

### driver_hourly_stats table
```sql
CREATE TABLE test_data.driver_hourly_stats (
    driver_id BIGINT,
    conv_rate DOUBLE PRECISION,
    acc_rate DOUBLE PRECISION,
    avg_daily_trips INTEGER,
    event_timestamp TIMESTAMP
);
```

### customer_profile table
```sql
CREATE TABLE test_data.customer_profile (
    customer_id BIGINT,
    age INTEGER,
    lifetime_value DOUBLE PRECISION,
    region VARCHAR(50),
    created_timestamp TIMESTAMP
);
```

## Usage Examples

### Test Trino Connection

```python
import trino
from trino.dbapi import connect

conn = connect(host='trino', port=8080, user='test')
cursor = conn.cursor()

# Test basic query
cursor.execute('SELECT 1')
print(cursor.fetchone())

# Query test data
cursor.execute('SELECT * FROM postgresql.test_data.driver_hourly_stats LIMIT 5')
for row in cursor.fetchall():
    print(row)
```

### Test feast-trino Integration

```python
from feast import FeatureStore
from feast_trino import TrinoSource

# Create data source
source = TrinoSource(
    name="driver_stats",
    query="SELECT * FROM postgresql.test_data.driver_hourly_stats",
    timestamp_field="event_timestamp"
)

# Test in feature store context
# (See test_scripts/test_feast_integration.py for full example)
```

## Troubleshooting

### Services Not Starting
```bash
# Check logs
docker-compose logs trino
docker-compose logs postgres
docker-compose logs feast-test

# Restart services
docker-compose restart
```

### Connection Issues
```bash
# Check if Trino is ready
curl http://localhost:8080/v1/info

# Check PostgreSQL connection
docker-compose exec postgres psql -U feast -d feast -c "SELECT 1"
```

### Clean Restart
```bash
# Stop and remove all containers and volumes
docker-compose down -v

# Rebuild and restart
docker-compose up --build -d
```

## Development Workflow

1. **Start Environment**: `docker-compose up -d`
2. **Make Changes**: Edit code in your host editor
3. **Test Changes**: `docker-compose exec feast-test python test_scripts/...`
4. **Run Tests**: `docker-compose exec feast-test pytest`
5. **Debug**: `docker-compose exec feast-test bash`

## File Structure

```
├── docker-compose.yml          # Main orchestration
├── Dockerfile.test            # Test container definition
├── config/
│   └── catalog/
│       ├── memory.properties  # Trino memory catalog
│       └── postgresql.properties # Trino PostgreSQL catalog
├── init_db/
│   └── 01_create_test_data.sql # Sample data setup
├── test_scripts/
│   ├── test_trino_connection.py
│   └── test_feast_integration.py
└── data/                      # Trino data directory
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| TRINO_HOST | trino | Trino server hostname |
| TRINO_PORT | 8080 | Trino server port |
| TRINO_USER | test | Trino user |
| FEAST_USAGE | False | Disable feast usage tracking |

## Next Steps

- Extend test data with more complex scenarios
- Add integration tests for streaming features
- Set up CI/CD pipeline using this environment
- Add monitoring and observability tools