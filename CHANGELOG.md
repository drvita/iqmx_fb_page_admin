# Changelog

Todos los cambios notables en este proyecto se documentan en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/),
y este proyecto se adhiere a [Semantic Versioning](https://semver.org/lang/es/).

## [Unreleased]

## [1.0.0] - 2026-12-28

### Añadido
- Núcleo backend con Clean Architecture en `api/src/` (`domain`, `application`, `infrastructure`, `interfaces`) y verificación automática de fronteras con `import-linter` (`api/pyproject.toml`).
- Persistencia multi-motor SQLAlchemy 2.0 (`sqlite` por defecto, `postgresql+psycopg`, `mysql+pymysql`) y migraciones reversibles con Alembic (`api/alembic/versions/0001_initial_schema.py` y `0002_scope_post_unique_by_page.py`).
- Gateways intercambiables para datos sociales (`DemoSocialGateway` y `MetaGraphGateway` con fallback ordenado de métricas deprecadas) y reportes IA (`MockAIInsightsGateway`, `GeminiAIInsightsGateway`, `OpenAIAIInsightsGateway` con soporte BYOK).
- Casos de uso de aplicación (`SyncPagesUseCase`, `GetPageDashboardUseCase`, `GenerateAIReportUseCase`) y pruebas unitarias e integración sin acceso a red (`api/tests/`).
- API REST `/api/v1` con autenticación JWT/bcrypt, aislamiento estricto por `user_id`, CORS estricto desde `CORS_ORIGINS` y `GET /api/health`.
- Frontend **PulseBoard AI** reorganizado en arquitectura Feature-Based (`frontend/features/auth`, `frontend/features/dashboard`, `frontend/features/ai-reports`, `frontend/shared`) con identidad visual BI ejecutiva clara (`#F8FAFC`, `#1E3A8A`, sin degradados, `Plus Jakarta Sans` + `Inter` con `tabular-nums`), Modo Demo en 1 clic, panel de Reporte Estratégico IA y modal BYOK exclusivo en `sessionStorage`.
- Archivo `LICENSE` bajo Apache License 2.0 y configuración unificada `docker-compose.yml` con perfiles opcionales `postgres` y `mysql`.

### Cambiado
- Actualización de `api/Dockerfile` para ejecutar `alembic upgrade head` antes de iniciar `uvicorn src.interfaces.main:app`.
- Actualización de `.env.example` en raíz, `api/` y `frontend/` documentando `SOCIAL_PROVIDER=demo`, `AI_PROVIDER=mock`, `DATABASE_TYPE=sqlite` y `CORS_ORIGINS`.
- Reescritura de `README.md` orientado a portafolio con arranque rápido en 60 segundos en Modo Demo y enlaces relativos a la documentación arquitectónica.

### Eliminado
- Retiro del código legado en `api/` (`models/`, `routes/`, `helpers/`, `db/`, `commands/`, `main.py`).
- Retiro de `frontend/components/`, `frontend/lib/api.ts`, `frontend/app/actions.ts`, `docker-compose.yaml` y `docker-compose.local.yaml`.

### Seguridad
- Sanitización centralizada de logs (`SanitizingLogFilter` en handlers de `root`, `uvicorn` y `httpx`) enmascarando `Authorization` (`Bearer`/`Basic`), `X-AI-Api-Key`, `x-goog-api-key`, `FB_APP_SECRET`, `access_token`, claves `sk-*` y `AIza*`.
- Validación de `JWT_SECRET` obligatorio y mínimo de 32 caracteres cuando `APP_ENV=production`.
- Almacenamiento de claves BYOK exclusivamente en `sessionStorage` del navegador sin persistencia en base de datos ni `localStorage`.
- Unicidad de publicaciones acotada por `(page_id, external_post_id)` para evitar colisiones entre usuarios.
