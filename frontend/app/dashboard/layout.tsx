import React from "react";
import { cookies } from "next/headers";
import Link from "next/link";
import { redirect } from "next/navigation";
import { logoutAction } from "@/features/auth/actions";
import { apiClient } from "@/shared/lib/api";
import type { UserProfile } from "@/shared/lib/types";

export default async function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const cookieStore = await cookies();
  const token = cookieStore.get("session_token")?.value;

  if (!token) {
    redirect("/");
  }

  let user: UserProfile | null = null;
  let shouldRedirect = false;
  try {
    user = await apiClient<UserProfile>("/auth/me", {
      cache: "no-store",
    });
  } catch {
    shouldRedirect = true;
  }

  if (shouldRedirect || !user) {
    redirect("/");
  }

  async function handleLogout() {
    "use server";
    await logoutAction();
    redirect("/");
  }

  return (
    <div className="min-h-screen bg-[#F8FAFC] text-[#0F172A] flex flex-col overflow-x-clip">
      <header className="dash-header">
        <div className="flex items-center gap-6">
          <Link href="/dashboard" className="flex items-center gap-2.5">
            <div className="h-8 w-8 rounded-lg bg-[#1E3A8A] flex items-center justify-center text-white font-heading font-extrabold text-xs">
              PB
            </div>
            <span className="font-heading text-base font-extrabold tracking-tight text-[#0F172A]">
              PulseBoard <span className="text-[#1D4ED8]">AI</span>
            </span>
          </Link>

          <nav className="flex items-center gap-5 border-l border-[#E2E8F0] pl-5">
            <Link
              href="/dashboard"
              className="text-xs font-semibold text-[#475569] hover:text-[#1E3A8A] transition-colors"
            >
              Páginas
            </Link>
            <Link
              href="/dashboard/perfil"
              className="text-xs font-semibold text-[#475569] hover:text-[#1E3A8A] transition-colors"
            >
              Perfil
            </Link>
          </nav>
        </div>

        <div className="flex items-center gap-4">
          {user.is_demo && (
            <span className="text-[11px] font-semibold text-[#1E3A8A] bg-blue-50 border border-blue-200 px-2.5 py-0.5 rounded-full">
              Modo Demo
            </span>
          )}
          <span className="text-sm font-medium text-[#0F172A]">{user.name}</span>
          <form action={handleLogout}>
            <button
              type="submit"
              className="px-3 py-1.5 rounded-lg border border-[#E2E8F0] bg-white hover:bg-slate-50 text-xs font-semibold text-[#475569] hover:text-[#0F172A] transition-colors cursor-pointer"
            >
              Cerrar sesión
            </button>
          </form>
        </div>
      </header>

      <main className="flex-1 w-full">
        <div className="dash-container">{children}</div>
      </main>

      <nav className="dash-nav-bottom" aria-label="Navegación móvil">
        <Link href="/dashboard" className="dash-nav-item">
          <svg
            className="w-5 h-5 stroke-current fill-none"
            viewBox="0 0 24 24"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" />
            <polyline points="9 22 9 12 15 12 15 22" />
          </svg>
          <span>Páginas</span>
        </Link>

        <Link href="/dashboard/perfil" className="dash-nav-item">
          <svg
            className="w-5 h-5 stroke-current fill-none"
            viewBox="0 0 24 24"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
            <circle cx="12" cy="7" r="4" />
          </svg>
          <span>Perfil</span>
        </Link>

        <form action={handleLogout} className="flex">
          <button type="submit" className="dash-nav-item bg-transparent border-0 px-3">
            <svg
              className="w-5 h-5 stroke-current fill-none"
              viewBox="0 0 24 24"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
              <polyline points="16 17 21 12 16 7" />
              <line x1="21" y1="12" x2="9" y2="12" />
            </svg>
            <span>Salir</span>
          </button>
        </form>
      </nav>
    </div>
  );
}
