# api/ARCHITECTURE.md — Clean Architecture del Backend

> Complementa [../ARCHITECTURE.md](../ARCHITECTURE.md). Define las 4 capas concéntricas de **Clean Architecture** en `api/`.

---

## 1. Estructura de Módulos

```text
api/
├── alembic/                    # Migraciones versionadas y reversibles (Expand & Contract)
├── alembic.ini
├── pyproject.toml              # Config de ruff, pytest e import-linter
├── requirements.txt
└── src/
    ├── domain/                 # CERO dependencias externas (FastAPI, SQLAlchemy, httpx, SDKs IA)
    │   ├── entities/           # User, SocialPage, SocialPost, MetricAlert, AIReport
    │   ├── value_objects/      # SocialPlatform (facebook, instagram_future), PostRating, AIProviderType
    │   ├── services/           # MetricEvaluator (reglas de frecuencia, caidas, engagement por post)
    │   └── ports/              # SocialPlatformGateway, AIInsightsGateway, Page/Post/Report/UserRepository
    ├── application/
    │   ├── dto/                # DTOs internos de entrada/salida
    │   └── use_cases/          # AuthenticateUser, SyncPages, GetPageDashboard, GenerateAIReport
    ├── infrastructure/
    │   ├── persistence/        # SQLAlchemy 2.0 (SQLite default / PostgreSQL / MySQL) + UoW + repositorios
    │   ├── social/             # DemoSocialGateway (default) + MetaGraphGateway (Facebook + fallback metricas)
    │   ├── ai/                 # MockAIInsightsGateway (default), GeminiAIInsightsGateway, OpenAIAIInsightsGateway
    │   ├── security/           # JWTService, PasswordHasher (bcrypt)
    │   └── logging/            # Sanitizador (oculta tokens, secrets y X-AI-Api-Key)
    └── interfaces/
        ├── http/
        │   ├── routers/        # auth.py, pages.py, reports.py, health.py
        │   ├── schemas/        # DTOs Pydantic v2
        │   └── dependencies.py # Inyeccion de dependencias (Depends)
        ├── config/             # settings.py (Pydantic Settings)
        ├── container.py        # Composition Root
        └── main.py             # App FastAPI + CORS estricto + lifespan
```

---

## 2. Variables de Entorno Clave

| Variable | Default | Valores | Descripción |
| :--- | :--- | :--- | :--- |
| `SOCIAL_PROVIDER` | `demo` | `demo` \| `meta` | Fuente de páginas/posts (`demo` por defecto; `meta` usa Facebook Graph API). |
| `AI_PROVIDER` | `mock` | `mock` \| `gemini` \| `openai` | Proveedor de reportes IA por defecto (sobreescribible por BYOK en cabecera). |
| `DATABASE_TYPE` | `sqlite` | `sqlite` \| `postgres` \| `mysql` | Motor de base de datos. |
| `DATABASE_URL` | `sqlite:///./pulseboard.sqlite` | URI SQLAlchemy | Cadena de conexión. |
| `CORS_ORIGINS` | `http://localhost:3000` | Lista separada por comas | Orígenes permitidos (prohibido `*` con credenciales). |

---

## 3. Contratos HTTP (`/api/v1`)

| Método | Ruta | Uso | Notas |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | Estado de API, BD, `SOCIAL_PROVIDER`, `AI_PROVIDER` | Público |
| `POST` | `/api/v1/auth/demo` | Login demo en 1 clic | Emite JWT (solo si `SOCIAL_PROVIDER=demo` o demo habilitado) |
| `POST` | `/api/v1/auth/facebook` | Login con Facebook SDK token | Valida token con Meta y emite JWT |
| `GET` | `/api/v1/pages` | Lista páginas del usuario autenticado | Aislamiento por `user_id` |
| `POST` | `/api/v1/pages/sync` | Sincroniza páginas y posts (28 días) | Usa `SocialPlatformGateway` |
| `GET` | `/api/v1/pages/{id}/dashboard` | Métricas, alertas y posts con rating | Evalúa `MetricEvaluator` |
| `POST` | `/api/v1/reports/{page_id}` | Genera reporte estratégico IA | Acepta cabeceras BYOK `X-AI-Provider` / `X-AI-Api-Key` (no persistidas) |
| `GET` | `/api/v1/reports/{page_id}` | Lista historial de reportes IA de la página | Requiere JWT propietario |

---

## 4. Fitness Functions (`import-linter`)

```ini
[importlinter]
root_package = src

[importlinter:contract:clean-layers]
name = Clean Architecture Layer Boundaries
type = layers
layers =
    src.interfaces
    src.infrastructure
    src.application
    src.domain

[importlinter:contract:domain-purity]
name = Domain must stay framework-free
type = forbidden
source_modules =
    src.domain
forbidden_modules =
    fastapi
    sqlalchemy
    httpx
    requests
    jwt
    bcrypt
```
