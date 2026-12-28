import React from "react";
import { cookies } from "next/headers";
import { LandingLoginPanel } from "@/features/auth/LandingLoginPanel";

export const metadata = {
  title: "PulseBoard AI — Analítica Social & Reportes Estratégicos IA",
  description:
    "Conecta tus páginas sociales, analiza métricas clave de 28 días y genera reportes estratégicos con IA (Mock, Gemini u OpenAI BYOK).",
};

const CAPABILITIES = [
  {
    title: "Diagnóstico automático 28d",
    description:
      "Evalúa frecuencia de publicación, caídas de seguidores e interacciones y rendimiento individual por post.",
  },
  {
    title: "Modo Demo en 1 clic",
    description:
      "Explora páginas realistas sobre SQLite local sin configurar aplicaciones en Meta ni pagar API keys.",
  },
  {
    title: "Reportes IA con BYOK",
    description:
      "Elige Mock, Gemini u OpenAI. Tu clave se almacena solo en sessionStorage y nunca se guarda en base de datos.",
  },
  {
    title: "Arquitectura lista para crecer",
    description:
      "Backend en Clean Architecture (FastAPI + Alembic) y frontend modular preparado para sumar nuevas redes.",
  },
];

export default async function Home() {
  const cookieStore = await cookies();
  const isLoggedIn = Boolean(cookieStore.get("session_token")?.value);

  return (
    <main className="max-w-6xl mx-auto px-4 sm:px-6 py-10 sm:py-14 flex flex-col md:flex-row gap-10 items-start">
      <div className="flex-1 min-w-0 flex flex-col items-start">
        <span className="inline-flex items-center px-3 py-1 rounded-full bg-blue-50 border border-blue-200 text-xs font-semibold text-[#1E3A8A] mb-5">
          Inteligencia de Negocio para Redes Sociales
        </span>

        <h1 className="font-heading text-3xl sm:text-5xl font-extrabold tracking-tight leading-[1.12] text-[#0F172A] mb-5">
          Tus métricas sociales,{" "}
          <span className="text-[#1D4ED8]">convertidas en decisiones.</span>
        </h1>

        <p className="text-base text-[#475569] max-w-2xl leading-relaxed mb-8">
          PulseBoard AI consolida los últimos 28 días de rendimiento de tus páginas, detecta
          alertas automáticamente y genera recomendaciones ejecutivas con IA.
        </p>

        <div className="w-full grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
          {CAPABILITIES.map((item) => (
            <div
              key={item.title}
              className="rounded-xl border border-[#E2E8F0] bg-white p-5"
            >
              <h3 className="font-heading text-sm font-bold text-[#0F172A] mb-1.5">
                {item.title}
              </h3>
              <p className="text-xs text-[#475569] leading-relaxed">{item.description}</p>
            </div>
          ))}
        </div>

        <div className="w-full rounded-xl border border-[#E2E8F0] bg-white p-5">
          <div className="flex items-center justify-between gap-2 mb-3 flex-wrap">
            <span className="text-xs font-bold uppercase tracking-wider text-[#64748B]">
              Vista de referencia — Ventana 28 días
            </span>
            <span className="text-xs font-semibold text-[#15803D] bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded-full">
              SQLite · Demo Ready
            </span>
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3">
              <span className="block text-[10px] font-semibold uppercase text-[#64748B]">
                Seguidores
              </span>
              <span className="font-heading text-xl font-bold text-[#0F172A] tabular-nums">
                14,280
              </span>
            </div>
            <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3">
              <span className="block text-[10px] font-semibold uppercase text-[#64748B]">
                Alcance
              </span>
              <span className="font-heading text-xl font-bold text-[#0F172A] tabular-nums">
                68,450
              </span>
            </div>
            <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3">
              <span className="block text-[10px] font-semibold uppercase text-[#64748B]">
                Interacciones
              </span>
              <span className="font-heading text-xl font-bold text-[#1E3A8A] tabular-nums">
                4,120
              </span>
            </div>
          </div>
        </div>
      </div>

      <aside className="w-full md:w-auto md:sticky md:top-8 shrink-0">
        <LandingLoginPanel isLoggedIn={isLoggedIn} />
      </aside>
    </main>
  );
}
