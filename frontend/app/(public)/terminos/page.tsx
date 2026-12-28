import React from "react";
import Link from "next/link";

export const metadata = {
  title: "Términos de Servicio — PulseBoard AI",
};

export default function TerminosPage() {
  return (
    <main className="max-w-3xl mx-auto px-4 sm:px-6 py-12">
      <Link href="/" className="dash-btn-back">
        ← Volver al inicio
      </Link>
      <article className="rounded-xl border border-[#E2E8F0] bg-white p-6 sm:p-8 flex flex-col gap-4">
        <h1 className="font-heading text-2xl font-extrabold text-[#0F172A]">
          Términos de Servicio
        </h1>
        <p className="text-sm text-[#475569] leading-relaxed">
          PulseBoard AI se distribuye bajo licencia <strong>Apache 2.0</strong>, permitiendo su uso,
          modificación y despliegue comercial conforme a los términos de dicha licencia.
        </p>
        <p className="text-sm text-[#475569] leading-relaxed">
          El usuario es responsable de las credenciales y API Keys (BYOK) que decida configurar en
          su sesión, así como de cumplir las políticas de las plataformas conectadas (como Meta
          Graph API).
        </p>
      </article>
    </main>
  );
}
