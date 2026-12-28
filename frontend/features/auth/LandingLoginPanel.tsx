"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { loginDemoAction } from "@/features/auth/actions";
import { FacebookLoginButton } from "@/features/auth/FacebookLoginButton";

export function LandingLoginPanel({ isLoggedIn }: { isLoggedIn: boolean }) {
  const router = useRouter();
  const [isDemoLoading, setIsDemoLoading] = useState(false);
  const [demoError, setDemoError] = useState<string | null>(null);
  const [acceptedTerms, setAcceptedTerms] = useState(true);

  const handleDemoLogin = async () => {
    setDemoError(null);
    setIsDemoLoading(true);
    const result = await loginDemoAction();
    if (result.success) {
      router.push("/dashboard");
      router.refresh();
    } else {
      setDemoError(result.error);
      setIsDemoLoading(false);
    }
  };

  if (isLoggedIn) {
    return (
      <div className="w-full md:w-[360px] rounded-xl border border-[#E2E8F0] bg-white p-6">
        <span className="inline-block text-xs font-semibold uppercase tracking-wider text-[#15803D] bg-emerald-50 border border-emerald-200 px-2.5 py-1 rounded-full mb-3">
          Sesión activa
        </span>
        <h2 className="font-heading text-xl font-bold text-[#0F172A] mb-2">
          Tu panel está listo
        </h2>
        <p className="text-sm text-[#475569] mb-5 leading-relaxed">
          Accede directamente a tus páginas conectadas, alertas automáticas y reportes IA.
        </p>
        <Link
          href="/dashboard"
          className="w-full inline-flex items-center justify-center px-4 py-3 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white text-sm font-semibold transition-colors"
        >
          Ir al Dashboard
        </Link>
      </div>
    );
  }

  return (
    <div className="w-full md:w-[360px] rounded-xl border border-[#E2E8F0] bg-white p-6">
      <h2 className="font-heading text-xl font-bold text-[#0F172A] mb-1.5">
        Accede a PulseBoard AI
      </h2>
      <p className="text-sm text-[#475569] mb-5 leading-relaxed">
        Explora al instante con datos realistas en Modo Demo o conecta tu cuenta oficial de Meta.
      </p>

      <div className="flex flex-col gap-3">
        <button
          type="button"
          onClick={handleDemoLogin}
          disabled={isDemoLoading}
          className="w-full inline-flex items-center justify-center gap-2 px-4 py-3 rounded-lg bg-[#1E3A8A] hover:bg-[#1D4ED8] text-white text-sm font-semibold transition-colors disabled:opacity-60 cursor-pointer"
        >
          <span>{isDemoLoading ? "Entrando en Modo Demo..." : "Entrar en Modo Demo"}</span>
        </button>

        {demoError && (
          <p className="text-xs text-[#B91C1C] bg-red-50 border border-red-200 rounded-lg px-3 py-2 font-medium">
            {demoError}
          </p>
        )}

        <div className="flex items-center gap-3 my-1">
          <span className="h-px flex-1 bg-[#E2E8F0]" />
          <span className="text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
            o conecta Meta
          </span>
          <span className="h-px flex-1 bg-[#E2E8F0]" />
        </div>

        <label className="flex items-start gap-2.5 text-xs text-[#475569] cursor-pointer select-none">
          <input
            type="checkbox"
            checked={acceptedTerms}
            onChange={(e) => setAcceptedTerms(e.target.checked)}
            className="mt-0.5 rounded border-[#CBD5E1] text-[#1D4ED8] focus:ring-[#1D4ED8]"
          />
          <span>
            Acepto los{" "}
            <Link href="/terminos" className="text-[#1D4ED8] hover:underline font-medium">
              Términos de Servicio
            </Link>{" "}
            y el{" "}
            <Link href="/privacidad" className="text-[#1D4ED8] hover:underline font-medium">
              Aviso de Privacidad
            </Link>
            .
          </span>
        </label>

        <FacebookLoginButton disabled={!acceptedTerms} />
      </div>

      <p className="mt-5 pt-4 border-t border-[#E2E8F0] text-xs text-[#64748B] leading-relaxed">
        El Modo Demo funciona con SQLite local, sin credenciales de Meta ni API keys pagadas.
      </p>
    </div>
  );
}
