# Redis Caching — System Design Lab

## Overview

A practical implementation of Redis caching using FastAPI and PostgreSQL to understand caching strategies, reduce database queries, and maintain cache consistency.

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- Redis
- Docker Compose
- Pydantic
- Psycopg2

## Architecture

```text
Client
  |
FastAPI Router
  |
Product Service
  |
  +---- Cache Utility ---- Redis
  |
  +---- Repository ------- PostgreSQL
```

## Concepts Implemented

- Cache-Aside (Lazy Loading)
- Cache Hit and Cache Miss
- Time to Live (TTL)
- Cache Invalidation
- Database Connection Pooling
- JSON Serialization and Deserialization
- Layered Architecture
- Environment-based Configuration

## Project Structure

```text
caching/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── cache.py
│   ├── schemas.py
│   ├── repositories/
│   │   └── product_repository.py
│   ├── services/
│   │   └── product_service.py
│   └── routers/
│       └── product_router.py
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Cache-Aside Strategy

1. Client requests a product.
2. Service checks Redis using the product ID.
3. On a cache hit, cached data is returned.
4. On a cache miss, data is retrieved from PostgreSQL.
5. The retrieved data is stored in Redis with a TTL of 60 seconds.
6. The product is returned to the client.

## Cache Invalidation

When a product is updated:

1. Update the product in PostgreSQL.
2. Commit the database transaction.
3. Delete the corresponding Redis key.
4. The next GET request retrieves fresh data from PostgreSQL and repopulates the cache.

PostgreSQL remains the source of truth.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/products/{product_id}` | Retrieve a product |
| PATCH | `/products/{product_id}` | Update product price |
| GET | `/docs` | Swagger API documentation |

## Setup Instructions

Start PostgreSQL and Redis:

```bash
docker compose up -d
```

Create and activate the virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file using the following local development configuration:

```env
DB_HOST=localhost
DB_PORT=5433
DB_NAME=caching_db
DB_USER=admin
DB_PASSWORD=admin123

REDIS_HOST=localhost
REDIS_PORT=6379
CACHE_TTL=60
```

Initialize the database:

```bash
docker exec -it cache-postgres psql -U admin -d caching_db
```

```sql
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    price NUMERIC(10, 2) NOT NULL
);

INSERT INTO products (name, price)
VALUES ('Laptop', 75000),
       ('Keyboard', 2500),
       ('Mouse', 1200);
```

Start the application:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

## Testing

Retrieve a product:

```bash
curl http://localhost:8000/products/1
```

Update a product:

```bash
curl -X PATCH http://localhost:8000/products/1 \
-H "Content-Type: application/json" \
-d '{"price": 80000}'
```

Inspect Redis:

```bash
docker exec -it cache-redis redis-cli
```

```redis
GET product:1
TTL product:1
```

## Observed Results

The following sequence was successfully observed during local testing:

```text
Cache MISS: product:1
Cache HIT: product:1
Cache INVALIDATED: product:1
Cache MISS: product:1
Cache HIT: product:1
```

All API requests returned HTTP 200.

## Key Learnings

- Caching reduces repeated database queries.
- TTL controls the lifetime of cached data.
- Cache invalidation is necessary when persistent data changes.
- Database connections can be reused through connection pooling.
- Separating caching, database operations, and business logic improves maintainability.

## Future Improvements

- Redis failure handling
- Cache stampede prevention
- Concurrent request handling
- Cache eviction policies
- Performance benchmarking
- Automated unit and integration tests

This project is a learning-oriented implementation of caching fundamentals rather than a production-ready caching system.