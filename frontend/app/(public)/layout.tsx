import React from "react";
import Link from "next/link";

export default function PublicLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen bg-[#F8FAFC] text-[#0F172A] flex flex-col overflow-x-clip">
      <header className="w-full border-b border-[#E2E8F0] bg-white">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2.5">
            <div className="h-9 w-9 rounded-lg bg-[#1E3A8A] flex items-center justify-center text-white font-heading font-extrabold text-sm">
              PB
            </div>
            <div className="flex flex-col leading-none">
              <span className="font-heading text-lg font-extrabold tracking-tight text-[#0F172A]">
                PulseBoard <span className="text-[#1D4ED8]">AI</span>
              </span>
              <span className="text-[10px] font-semibold uppercase tracking-wider text-[#64748B] mt-0.5">
                Social Analytics BI
              </span>
            </div>
          </Link>

          <nav className="hidden sm:flex items-center gap-5 text-xs font-semibold text-[#475569]">
            <Link href="/privacidad" className="hover:text-[#1E3A8A] transition-colors">
              Privacidad
            </Link>
            <Link href="/terminos" className="hover:text-[#1E3A8A] transition-colors">
              Términos
            </Link>
          </nav>
        </div>
      </header>

      <div className="flex-1 w-full">{children}</div>

      <footer className="w-full border-t border-[#E2E8F0] bg-white mt-12">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-8 text-center text-xs text-[#64748B]">
          <div className="flex flex-wrap justify-center gap-x-5 gap-y-2 mb-3 font-semibold text-[#475569]">
            <Link href="/privacidad" className="hover:text-[#1E3A8A]">
              Aviso de Privacidad
            </Link>
            <Link href="/terminos" className="hover:text-[#1E3A8A]">
              Términos de Servicio
            </Link>
            <Link href="/eliminacion-cuenta" className="hover:text-[#1E3A8A]">
              Eliminación de Datos
            </Link>
          </div>
          <p>&copy; {new Date().getFullYear()} PulseBoard AI — Licencia Apache 2.0.</p>
        </div>
      </footer>
    </div>
  );
}
