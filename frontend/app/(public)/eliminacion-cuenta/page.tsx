import React from "react";
import Link from "next/link";

export const metadata = {
  title: "Eliminación de Datos — PulseBoard AI",
};

export default function EliminacionCuentaPage() {
  return (
    <main className="max-w-3xl mx-auto px-4 sm:px-6 py-12">
      <Link href="/" className="dash-btn-back">
        ← Volver al inicio
      </Link>
      <article className="rounded-xl border border-[#E2E8F0] bg-white p-6 sm:p-8 flex flex-col gap-4">
        <h1 className="font-heading text-2xl font-extrabold text-[#0F172A]">
          Eliminación de Datos
        </h1>
        <p className="text-sm text-[#475569] leading-relaxed">
          Al cerrar sesión se elimina la cookie de autenticación. Al cerrar la pestaña del navegador
          se destruye automáticamente cualquier API Key BYOK almacenada en{" "}
          <code className="font-mono">sessionStorage</code>.
        </p>
        <p className="text-sm text-[#475569] leading-relaxed">
          Para eliminar datos persistidos en tu instancia local de PulseBoard AI, borra el archivo{" "}
          <code className="font-mono">pulseboard.sqlite</code> o solicita al administrador de tu
          despliegue la eliminación de tu registro de usuario (el borrado en cascada elimina
          páginas, posts, alertas y reportes asociados).
        </p>
      </article>
    </main>
  );
}
