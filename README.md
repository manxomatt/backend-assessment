# Customer Data Pipeline

A data pipeline assessment project consisting of 3 Docker services that demonstrate data flow from a mock server through an ingestion pipeline to persistent storage.

## Architecture

```
Flask Server, Port:5000 -> JSON File, customers.json
FastAPI Pipeline, Port:8000 -> Ingestion Service
PostgreSQL, Port:5432 -> Customer Table
```

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Ports 5000, 5432, 8000 available

### Start All Services

```bash
# Start all services in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## API Endpoints

### Flask Mock Server (Port 5000)

GET : `/api/health` -> Health check 
GET : `/api/customers` -> Paginated customer list 
GET : `/api/customers/{id}` -> Single customer by ID 

### FastAPI Pipeline Service (Port 8000)

GET  : `/api/health` -> Health check 
POST : `/api/ingest` -> Trigger data ingestion 
GET  : `/api/customers` -> Paginated customer list from DB 
GET  : `/api/customers/{id}` -> Single customer by ID from DB 

## Usage Examples

### Test Flask Mock Server

```bash
# Health check
curl http://localhost:5000/api/health

# Get paginated customers
curl "http://localhost:5000/api/customers?page=1&limit=5"

# Get single customer
curl http://localhost:5000/api/customers/CUST001
```

### Test FastAPI Pipeline Service

```bash
# Health check
curl http://localhost:8000/api/health

# Trigger data ingestion
curl -X POST http://localhost:8000/api/ingest

# Get paginated customers from database
curl "http://localhost:8000/api/customers?page=1&limit=5"

# Get single customer from database
curl http://localhost:8000/api/customers/CUST001
```

## Response Formats

### Paginated List Response

```json
{
  "data": [...],
  "total": 25,
  "page": 1,
  "limit": 10
}
```

### Ingestion Response

```json
{
  "status": "success",
  "records_processed": 25
}
```

### Error Response (404)

```json
{
  "detail": "Customer not found"
}
```

## Customer Data Schema

 customer_id:string
 first_name:string
 last_name:string
 email:string
 phone:string
 address:string
 date_of_birth:date
 account_balance:decimal
 created_at:datetime

## Environment Variables

### Pipeline Service

DATABASE_URL : postgresql://postgres:password@postgres:5432/customer_db
MOCK_SERVER_URL : http://mock-server:5000

### PostgreSQL

POSTGRES_USER : postgres
POSTGRES_PASSWORD : password
POSTGRES_DB : customer_db 

## Development

### Local Development (without Docker)

#### Flask Mock Server

```bash
cd mock-server
pip install -r requirements.txt
python app.py
```

#### FastAPI Pipeline Service

```bash
cd pipeline-service
pip install -r requirements.txt
uvicorn main:app --reload
```

## Troubleshooting

### Common Issues

1. Port already in use: Ensure ports 5000, 5432, and 8000 are available
2. Database connection failed: Wait for PostgreSQL to be fully ready before accessing the pipeline service
3. Ingestion fails: Ensure the mock server is running and accessible

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f mock-server
docker-compose logs -f pipeline-service
docker-compose logs -f postgres
```

