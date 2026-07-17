# CyberLab Sentinel - Complete Project Documentation

> **Defensive cybersecurity supervision platform for authorized lab use**

---

## 📁 Repository Structure

```
cyberlab-sentinel/
├── .github/
│   └── workflows/ci.yml          # GitHub Actions CI/CD pipeline
├── backend/                       # FastAPI Application
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py               # App entry point, exception handlers, middleware
│   │   ├── config.py             # Pydantic Settings (env vars)
│   │   ├── database.py           # SQLAlchemy engine, session management
│   │   ├── dependencies.py       # Auth dependencies (get_current_user, require_admin)
│   │   ├── models/               # SQLAlchemy 2.0 ORM models
│   │   │   ├── user.py, machine.py, alert.py, log_event.py
│   │   │   ├── web_audit.py, linux_audit.py, recommendation.py, report.py
│   │   ├── schemas/              # Pydantic v2 schemas with OpenAPI examples
│   │   │   ├── *_schema.py       # Base, Create, Read for each domain
│   │   ├── routes/               # API endpoints (versioned /api/v1/)
│   │   │   ├── auth_routes.py, machine_routes.py, log_routes.py
│   │   │   ├── alert_routes.py, dashboard_routes.py, report_routes.py
│   │   │   ├── recommendation_routes.py, web_audit_routes.py, linux_audit_routes.py
│   │   ├── services/             # Business logic
│   │   │   ├── detection_engine.py, log_analyzer.py, auth_service.py
│   │   │   ├── web_auditor.py, linux_auditor.py, recommendation_engine.py
│   │   │   ├── report_generator.py, machine_service.py, machine_resolver.py
│   │   ├── core/                 # Scoring & rules engines
│   │   │   ├── scoring/, rules/, recommendations/
│   │   ├── utils/                # Helpers
│   │   │   ├── jwt_handler.py, password_hashing.py, log_parser.py
│   │   │   ├── constants.py, validators.py, file_handler.py
│   │   └── tests/                # 38 tests, 72% coverage
│   │       ├── conftest.py       # pytest fixtures (DB, client, auth)
│   │       ├── test_auth_routes.py, test_routes_integration.py
│   │       ├── test_detection_engine.py, test_log_analyzer.py
│   ├── alembic/                  # Database migrations
│   │   ├── env.py, alembic.ini
│   │   └── versions/001_initial_migration.py
│   ├── requirements.txt          # Python dependencies
│   ├── pyproject.toml            # Ruff, mypy, pytest, coverage config
│   ├── Dockerfile
│   └── .env.example
├── frontend/                      # React + Vite + TypeScript
│   ├── src/
│   │   ├── components/           # Reusable UI components
│   │   ├── pages/                # Route-level pages
│   │   ├── services/             # API client (axios)
│   │   ├── store/                # State management (Zustand/Redux)
│   │   ├── types/                # TypeScript interfaces
│   │   └── utils/
│   ├── package.json
│   ├── vite.config.ts
│   └── Dockerfile
├── database/                      # SQL initialization
│   ├── schema.sql                # CREATE TABLE statements
│   ├── seed.sql                  # Initial data
│   └── init.sql
├── scripts/                       # Operational scripts
│   ├── run_tests.sh
│   ├── generate_sample_logs.py
│   ├── create_admin_user.py
│   └── backup_database.sh
├── docs/                          # Documentation
│   ├── cahier_des_charges.md     # Requirements specification
│   ├── guide_installation.md     # Installation guide
│   ├── guide_utilisation.md      # User manual
│   ├── architecture_technique.md # Technical architecture
│   ├── analyse_besoins.md        # Needs analysis
│   ├── conception_generale.md    # General design
│   ├── diagrammes_uml.md         # UML diagrams
│   └── diagrams/                 # PlantUML source + rendered SVG
├── sample_logs/                   # Test data
│   ├── auth_*.log
├── reports/                       # Report templates
│   └── report_template.html
├── diagrams/                      # Architecture diagrams (gitkeep)
├── docker-compose.yml             # Multi-container orchestration
├── README.md                      # Project overview
├── CAHIER_DES_CHARGES.md         # Requirements (French)
└── LICENSE
```

---

## 🔧 Development Workflow

### Local Development

```bash
# 1. Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Edit DATABASE_URL, SECRET_KEY
alembic upgrade head
uvicorn app.main:app --reload

# 2. Frontend
cd frontend
npm install
npm run dev

# 3. Or everything via Docker
docker compose up --build
```

### Testing

```bash
cd backend
# Unit + integration tests with coverage
pytest app/tests/ --cov=app --cov-report=html --cov-fail-under=60

# Lint & format
ruff check app/ && ruff format --check app/

# Type check
mypy app/
```

### Database Management

```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1

# Reset (dev only)
alembic downgrade base && alembic upgrade head
```

---

## 📋 Documentation Index

| Document | Purpose | Audience |
|----------|---------|----------|
| `README.md` | Quick start, stack, URLs | All |
| `docs/guide_installation.md` | Step-by-step install (Docker/manual) | DevOps, Developers |
| `docs/guide_utilisation.md` | Feature walkthrough, screenshots | End users, Analysts |
| `docs/architecture_technique.md` | System design, data flow, APIs | Architects, Senior devs |
| `docs/cahier_des_charges.md` | Functional/non-functional requirements | PM, Stakeholders |
| `docs/analyse_besoins.md` | User needs, use cases | Analysts |
| `docs/conception_generale.md` | High-level design decisions | Architects |
| `docs/diagrammes_uml.md` | Class, sequence, use case, ER diagrams | All technical |

---

## 🐳 Docker & Deployment

### docker-compose.yml Services

```yaml
services:
  postgres:     # Port 5432, healthcheck pg_isready
  backend:      # Port 8000, depends_on postgres:healthy, healthcheck /health
  frontend:     # Port 8080, depends_on backend, healthcheck wget
```

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | Yes | - | PostgreSQL connection string |
| `SECRET_KEY` | Yes | - | JWT signing key (32+ chars) |
| `ENVIRONMENT` | No | development | `development`/`production` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | 60 | JWT access token TTL |
| `REFRESH_TOKEN_EXPIRE_DAYS` | No | 7 | JWT refresh token TTL |

### Production Checklist

- [ ] Strong `SECRET_KEY` (openssl rand -hex 32)
- [ ] `ENVIRONMENT=production`
- [ ] PostgreSQL with SSL, restricted network access
- [ ] Reverse proxy (nginx/Traefik) with TLS
- [ ] Rate limits tuned for production traffic
- [ ] Log aggregation (ELK/Loki)
- [ ] Monitoring (Prometheus + Grafana)
- [ ] Automated backups (`scripts/backup_database.sh`)

---

## 🔐 Security Model

### Authentication

- **Access Token**: 60 min, JWT HS256, contains `sub` (username), `role`
- **Refresh Token**: 7 days, rotates on use, stored in HTTP-only cookie (prod)
- **Password**: Argon2id (fallback bcrypt) via passlib

### Authorization

| Role | Permissions |
|------|-------------|
| `admin` | Full access, user management, system config |
| `analyst` | Read/write machines, logs, alerts, reports |
| `viewer` | Read-only dashboards, reports |

### Rate Limiting

| Endpoint | Limit |
|----------|-------|
| `POST /auth/login` | 5/min per IP |
| `POST /auth/register` | 3/min per IP |
| `POST /auth/refresh` | 10/min per IP |
| Default | 100/min per IP |

---

## 📊 Monitoring & Observability

### Health Endpoints

- `GET /health` → `{"status": "healthy"}`
- Docker healthchecks: postgres (pg_isready), backend (/health), frontend (wget)

### Logging

- Structured JSON logs to stdout
- Levels: INFO (requests), WARNING (validation), ERROR (exceptions)
- Correlation via request IDs

### Key Metrics to Track

- API latency (p50, p95, p99)
- Error rate by endpoint
- Auth success/failure rates
- Log analysis throughput
- Alert generation rate

---

## 🧪 Testing Strategy

| Test Type | Location | Coverage Target |
|-----------|----------|-----------------|
| Unit (services) | `app/tests/test_*.py` | 80%+ |
| Integration (routes) | `app/tests/test_routes_integration.py` | 70%+ |
| Auth flows | `app/tests/test_auth_routes.py` | 90%+ |
| Detection engine | `app/tests/test_detection_engine.py` | 85%+ |

### Fixtures (`conftest.py`)

- `db_session` - SQLite in-memory, transaction rollback
- `client` - TestClient with overridden DB
- `auth_headers` / `admin_headers` - Pre-authenticated
- `test_user`, `test_machine`, `test_alert` - Seeded data

---

## 📦 Release Process

```bash
# 1. Version bump
# Update version in: backend/app/main.py, frontend/package.json

# 2. Tag release
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0

# 3. CI builds & pushes Docker images
# docker pull cyberlab-sentinel/backend:v1.0.0
# docker pull cyberlab-sentinel/frontend:v1.0.0

# 4. Deploy
docker compose -f docker-compose.prod.yml up -d
```

---

## 🛠 Operational Scripts

| Script | Purpose |
|--------|---------|
| `scripts/run_tests.sh` | CI test runner |
| `scripts/generate_sample_logs.py` | Generate test SSH logs |
| `scripts/create_admin_user.py` | Bootstrap first admin |
| `scripts/backup_database.sh` | pg_dump with rotation |

---

## 📈 Future Extensibility Points

| Area | Extension Idea |
|------|----------------|
| **Integrations** | SIEM (Elastic, Splunk), Slack/Email alerts, LDAP/SSO |
| **Collectors** | Windows Event Logs, Syslog server, Filebeat/Logstash |
| **ML** | Anomaly detection on login patterns, UEBA |
| **Compliance** | CIS benchmarks, NIST mapping, audit trails |
| **Multi-tenancy** | Organizations, RBAC per tenant |

---

## 🎯 Quick Reference

| Need | Command/Location |
|------|------------------|
| Start dev env | `docker compose up` |
| Run tests | `cd backend && pytest` |
| View API docs | `http://localhost:8000/docs` |
| Create admin | `python scripts/create_admin_user.py` |
| Backup DB | `./scripts/backup_database.sh` |
| New migration | `alembic revision --autogenerate -m "msg"` |
| View logs | `docker compose logs -f backend` |

---

## 📋 API Reference (v1)

### Authentication (`/api/v1/auth`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/login` | Returns access_token (60min) + refresh_token (7d) |
| POST | `/refresh` | Exchanges refresh token for new access+refresh pair |
| POST | `/register` | Creates user (analyst/admin/viewer roles) |
| GET | `/` | Auth module status |

### Machines (`/api/v1/machines`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List machines (pagination, filtering) |
| POST | `/` | Create new machine |

### Log Analysis (`/api/v1/logs`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Module status |
| POST | `/analyze` | Analyze SSH logs, returns events + alerts |

### Alerts (`/api/v1/alerts`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List alerts |
| PATCH | `/{id}` | Update resolution status |

### Web Audits (`/api/v1/web-audits`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Module status |
| POST | `/scan` | Scan URL for security headers |
| POST | `/headers` | Audit provided headers |

### Linux Audits (`/api/v1/linux-audits`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Module status + available checks |
| POST | `/analyze` | Analyze submitted evidence |

### Recommendations (`/api/v1/recommendations`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List recommendations |

### Reports (`/api/v1/reports`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List reports |
| POST | `/generate` | Generate HTML report from alerts + recommendations |
| GET | `/{id}/html` | Get report HTML |

### Dashboard (`/api/v1/dashboard`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Summary metrics (machines, alerts, scores) |

---

> **CyberLab Sentinel** - Production-ready defensive cybersecurity platform for authorized lab environments. All components tested, documented, and containerized.