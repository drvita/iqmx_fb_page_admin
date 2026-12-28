import React from "react";
import { cookies } from "next/headers";
import Link from "next/link";
import { redirect } from "next/navigation";
import { SyncButton } from "@/features/dashboard/SyncButton";
import { StatusBadge } from "@/shared/components/StatusBadge";
import { apiClient } from "@/shared/lib/api";
import type { PageSummary, UserProfile } from "@/shared/lib/types";

export default async function DashboardPage() {
  const cookieStore = await cookies();
  const token = cookieStore.get("session_token")?.value;

  if (!token) {
    redirect("/");
  }

  let user: UserProfile | null = null;
  let pages: PageSummary[] = [];
  let shouldRedirect = false;

  try {
    user = await apiClient<UserProfile>("/auth/me", { cache: "no-store" });
    pages = await apiClient<PageSummary[]>("/pages", { cache: "no-store" });
  } catch {
    shouldRedirect = true;
  }

  if (shouldRedirect || !user) {
    redirect("/");
  }

  return (
    <div className="flex flex-col gap-6 w-full">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-[#E2E8F0]">
        <div>
          <h1 className="font-heading text-2xl font-extrabold text-[#0F172A]">
            Tus páginas conectadas
          </h1>
          <p className="text-sm text-[#475569] mt-1">
            Selecciona una página para revisar métricas de 28 días, alertas y reportes IA.
          </p>
        </div>
        <SyncButton label="Sincronizar páginas" />
      </div>

      {pages.length === 0 ? (
        <div className="rounded-xl border border-dashed border-[#CBD5E1] bg-white p-10 text-center flex flex-col items-center gap-3">
          <h2 className="font-heading text-base font-bold text-[#0F172A]">
            Aún no hay páginas sincronizadas
          </h2>
          <p className="text-sm text-[#475569] max-w-md">
            Pulsa &ldquo;Sincronizar páginas&rdquo; para cargar las métricas de los últimos 28 días
            y evaluar alertas automáticamente.
          </p>
          <SyncButton label="Sincronizar ahora" />
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {pages.map((page) => (
            <Link
              key={page.id}
              href={`/dashboard/${page.id}/fanpage`}
              className="rounded-xl border border-[#E2E8F0] bg-white hover:border-[#1E3A8A] p-5 transition-colors flex flex-col justify-between gap-4"
            >
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <div className="flex items-center gap-2 mb-1 flex-wrap">
                    <h2 className="font-heading text-base font-bold text-[#0F172A] truncate">
                      {page.name}
                    </h2>
                    <StatusBadge variant="primary">{page.platform}</StatusBadge>
                  </div>
                  <p className="text-xs text-[#64748B]">
                    {page.category || "Página social"}
                  </p>
                </div>
                <span className="text-[#1D4ED8] text-sm font-bold shrink-0">→</span>
              </div>

              <div className="grid grid-cols-3 gap-2 pt-3 border-t border-[#E2E8F0]">
                <div>
                  <span className="block text-[10px] font-semibold uppercase text-[#64748B]">
                    Seguidores
                  </span>
                  <span className="text-sm font-bold text-[#0F172A] tabular-nums">
                    {page.followers.toLocaleString("es-MX")}
                  </span>
                </div>
                <div>
                  <span className="block text-[10px] font-semibold uppercase text-[#64748B]">
                    Alcance
                  </span>
                  <span className="text-sm font-bold text-[#0F172A] tabular-nums">
                    {page.reach.toLocaleString("es-MX")}
                  </span>
                </div>
                <div>
                  <span className="block text-[10px] font-semibold uppercase text-[#1E3A8A]">
                    Interacc.
                  </span>
                  <span className="text-sm font-bold text-[#1E3A8A] tabular-nums">
                    {page.engagement.toLocaleString("es-MX")}
                  </span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
