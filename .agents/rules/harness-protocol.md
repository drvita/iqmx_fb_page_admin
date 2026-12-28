# Harness Protocol — PulseBoard AI

Este repositorio opera bajo el protocolo de **Fábrica de Desarrollo Agéntica**.

## 1. Lectura de Arquitectura y Navegación de Memoria
1. Lee primero [ARCHITECTURE.md](../../ARCHITECTURE.md), [api/ARCHITECTURE.md](../../api/ARCHITECTURE.md) y/o [frontend/ARCHITECTURE.md](../../frontend/ARCHITECTURE.md) según el servicio.
2. Consulta `02-docs/INDEX.md` (ignorado en Git) y abre únicamente los nodos relacionados.

## 2. Triage Inicial
- **Tarea Sencilla** (1–2 archivos, sin cambios de contratos, capas, migraciones, seguridad ni UI compleja): ejecución directa + validación técnica.
- **Tarea Compleja** (múltiples archivos/servicios, migraciones Alembic, gateways, auth/BYOK o flujos UI): activa `.agents/skills/architecture-reviewer/SKILL.md`.

## 3. Ciclo para Tareas Complejas
1. **Spec:** Abrir o crear `02-docs/specs/SPEC-XXX-slug/spec.md`.
2. **Builder:** Implementar cambios respetando Clean Architecture (`api/`) y Feature-Based (`frontend/`), corriendo validaciones reales.
3. **Revisores Independientes:**
   - Subagente `research` (solo lectura): audita fronteras Clean Architecture, CORS, sanitización de logs/BYOK y migraciones reversibles.
   - Subagente `browser`: valida UI en `390x844` y `1280x800` cuando haya cambios en `frontend/`.
4. **Evaluador (máx. 3 intentos):**
   - Si aprueba sin errores: verificar `git status --short` (excluyendo `02-docs/`, `.env*`, `*.sqlite*`), crear un **Conventional Commit** atómico solo con los archivos del SPEC y registrar el hash en `evaluacion.md`.
   - Si falla en el 3.er intento: detener y escalar al Ingeniero sin commit.
