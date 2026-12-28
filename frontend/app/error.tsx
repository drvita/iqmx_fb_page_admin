"use client";

import React from "react";

export default function ErrorPage({
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div className="min-h-screen bg-[#F8FAFC] flex items-center justify-center p-6">
      <div className="rounded-xl border border-[#E2E8F0] bg-white p-8 max-w-md text-center">
        <h1 className="font-heading text-xl font-bold text-[#0F172A] mb-2">
          Ocurrió un error inesperado
        </h1>
        <p className="text-sm text-[#475569] mb-5">
          Intenta recargar la vista para continuar trabajando en PulseBoard AI.
        </p>
        <button
          type="button"
          onClick={reset}
          className="px-4 py-2 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white text-sm font-semibold cursor-pointer"
        >
          Reintentar
        </button>
      </div>
    </div>
  );
}
