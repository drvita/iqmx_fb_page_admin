import React from "react";
import Link from "next/link";

export const metadata = {
  title: "Aviso de Privacidad — PulseBoard AI",
};

export default function PrivacidadPage() {
  return (
    <main className="max-w-3xl mx-auto px-4 sm:px-6 py-12">
      <Link href="/" className="dash-btn-back">
        ← Volver al inicio
      </Link>
      <article className="rounded-xl border border-[#E2E8F0] bg-white p-6 sm:p-8 flex flex-col gap-4">
        <h1 className="font-heading text-2xl font-extrabold text-[#0F172A]">
          Aviso de Privacidad
        </h1>
        <p className="text-sm text-[#475569] leading-relaxed">
          PulseBoard AI procesa únicamente las métricas y publicaciones necesarias para generar
          diagnósticos y reportes estratégicos de las páginas que el usuario conecta.
        </p>
        <p className="text-sm text-[#475569] leading-relaxed">
          Cuando utilizas proveedores externos de IA mediante <strong>BYOK (Bring Your Own Key)</strong>,
          tu API Key se almacena exclusivamente en <code className="font-mono">sessionStorage</code>{" "}
          del navegador, se envía por cabecera <code className="font-mono">X-AI-Api-Key</code> y
          nunca se persiste en base de datos ni se registra en logs del servidor.
        </p>
        <p className="text-sm text-[#475569] leading-relaxed">
          En Modo Demo, toda la información mostrada corresponde a datos ficticios generados para
          evaluación local.
        </p>
      </article>
    </main>
  );
}
