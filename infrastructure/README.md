# NatoloGen Infrastructure

Configuration files for Docker Compose, PostgreSQL, Redis, MinIO, and Nginx.

## Services

- **PostgreSQL 16**: Main database for profiles, sessions, and audit logs
- **Redis 7**: Cache and session storage
- **MinIO**: S3-compatible object storage for PDF reports and raw files
- **Nginx**: Reverse proxy with SSL/TLS support and rate limiting
- **Backend**: FastAPI application (port 8000)
- **Frontend**: Next.js application (port 3000)

## Quick Start

```bash
cd infrastructure
docker-compose up -d
```

Services will be available at:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- PostgreSQL: localhost:5432
- Redis: localhost:6379
- MinIO: http://localhost:9001

## Configuration

Copy `.env.example` to `.env` and update values:

```bash
cp .env.example .env
```

## Database

The `postgres-init.sql` script creates:
- All necessary tables and indexes
- Sample populations and loci catalog
- Audit triggers for analysis sessions
- Admin user (username: admin, email: admin@natologen.local)

## SSL/TLS

For production, generate valid SSL certificates:

```bash
mkdir certs
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout certs/key.pem -out certs/cert.pem
```
