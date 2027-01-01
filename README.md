# Stockroom

A small inventory and stock-movement service: a Python API, a React dashboard, PostgreSQL
storage, and Terraform for the Azure infrastructure.

I built it end to end to work in the stack the role asked for (Python, React/TypeScript,
PostgreSQL, Terraform, Azure), starting from an empty repository.

## What it does

- Email/password authentication with signed tokens (`/auth/register`, `/auth/token`).
- Items with SKU, unit, quantity and reorder level (`GET /items`, `POST /items`).
- Stock movements that adjust quantity and refuse to drive stock negative
  (`POST /items/{id}/movements`).
- A low-stock report that lists every item at or below its reorder level
  (`GET /reports/low-stock`).
- A React dashboard: sign in, see items, see what is low, add an item, post a movement.

## Layout

```
backend/    FastAPI + SQLAlchemy models, token auth, pytest suite
frontend/   React 18 + TypeScript + Vite dashboard
infra/      Terraform: App Service, PostgreSQL flexible server, Key Vault
docker-compose.yml  local API + PostgreSQL
.github/workflows/ci.yml  backend tests, frontend build, terraform fmt/validate
```

## Run it locally

```bash
docker compose up --build          # API on :8000, PostgreSQL on :5432
cd frontend && npm install && npm run dev   # dashboard on :5173, proxies /api to :8000
```

Create the first account, then sign in with it:

```bash
curl -X POST localhost:8000/auth/register \
  -H 'content-type: application/json' \
  -d '{"email":"you@example.com","password":"strong-pass-1"}'
```

## Tests

```bash
cd backend && pip install -r requirements.txt && python -m pytest -q   # 6 tests
cd frontend && npm install && npm run build                            # type-check + build
```

The API tests cover authentication, duplicate SKUs, quantity updates, the guard against
negative stock, and the low-stock report. They run against SQLite so they need no database
service; production points `DATABASE_URL` at PostgreSQL.

## Infrastructure

`infra/` describes the Azure side with Terraform: a Linux App Service for the API, an Azure
Database for PostgreSQL flexible server, and a Key Vault holding the app secret. It is
validated with `terraform validate` in CI and has not been applied to a live subscription.

## Notes

- The API keeps tokens signed with `SECRET_KEY`; in Azure that value comes from Key Vault.
- `DATABASE_URL` falls back to SQLite when it is not set, which keeps local runs and tests simple.
