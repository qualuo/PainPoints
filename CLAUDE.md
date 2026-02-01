# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally (Python 3.10+)
uvicorn app.main:app --reload

# Run tests
pip install -r requirements-dev.txt
pytest tests/ -v

# Docker
docker build -t painpoints .
docker run -p 8000:8000 -v "$(pwd)/data:/app/data" painpoints
```

## Architecture

FastAPI backend with async SQLite, serving a single-page frontend.

```
app/
├── main.py           # FastAPI entry, middleware setup
├── config.py         # pydantic-settings configuration
├── api/
│   ├── routes.py     # API endpoints
│   └── schemas.py    # Pydantic request/response models
├── db/
│   └── repository.py # Async SQLite repository
└── middleware/
    ├── headers.py    # Security headers (CSP, X-Frame-Options)
    ├── rate_limit.py # IP-based rate limiting
    └── logging.py    # Structured JSON logging
```

- **Server**: FastAPI + Uvicorn (async ASGI)
- **Database**: SQLite at `data/painpoints.db`, auto-created on first run
- **Static files**: Served from `static/` directory

### API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/health` | Readiness check |
| POST | `/api/painpoints` | Create entry (requires `description` ≥10 chars, `severity` 1-5) |
| GET | `/api/painpoints` | List latest 200 entries |
| GET | `/api/insights` | Aggregated stats: counts by area, avg severity, top keywords |

### Key Constraints

- 64KB max payload
- Email validation via regex (optional field)
- Field length limits: name/role 120 chars, email 200 chars, area 80 chars
- Rate limit: 60 requests/minute per IP

### Configuration

Environment variables (see `.env.example`):
- `PORT`, `DEBUG`, `DB_PATH`
- `RATE_LIMIT_ENABLED`, `RATE_LIMIT_REQUESTS`
- `CORS_ORIGINS`, `LOG_JSON`
