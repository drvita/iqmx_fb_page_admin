# AGENTS.md — PulseBoard AI (Social Analytics)

- Dirígete al usuario como **Ingeniero**.
- Apégate a buenas prácticas de ingeniería salvo indicación explícita en contrario.

## Fuente de Verdad y Protocolo
- Arquitectura raíz del monorepo: [ARCHITECTURE.md](ARCHITECTURE.md)
- Arquitectura Clean de `api/`: [api/ARCHITECTURE.md](api/ARCHITECTURE.md)
- Arquitectura Feature-Based de `frontend/`: [frontend/ARCHITECTURE.md](frontend/ARCHITECTURE.md)
- Protocolo de trabajo y triage: [.agents/rules/harness-protocol.md](.agents/rules/harness-protocol.md)
- Memoria operativa (ignorada en Git): `02-docs/INDEX.md`

## Entornos de Ejecución
- **Arranque rápido (por defecto):** `SOCIAL_PROVIDER=demo`, `AI_PROVIDER=mock`, SQLite:
  ```bash
  # Terminal 1 (API)
  cd api && source .venv/bin/activate && uvicorn src.interfaces.main:app --reload --port 8000
  # Terminal 2 (Frontend)
  cd frontend && npm run dev
  ```
- **Opcional con Docker Compose:** `docker compose up --build -d` (perfiles opcionales `postgres` / `mysql`).

## Reglas Clave
- `api/` sigue **Clean Architecture**: `domain` puro sin frameworks ni SDKs externos.
- Nunca persistas ni loguees tokens JWT ni `X-AI-Api-Key` (BYOK).
- En Next.js Server Components, nunca invoques `redirect()` dentro de un `try-catch`.
- Nunca subas `02-docs/`, `.env*` (salvo `.env.example`) ni `*.sqlite*`.
