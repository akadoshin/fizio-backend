# Fizio Backend API

FastAPI + PostgreSQL + Redis + GPT-4o backend for the Fizio gym SaaS platform.

## Stack
- **FastAPI** — async REST API + WebSockets
- **SQLAlchemy 2.0** async — ORM with PostgreSQL
- **Alembic** — database migrations
- **LangChain + GPT-4o** — AI workout generation
- **Redis** — real-time machine queue
- **JWT** — authentication

## Quick Start

```bash
# 1. Copy env
cp .env.example .env
# Edit .env with your OPENAI_API_KEY and JWT_SECRET

# 2. Run with Docker
docker compose up --build

# 3. API docs
open http://localhost:8000/docs
```

## Local Dev (without Docker)

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | /auth/register | Register new member |
| POST | /auth/login | Login + get JWT token |
| GET | /members/me | Get current member profile |
| POST | /members/me/onboarding | Complete fitness onboarding |
| POST | /gyms | Create a gym |
| GET | /workouts/generate | Generate AI workout routine |
| POST | /workouts | Save manual workout |
| GET | /workouts/history | Get workout history |
| GET | /machines | List gym machines |
| POST | /machines | Add machine to gym |
| PATCH | /machines/{id}/status | Update machine status |
| GET | /machines/nfc/{tag_id} | Look up machine by NFC tag |
| POST | /queue/join | Join machine queue |
| DELETE | /queue/leave/{machine_id} | Leave queue |
| WS | /queue/ws/{gym_id} | Real-time queue updates |
| GET | /health | Health check |

## Project Structure

```
app/
├── main.py          # FastAPI app entry point
├── config.py        # Settings (pydantic-settings)
├── database.py      # Async SQLAlchemy engine
├── models/          # SQLAlchemy ORM models
├── schemas/         # Pydantic request/response schemas
├── routers/         # API route handlers
├── services/        # Business logic (AI, queue, notifications)
└── core/            # Security, dependencies
```
