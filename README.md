# FareGenie

**AI-Powered Flight Pricing Intelligence**

Beat the algorithm. Save on every flight.

## Overview

FareGenie is an AI-powered flight pricing intelligence platform that transforms seven discrete analytical strategies into a unified, automated service. The platform analyzes airline pricing from every exploitable angle to deliver actionable savings recommendations to travelers.

## The 7-Module Analysis Pipeline

| Module | Name | Purpose |
|--------|------|---------|
| 1 | Hidden Route Scanner | Discover cheaper routing via hidden-city, split-ticket, and nearby airports |
| 2 | Price Manipulation Detector | Detect and avoid cookie/fingerprint-based price inflation |
| 3 | Geo-Pricing Bypass Analyzer | Compare fares across 6+ markets for geo-pricing arbitrage |
| 4 | Timing Sweet Spot Finder | Identify optimal booking timing with buy-now confidence scores |
| 5 | Fare Rule Exploiter | Decode fare rules to find exploitable booking strategies |
| 6 | Airline vs OTA Comparison | Compare pricing across direct bookings, OTAs, and aggregators |
| 7 | Price Drop Watch Strategist | Design personalized monitoring without triggering price increases |

## Tech Stack

- **Backend:** Python 3.11 / FastAPI (async)
- **AI Engine:** Anthropic Claude API (7-module prompt pipeline)
- **Flight Data:** Amadeus GDS API (real-time fares, multi-market pricing)
- **Database:** PostgreSQL with SQLAlchemy (async) + Alembic migrations
- **Cache/Queue:** Redis + Celery (background analysis, price monitoring)
- **Auth:** JWT (access/refresh tokens) with bcrypt password hashing
- **Payments:** Stripe (subscriptions + per-analysis billing)
- **Deployment:** Docker + Render (scaling path to AWS)

## Project Structure

```
faregenie/
├── app/
│   ├── main.py                  # FastAPI application factory
│   ├── config.py                # Pydantic BaseSettings
│   ├── api/v1/
│   │   ├── routes/
│   │   │   ├── analysis.py      # POST /analyze, GET /analysis/{id}
│   │   │   ├── monitoring.py    # CRUD for price watch alerts
│   │   │   ├── auth.py          # Register, login, token refresh
│   │   │   └── users.py         # Profile, subscription
│   │   ├── dependencies.py      # Auth deps, rate limiter
│   │   └── schemas.py           # Pydantic request/response models
│   ├── engine/                  # Core analysis pipeline
│   │   ├── orchestrator.py      # Pipeline coordinator
│   │   ├── modules/             # 7 analysis modules
│   │   ├── output_parser.py     # JSON schema validation
│   │   └── report_generator.py  # Unified report assembly
│   ├── services/                # External integrations
│   │   ├── amadeus_client.py    # Amadeus API wrapper
│   │   ├── claude_client.py     # Anthropic API wrapper
│   │   ├── fx_client.py         # Exchange rate service
│   │   └── email_service.py     # Alert notifications
│   ├── models/                  # SQLAlchemy ORM models
│   ├── workers/                 # Celery task definitions
│   └── db/                      # Alembic migrations
├── tests/
├── docker-compose.yml
├── Dockerfile
└── render.yaml
```

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 16
- Redis 7
- API keys: Anthropic, Amadeus, ExchangeRate-API

### Setup

```bash
# Clone and enter project
git clone <repo-url> && cd Wright_AI

# Create virtual environment
python -m venv .venv && source .venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Copy and configure environment
cp .env.example .env
# Edit .env with your API keys

# Start services (PostgreSQL + Redis)
docker compose up db redis -d

# Run database migrations
alembic -c faregenie/app/db/alembic.ini upgrade head

# Start the API server
uvicorn faregenie.app.main:app --reload

# Start the Celery worker (separate terminal)
celery -A faregenie.app.workers.celery_app worker --loglevel=info
```

### Docker (Full Stack)

```bash
docker compose up --build
```

The API will be available at `http://localhost:8000` with docs at `http://localhost:8000/docs`.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new account |
| POST | `/api/v1/auth/login` | Login (returns JWT) |
| POST | `/api/v1/analysis` | Submit flight analysis |
| GET | `/api/v1/analysis/{id}` | Get analysis results |
| GET | `/api/v1/analysis/{id}/module/{n}` | Get specific module result |
| GET | `/api/v1/analysis` | Analysis history |
| POST | `/api/v1/monitors` | Create price monitor |
| GET | `/api/v1/monitors` | List monitors |
| DELETE | `/api/v1/monitors/{id}` | Cancel monitor |
| GET | `/health` | Service health check |

## Running Tests

```bash
pytest tests/ -v
```

## License

MIT
