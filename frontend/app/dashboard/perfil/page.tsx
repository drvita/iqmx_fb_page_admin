import React from "react";
import { cookies } from "next/headers";
import Link from "next/link";
import { redirect } from "next/navigation";
import { StatusBadge } from "@/shared/components/StatusBadge";
import { apiClient } from "@/shared/lib/api";
import type { PageSummary, UserProfile } from "@/shared/lib/types";

export default async function ProfilePage() {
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
    <div className="flex flex-col gap-5 w-full max-w-2xl">
      <Link href="/dashboard" className="dash-btn-back mb-0">
        <span aria-hidden="true">←</span>
        <span>Volver a páginas</span>
      </Link>

      <div className="border-b border-[#E2E8F0] pb-4">
        <h1 className="font-heading text-2xl font-extrabold text-[#0F172A]">Mi Perfil</h1>
        <p className="text-sm text-[#475569] mt-1">
          Información de tu sesión actual en PulseBoard AI.
        </p>
      </div>

      <div className="rounded-xl border border-[#E2E8F0] bg-white divide-y divide-[#E2E8F0]">
        <div className="p-4 flex flex-col gap-1">
          <span className="text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
            Nombre
          </span>
          <span className="text-sm font-semibold text-[#0F172A]">{user.name}</span>
        </div>

        <div className="p-4 flex flex-col gap-1">
          <span className="text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
            Correo
          </span>
          <span className="text-sm font-semibold text-[#0F172A]">
            {user.email || "No provisto"}
          </span>
        </div>

        <div className="p-4 flex flex-col gap-1">
          <span className="text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
            Proveedor de autenticación
          </span>
          <div>
            <StatusBadge variant={user.is_demo ? "primary" : "success"}>
              {user.is_demo ? "Modo Demo" : user.provider}
            </StatusBadge>
          </div>
        </div>

        <div className="p-4 flex flex-col gap-1">
          <span className="text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
            Páginas sincronizadas
          </span>
          <span className="text-sm font-bold text-[#0F172A] tabular-nums">{pages.length}</span>
        </div>
      </div>
    </div>
  );
}
