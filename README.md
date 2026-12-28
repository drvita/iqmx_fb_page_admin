# PulseBoard AI

> Analítica ejecutiva de redes sociales (ventana móvil de 28 días) con diagnósticos automáticos y reportes estratégicos generados por IA (**Mock**, **Google Gemini** u **OpenAI BYOK**).

Licencia **Apache 2.0** (uso comercial permitido). Consulta [LICENSE](LICENSE).

---

## Arranque rápido en 60 segundos (Modo Demo)

Por defecto, **PulseBoard AI** arranca con `SOCIAL_PROVIDER=demo`, `AI_PROVIDER=mock` y **SQLite**, sin requerir cuentas de Meta ni API keys de IA.

### Opción A — Local (`venv` + `npm`)

```bash
# 1. API (FastAPI + SQLite + Alembic)
cd api
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn src.interfaces.main:app --reload --port 8000
```

En una segunda terminal:

```bash
# 2. Frontend (Next.js 16)
cd frontend
npm install
npm run dev
```

Abre `http://localhost:3000` y pulsa **"Entrar en Modo Demo"**.

### Opción B — Docker Compose

```bash
docker compose up --build -d
```

Perfiles opcionales de base de datos:

```bash
docker compose --profile postgres up --build -d
docker compose --profile mysql up --build -d
```

---

## Arquitectura

Monorepo multi-servicio desacoplado con arquitectura verificada por pruebas automáticas:

- **Arquitectura raíz:** [ARCHITECTURE.md](ARCHITECTURE.md)
- **Backend (`api/`):** **Clean Architecture** en 4 capas (`domain` → `application` → `infrastructure` → `interfaces`), verificada con `import-linter` — ver [api/ARCHITECTURE.md](api/ARCHITECTURE.md).
- **Frontend (`frontend/`):** **Feature-Based Modular** (`features/auth`, `features/dashboard`, `features/ai-reports`, `shared`) en Next.js 16 + React 19 + Tailwind CSS v4 — ver [frontend/ARCHITECTURE.md](frontend/ARCHITECTURE.md).

---

## Proveedores configurables y BYOK

| Variable | Default | Valores | Descripción |
| :--- | :--- | :--- | :--- |
| `SOCIAL_PROVIDER` | `demo` | `demo` \| `meta` | Fuente de páginas y posts (`DemoSocialGateway` o `MetaGraphGateway` con fallback de métricas deprecadas). |
| `AI_PROVIDER` | `mock` | `mock` \| `gemini` \| `openai` | Proveedor por defecto de reportes estratégicos IA. |
| `DATABASE_TYPE` | `sqlite` | `sqlite` \| `postgres` \| `mysql` | Motor de base de datos vía SQLAlchemy 2.0 + Alembic. |
| `CORS_ORIGINS` | `http://localhost:3000` | Lista CSV | Orígenes CORS permitidos (sin comodín `*`). |

### Cómo funciona BYOK (*Bring Your Own Key*)

Para generar reportes con **Google Gemini** u **OpenAI**, puedes introducir tu propia API Key desde el modal **"Configurar IA"** en el dashboard:

1. La clave se guarda **únicamente** en `sessionStorage` del navegador (se borra al cerrar la pestaña).
2. Se envía por petición en la cabecera `X-AI-Api-Key`.
3. **Nunca** se persiste en base de datos ni se escribe en logs (sanitizados con `SanitizingLogFilter`).

---

## Endpoints principales (`/api/v1`)

- `GET /api/health` — Estado de API, BD, `social_provider` y `ai_provider`.
- `POST /api/v1/auth/demo` — Login en 1 clic (solo cuando `SOCIAL_PROVIDER=demo`).
- `POST /api/v1/auth/facebook` — Validación de token de Facebook Login.
- `GET /api/v1/auth/me` — Perfil del usuario autenticado.
- `GET /api/v1/pages` — Páginas del usuario autenticado.
- `POST /api/v1/pages/sync` — Sincronización de métricas y posts (28 días) + evaluación de alertas.
- `GET /api/v1/pages/{page_id}/dashboard` — KPIs, alertas y posts con calificación individual.
- `POST /api/v1/reports/{page_id}` — Genera reporte estratégico IA (acepta `X-AI-Provider` / `X-AI-Api-Key`).
- `GET /api/v1/reports/{page_id}` — Historial de reportes IA de la página.

---

## Validación y calidad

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

## Historial de cambios

Consulta [CHANGELOG.md](CHANGELOG.md).
