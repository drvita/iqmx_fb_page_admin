import React from "react";
import Link from "next/link";

export default function NotFound() {
  return (
    <div className="min-h-screen bg-[#F8FAFC] flex items-center justify-center p-6">
      <div className="rounded-xl border border-[#E2E8F0] bg-white p-8 max-w-md text-center">
        <p className="font-heading text-4xl font-extrabold text-[#1E3A8A] mb-2 tabular-nums">404</p>
        <h1 className="font-heading text-lg font-bold text-[#0F172A] mb-2">
          Página no encontrada
        </h1>
        <p className="text-sm text-[#475569] mb-5">
          La ruta que buscas no existe o fue movida dentro de PulseBoard AI.
        </p>
        <Link
          href="/"
          className="inline-flex items-center justify-center px-4 py-2 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white text-sm font-semibold"
        >
          Volver al inicio
        </Link>
      </div>
    </div>
  );
}
