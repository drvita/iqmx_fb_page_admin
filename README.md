# PulseBoard AI — AI-Powered Social Analytics & Strategy

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-0F766E.svg)](LICENSE)

Executive social media analytics (rolling 28-day window) with automated diagnostics and strategic AI reports powered by **Mock**, **Google Gemini**, or **OpenAI (BYOK)**.

## Why It Matters

Small businesses and marketing teams collect raw social metrics but rarely translate them into concrete weekly actions. PulseBoard AI automates metric ingestion, anomaly alerting, and post-level scoring, then generates actionable executive reports with zero vendor lock-in—runnable in **1-click Demo Mode** with no Meta account or API keys required.

## Architecture

Decoupled multi-service monorepo validated by automated architecture fitness functions:

- **Root architecture:** [ARCHITECTURE.md](ARCHITECTURE.md)
- **Backend (`api/`):** **Clean Architecture** across 4 layers (`domain` → `application` → `infrastructure` → `interfaces`), enforced by `import-linter` — see [api/ARCHITECTURE.md](api/ARCHITECTURE.md).
- **Frontend (`frontend/`):** **Feature-Based Modular** (`features/auth`, `features/dashboard`, `features/ai-reports`, `shared`) in Next.js 16 + React 19 + Tailwind CSS v4 — see [frontend/ARCHITECTURE.md](frontend/ARCHITECTURE.md).

---

## Quickstart in 60 Seconds (Demo Mode)

By default, **PulseBoard AI** boots with `SOCIAL_PROVIDER=demo`, `AI_PROVIDER=mock`, and **SQLite**—no Meta credentials or LLM API keys needed.

### Option A — Local (`venv` + `npm`)

```bash
# 1. API (FastAPI + SQLite + Alembic)
cd api
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn src.interfaces.main:app --reload --port 8000
```

In a second terminal:

```bash
# 2. Frontend (Next.js 16)
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000` and click **"Enter Demo Mode"** (*"Entrar en Modo Demo"*).

### Option B — Docker Compose

```bash
docker compose up --build -d
```

Optional database profiles:

```bash
docker compose --profile postgres up --build -d
docker compose --profile mysql up --build -d
```

---

## Configurable Providers & Privacy-First BYOK

| Variable | Default | Options | Description |
| :--- | :--- | :--- | :--- |
| `SOCIAL_PROVIDER` | `demo` | `demo` \| `meta` | Source of pages and posts (`DemoSocialGateway` or `MetaGraphGateway` with deprecated-metric fallbacks). |
| `AI_PROVIDER` | `mock` | `mock` \| `gemini` \| `openai` | Default AI provider for strategic reports. |
| `DATABASE_TYPE` | `sqlite` | `sqlite` \| `postgres` \| `mysql` | Persistence engine via SQLAlchemy 2.0 + Alembic. |
| `CORS_ORIGINS` | `http://localhost:3000` | CSV list | Allowed CORS origins (wildcard `*` rejected). |

### How BYOK (*Bring Your Own Key*) Works

To generate live reports with **Google Gemini** or **OpenAI**, enter your own API key in the dashboard's **"Configure AI"** modal:

1. The key is stored **only** in browser `sessionStorage` (cleared when the tab closes).
2. Sent per request via the `X-AI-Api-Key` header.
3. **Never** persisted in the database or written to logs (protected by `SanitizingLogFilter`).

---

## API Overview (`/api/v1`)

- **Health & Auth:** `GET /api/health`, `POST /api/v1/auth/demo`, `POST /api/v1/auth/facebook`, `GET /api/v1/auth/me`
- **Pages & Sync:** `GET /api/v1/pages`, `POST /api/v1/pages/sync` (28-day metrics + alert evaluation)
- **Dashboard & AI Reports:** `GET /api/v1/pages/{page_id}/dashboard`, `POST /api/v1/reports/{page_id}`, `GET /api/v1/reports/{page_id}`

---

## Quality Gates

```bash
# Backend
cd api
ruff check src tests
lint-imports
SOCIAL_PROVIDER=demo AI_PROVIDER=mock pytest

# Frontend
cd frontend
npm run lint
npx tsc --noEmit
npm run build
```

---

## Changelog & License

- Change history: [CHANGELOG.md](CHANGELOG.md)
- Licensed under [Apache License 2.0](LICENSE) (commercial use permitted).
