# ARCHITECTURE.md — PulseBoard AI (Social Analytics)

> Arquitectura del monorepo **PulseBoard AI** (licencia Apache 2.0, uso comercial permitido).
> Demuestra **Clean Architecture** en [./api/ARCHITECTURE.md](./api/ARCHITECTURE.md) y **Feature-Based Modular** en [./frontend/ARCHITECTURE.md](./frontend/ARCHITECTURE.md).

---

## 1. Definición del Problema y Restricciones

### Problema de negocio
Los dueños de negocio y equipos de marketing necesitan convertir métricas dispersas de sus páginas de redes sociales (ventana móvil de 28 días) en **diagnósticos claros y recomendaciones accionables con IA**, sin depender de hojas de cálculo ni de una única plataforma o proveedor de LLM.

### Actores y casos de uso críticos
| Actor | Interacción | Casos de uso críticos |
| :--- | :--- | :--- |
| **Dueño de negocio / Analista** | Dashboard Web (`frontend/`) | 1. Conectar página con Facebook Login (o Modo Demo). 2. Sincronizar métricas y posts (28 días). 3. Revisar alertas automáticas de rendimiento. 4. Generar reportes estratégicos con IA (Mock, Gemini u OpenAI vía BYOK). |
| **Evaluador / Reclutador** | Demo local (`venv` o `docker-compose`) | 5. Entrar en 1 clic con `SOCIAL_PROVIDER=demo` y `AI_PROVIDER=mock` sobre SQLite sin configurar apps en Meta ni pagar API keys. |

### Restricciones reales
- **Acceso a datos sociales:** Solo el adaptador de **Facebook (Meta Graph API)** está implementado para modo real (`SOCIAL_PROVIDER=meta`), detrás de `SocialPlatformGateway` para poder añadir Instagram o LinkedIn en el futuro sin tocar el núcleo. Por defecto arranca con `SOCIAL_PROVIDER=demo`.
- **Conexión de IA por usuario (BYOK, no OAuth):** Ni OpenAI ni Google Gemini ofrecen OAuth para que apps de terceros consuman la suscripción personal de ChatGPT/Gemini de un usuario; el acceso programático oficial es por **API Key**. Por ello se implementa **BYOK (*Bring Your Own Key*)**: el usuario elige `mock` (default), `gemini` u `openai` e introduce su API Key en sesión (solo `sessionStorage` en navegador, enviada por cabecera HTTPS `X-AI-Api-Key` y **nunca** persistida en BD ni escrita en logs).
- **Base de datos multi-motor:** **SQLite por defecto** (`DATABASE_TYPE=sqlite`) para demos rápidas, con adaptadores para **PostgreSQL** y **MySQL** vía SQLAlchemy 2.0 + Alembic.
- **Identidad pública:** **PulseBoard AI**, cero referencias privadas, licencia **Apache 2.0**.

---

## 2. Principios Rectores y *Trade-offs*

| Prioridad | Atributo de Calidad | Cómo se materializa | *Trade-off* aceptado |
| :--- | :--- | :--- | :--- |
| 1 | **Testabilidad y reglas puras** | **Clean Architecture** en `api/`: `MetricEvaluator`, entidades y casos de uso no conocen FastAPI, SQLAlchemy ni Meta. | Más estructura de carpetas y DTOs que `helpers/` planos. |
| 2 | **Resiliencia ante APIs externas** | Fallback ordenado de métricas deprecadas en `MetaGraphGateway` + `DemoSocialGateway` y `MockAIInsightsGateway`. | Mantenimiento de dos adaptadores por gateway (`real` y `demo/mock`). |
| 3 | **Seguridad por diseño** | CORS estricto (`CORS_ORIGINS`), JWT/sesiones, aislamiento por usuario, sanitización de logs (oculta tokens y `X-AI-Api-Key`), BYOK sin persistencia. | El usuario debe reingresar su API Key BYOK al cerrar la pestaña. |
| 4 | **Extensibilidad futura** | Contratos `SocialPlatformGateway` y `AIInsightsGateway` listos para Instagram, LinkedIn o nuevos LLMs. | Indirección explícita mediante inyección de dependencias. |

---

## 3. Estilo Arquitectónico (Macro e Interno)

- **Nivel Macro — Monorepo Multi-Servicio (`api/` + `frontend/`):**
  Dos servicios desacoplados porque el dashboard ejecutivo en Next.js 16 (SSR + App Router + múltiples vistas) aporta valor real separado de la API Python.
  - Arranque rápido: `api/` con `venv` + SQLite (`SOCIAL_PROVIDER=demo`, `AI_PROVIDER=mock`) + `frontend/` con `npm run dev`.
  - Orquestación completa: `docker-compose.yml` con perfiles opcionales `postgres` y `mysql`.
- **Nivel Interno:**
  - `api/`: **Clean Architecture** (4 capas concéntricas: `domain → application → infrastructure → interfaces`).
  - `frontend/`: **Feature-Based Modular** (`features/auth`, `features/dashboard`, `features/ai-reports`, `shared/`).

---

## 4. Stack, Paradigma, SOLID y Patrones

- **Backend (`api/`):** Python 3.11+, FastAPI, SQLAlchemy 2.0 + Alembic (`sqlite`, `postgresql+psycopg`, `mysql+pymysql`), `httpx`, `pyjwt`, `bcrypt`, adaptadores opcionales para Gemini y OpenAI.
- **Frontend (`frontend/`):** Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4.
- **Paradigma:** POO orientada a contratos (`typing.Protocol`) en `api/`; Funcional + Composición en `frontend/`.
- **Patrones de datos y migraciones:** `Repository`, `Unit of Work`, `DTO / Schema Boundary`, **Alembic reversible (*Expand & Contract*)** eliminando `create_all()` en startup.
- **Patrones de aplicación:** `Dependency Injection`, `Adapter`, `Strategy` (fallback de métricas Meta, selector BD/Social/IA) y `Factory`.

---

## 5. Calidad Evolutiva (Fitness Functions) y Cloud-Ready (12-Factor)

- **`api/`:**
  - `import-linter`: `domain` puro, `application` solo importa `domain`, `interfaces` no importa `infrastructure.persistence` directamente.
  - `cycles = 0`, métricas `A / I / D` (`D <= 0.30` en `domain/`, `D <= 0.35` en `application/`, alerta si `D > 0.50`).
  - `ruff check` y `pytest` sin red (`SOCIAL_PROVIDER=demo`, `AI_PROVIDER=mock`, SQLite).
- **`frontend/`:**
  - `npm run lint`, `npx tsc --noEmit` y `npm run build` en verde.
- **Cloud-Ready (12-Factor):**
  - Variables de entorno documentadas en `.env.example`, CORS estricto por `CORS_ORIGINS`, procesos *stateless*, logs sanitizados a `stdout` y `GET /api/health` real.

---

## 6. Diagramas C4 y Secuencia (Mermaid)

### C4 Nivel 1 — Diagrama de Contexto
```mermaid
flowchart TB
    User["Dueño de Negocio / Analista"]
    Demo["Evaluador Demo"]
    System["PulseBoard AI (api + frontend)"]
    Meta["Meta Graph API (Facebook)"]
    AI["Proveedores IA (Gemini / OpenAI / Mock)"]

    User -->|"Consulta metricas, alertas y reportes IA"| System
    Demo -->|"Explora en 1 clic (SOCIAL_PROVIDER=demo)"| System
    System -->|"Sincroniza paginas y posts (modo meta)"| Meta
    System -->|"Genera recomendaciones (BYOK o env var)"| AI
```

### C4 Nivel 2 — Diagrama de Contenedores
```mermaid
flowchart TB
    subgraph Repo["Monorepo social-analytics-ai (PulseBoard AI)"]
        FE["frontend/ (Next.js 16 Feature-Based)"]
        API["api/ (FastAPI Clean Architecture)"]
    end

    DB["Base de Datos (SQLite default / PostgreSQL / MySQL)"]
    Meta["Meta Graph API"]
    LLM["Gemini / OpenAI API"]

    FE -->|"REST /api/v1/* + JWT + X-AI-Api-Key opcional"| API
    API -->|"SQLAlchemy 2.0 + Alembic"| DB
    API -->|"SocialPlatformGateway"| Meta
    API -->|"AIInsightsGateway"| LLM
```

### C4 Nivel 3 — Clean Architecture en `api/src/`
```mermaid
flowchart LR
    I["interfaces (FastAPI Routers, Schemas, DI)"]
    A["application (Use Cases, DTOs)"]
    D["domain (Entities, MetricEvaluator, Ports)"]
    Inf["infrastructure (DB, Meta/Demo Gateways, AI/Mock Gateways, Security)"]

    I --> A
    I --> D
    A --> D
    Inf --> D
```

### Secuencia 1 — Login Demo / Meta y Sincronización
```mermaid
sequenceDiagram
    actor U as Usuario
    participant FE as Frontend (Next.js)
    participant API as Interfaces (/api/v1)
    participant UC as SyncPagesUseCase
    participant SG as SocialPlatformGateway
    participant EV as MetricEvaluator (domain)
    participant DB as Repositories (SQLite/PG/MySQL)

    U->>FE: Click "Entrar en Modo Demo" o Facebook Login
    FE->>API: POST /api/v1/auth/demo (o /facebook)
    API-->>FE: JWT de sesion
    U->>FE: Pulsa Sincronizar
    FE->>API: POST /api/v1/pages/sync (Bearer JWT)
    API->>UC: execute(user_id)
    UC->>SG: fetch_pages_and_posts(28d)
    SG-->>UC: Datos normalizados (Demo o Meta con fallback)
    UC->>EV: evaluate(page, posts, rules)
    EV-->>UC: Alertas y rating por post
    UC->>DB: Upsert paginas, posts y alertas
    DB-->>UC: Persistido
    UC-->>API: SyncResultDTO
    API-->>FE: 200 OK
```

### Secuencia 2 — Reporte Estratégico IA (Mock o BYOK)
```mermaid
sequenceDiagram
    actor U as Usuario
    participant FE as Frontend (sessionStorage BYOK)
    participant API as Interfaces (/api/v1/reports)
    participant UC as GenerateAIReportUseCase
    participant DB as Repositories
    participant AI as AIInsightsGateway

    U->>FE: Elige proveedor (Mock / Gemini / OpenAI) y solicita reporte
    FE->>API: POST /api/v1/reports/{page_id} (X-AI-Provider, X-AI-Api-Key opcional)
    API->>UC: execute(user_id, page_id, ai_config)
    UC->>DB: Verifica propiedad y carga metricas + alertas + posts
    DB-->>UC: Contexto de la pagina
    UC->>AI: generate_insights(context, ai_config)
    AI-->>UC: Resumen ejecutivo + hallazgos + 3 recomendaciones
    UC->>DB: Guarda reporte (sin API key)
    UC-->>API: AIReportDTO
    API-->>FE: 200 OK
```

---

## 7. Siguientes Pasos (Cadena de Skills)

1. **`software-factory-harness`**: Configurado en `./AGENTS.md`, `./.agents/` y memoria local `./02-docs/` (ignorada en Git).
2. **`changelog-generator`**: Usar en `SPEC-005` para generar `CHANGELOG.md` bajo Keep a Changelog 1.1.0.
