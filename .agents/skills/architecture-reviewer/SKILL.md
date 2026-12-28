---
name: architecture-reviewer
description: >-
  Orquesta el ciclo Spec -> Builder -> Revisores -> Evaluador (max 3 intentos)
  con commit atomico por SPEC aprobado para PulseBoard AI (api/ + frontend/).
---

# Architecture Reviewer — PulseBoard AI

## Paso 0: Contexto y Triage
1. Lee `ARCHITECTURE.md`, `api/ARCHITECTURE.md`, `frontend/ARCHITECTURE.md` y `02-docs/INDEX.md`.
2. Identifica los servicios afectados (`api`, `frontend` o ambos).

## Paso 1: Especificación
Usa o crea `02-docs/specs/SPEC-XXX-slug/` desde `02-docs/specs/_TEMPLATE/`.

## Paso 2: Builder y Validación Técnica
```bash
# Backend (api/)
cd api && ruff check src tests && lint-imports && SOCIAL_PROVIDER=demo AI_PROVIDER=mock pytest
# Frontend (frontend/)
cd frontend && npm run lint && npx tsc --noEmit && npm run build
# Salud de la API
curl -sf http://localhost:8000/api/health
```

## Paso 3: Revisores Independientes
- **`research` (Seguridad y Arquitectura):** Verifica Clean Architecture, pureza de `domain/`, CORS estricto, sanitización de logs/BYOK (`X-AI-Api-Key`), aislamiento por `user_id` y migraciones Alembic reversibles. Registra en `review-seguridad.md`.
- **`browser` (UX/UI):** Si hay cambios en `frontend/`, prueba Modo Demo en 1 clic, dashboard, métricas, alertas y Reporte IA/BYOK en `390x844` y `1280x800`. Registra en `review-ux-ui.md`.

## Paso 4: Evaluador (máx. 3 intentos)
Actualiza `evaluacion.md` comparando evidencia contra `spec.md`.
- Si todo pasa sin errores:
  1. Verifica `git status --short` (excluyendo `02-docs/`, `.env*` y `*.sqlite*`).
  2. Crea un Conventional Commit atómico solo con los archivos del SPEC:
     ```bash
     git add <archivos-del-spec> && git commit -m "<tipo>(<alcance>): <resumen> (SPEC-XXX)"
     ```
  3. Registra el hash en `evaluacion.md`, marca `APROBADO` y actualiza `02-docs/servicios/` y `02-docs/INDEX.md`.
- Si falla y el intento es `< 3`: devolver al Builder (sin commit).
- Si falla en el intento `3`: marcar `REQUIERE_INTERVENCION_HUMANA` y escalar al Ingeniero (sin commit).
