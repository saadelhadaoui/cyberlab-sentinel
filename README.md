# CyberLab Sentinel

CyberLab Sentinel is a defensive web platform for a computer lab. It centralizes cybersecurity supervision, SSH log analysis, web security audits, Linux hardening audits, alert management, recommendations, and reporting.

This scaffold is intentionally simple and ready to extend. It does not implement offensive hacking features and is intended only for authorized lab use.

## Stack

- Backend: Python, FastAPI
- Database: PostgreSQL
- ORM: SQLAlchemy
- Auth: JWT structure prepared
- Frontend: React + Vite
- Deployment: Docker + Docker Compose

## Run with Docker

```sh
docker compose up --build
```

## URLs

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- Backend docs: http://localhost:8000/docs
- PostgreSQL: localhost:5432

## Database

- Database: `cyberlab_sentinel`
- User: `cyberlab`
- Password: `cyberlab`
- SQL files: `database/schema.sql` and `database/seed.sql`

## Local Backend

```sh
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Local Frontend

```sh
cd frontend
npm install
npm run dev
```

## Tests

```sh
scripts/run_tests.sh
```
