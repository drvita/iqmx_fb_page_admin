import React from "react";
import Link from "next/link";

interface ErrorStateProps {
  title?: string;
  message?: string;
  backHref?: string;
  backLabel?: string;
}

export function ErrorState({
  title = "No pudimos cargar los datos de la página",
  message = "Verifica tu sesión o intenta sincronizar nuevamente para actualizar las métricas.",
  backHref = "/dashboard",
  backLabel = "Volver al dashboard",
}: ErrorStateProps) {
  return (
    <div className="rounded-xl border border-red-200 bg-white p-6 text-center max-w-lg mx-auto">
      <div className="w-10 h-10 rounded-lg bg-red-50 border border-red-200 text-[#B91C1C] flex items-center justify-center mx-auto mb-3 font-bold">
        !
      </div>
      <h2 className="text-base font-bold text-[#0F172A] mb-2">{title}</h2>
      <p className="text-sm text-[#475569] mb-5">{message}</p>
      <Link
        href={backHref}
        className="inline-flex items-center justify-center px-4 py-2 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white text-sm font-semibold transition-colors"
      >
        {backLabel}
      </Link>
    </div>
  );
}
