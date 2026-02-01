# PainPoints

[![CI](https://github.com/YOUR_USERNAME/painpoints/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/painpoints/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Production-ready feedback collection app. Capture user pain points, store them in SQLite, and surface insights for AI analysis or team triage.

![Screenshot](https://via.placeholder.com/800x400?text=PainPoints+Screenshot)

## Features

- **Production-ready** - FastAPI + Uvicorn with async I/O
- **Security** - Rate limiting, security headers, CORS
- **Observability** - Structured JSON logging, request tracing
- **Portable** - No vendor lock-in, runs anywhere
- **Zero config** - Works out of the box, SQLite auto-created

## Quick Start

### Local Development

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/painpoints.git
cd painpoints

# Install dependencies
pip install -r requirements.txt

# Run
uvicorn app.main:app --reload
```

Open http://localhost:8000

### Docker

```bash
docker build -t painpoints .
docker run -p 8000:8000 -v "$(pwd)/data:/app/data" painpoints
```

Or with docker-compose:

```bash
docker-compose up
```

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Readiness check |
| POST | `/api/painpoints` | Create entry |
| GET | `/api/painpoints` | List latest 200 entries |
| GET | `/api/insights` | Aggregated stats |

### Example: Create Pain Point

```bash
curl -X POST http://localhost:8000/api/painpoints \
  -H "Content-Type: application/json" \
  -d '{"description": "Login is slow on mobile", "area": "performance", "severity": 4}'
```

Response:
```json
{"id": 1, "message": "Pain point captured."}
```

## Configuration

Copy `.env.example` to `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | 8000 | Server port |
| `DEBUG` | false | Enable debug mode |
| `DB_PATH` | data/painpoints.db | SQLite path |
| `RATE_LIMIT_ENABLED` | true | Enable rate limiting |
| `RATE_LIMIT_REQUESTS` | 60 | Requests per minute |
| `CORS_ORIGINS` | * | Allowed origins |
| `LOG_JSON` | true | JSON log format |

## Production Deployment

### Security Checklist

- [ ] Deploy behind reverse proxy (Nginx, Caddy) for TLS
- [ ] Configure firewall/VPN for network-level auth
- [ ] Set `DEBUG=false`
- [ ] Mount `data/` to persistent storage
- [ ] Configure log aggregation

### Container Features

- Multi-stage Docker build
- Non-root user (UID 1000)
- Health check at `/api/health`
- 2 Uvicorn workers

## Development

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run tests
pytest tests/ -v

# Run with auto-reload
uvicorn app.main:app --reload
```

### Project Structure

```
├── app/
│   ├── main.py           # FastAPI entry point
│   ├── config.py         # Environment config
│   ├── api/
│   │   ├── routes.py     # API endpoints
│   │   └── schemas.py    # Pydantic validation
│   ├── db/
│   │   └── repository.py # Data access layer
│   └── middleware/
│       ├── headers.py    # Security headers
│       ├── rate_limit.py # Rate limiting
│       └── logging.py    # Request logging
├── static/               # Frontend SPA
├── tests/                # Pytest tests
├── Dockerfile            # Multi-stage build
└── docker-compose.yml    # Local orchestration
```

## Roadmap

Future improvements for a robust, scalable solution:

### Database
- [ ] PostgreSQL support for high concurrency
- [ ] Connection pooling
- [ ] Database migrations (Alembic)
- [ ] Read replicas for analytics queries

### Authentication & Authorization
- [ ] API key authentication
- [ ] OAuth2 / SSO integration
- [ ] Role-based access control (admin, viewer)
- [ ] Audit logging

### Scalability
- [ ] Redis for rate limiting (distributed)
- [ ] Redis/Memcached for caching insights
- [ ] Horizontal scaling with load balancer
- [ ] Background job queue (Celery/ARQ) for analytics

### Observability
- [ ] Prometheus metrics endpoint
- [ ] OpenTelemetry tracing
- [ ] Sentry error tracking
- [ ] Health check with dependency status

### Features
- [ ] Pagination for pain points list
- [ ] Search and filtering
- [ ] Export to CSV/JSON
- [ ] Webhook notifications
- [ ] AI-powered categorization
- [ ] Duplicate detection

### Infrastructure
- [ ] Kubernetes manifests
- [ ] Terraform/Pulumi IaC
- [ ] CI/CD with staging environment
- [ ] Automated backups

## License

[MIT](LICENSE)
