# frontend/ARCHITECTURE.md — Feature-Based Modular (Next.js 16)

> Complementa [../ARCHITECTURE.md](../ARCHITECTURE.md). Define la organización del dashboard **PulseBoard AI** en `frontend/`.

---

## 1. Estructura Objetivo

```text
frontend/
├── app/
│   ├── (public)/               # Landing PulseBoard AI + Login (Facebook + Modo Demo 1 clic)
│   └── dashboard/              # Listado de paginas y detalle /dashboard/[id]/fanpage
├── features/
│   ├── auth/                   # Componentes y Server Actions de Login Meta / Demo
│   ├── dashboard/              # MetricsGrid, PerformanceDiagnostics, RecentPostsGrid, SyncButton
│   └── ai-reports/             # AIReportPanel + AIProviderModal (BYOK en sessionStorage)
└── shared/
    ├── lib/api.ts              # Cliente HTTP tipado (sin URLs hardcodeadas)
    └── components/             # Cards, badges y estados de error reutilizables
```

---

## 2. Reglas Críticas

1. **Redirecciones seguras en Server Components:** Nunca invocar `redirect()` dentro de un `try-catch` genérico; usar bandera booleana y redirigir fuera del bloque.
2. **BYOK seguro (`sessionStorage`):** Cuando el usuario elige `Gemini` u `OpenAI` con su propia API Key, la clave se almacena únicamente en `sessionStorage` del navegador y se envía en la cabecera `X-AI-Api-Key` hacia `POST /api/v1/reports/{page_id}`. Nunca se guarda en `localStorage`, cookies persistentes ni base de datos.
3. **Fitness Functions:** `npm run lint`, `npx tsc --noEmit` y `npm run build` deben pasar sin errores.
