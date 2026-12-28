import React from "react";
import type { AlertInfo } from "@/shared/lib/types";

const ALERT_STYLES: Record<
  AlertInfo["type"],
  { border: string; bg: string; badge: string; label: string }
> = {
  danger: {
    border: "border-red-200",
    bg: "bg-red-50/60",
    badge: "bg-[#B91C1C] text-white",
    label: "Crítica",
  },
  warning: {
    border: "border-amber-200",
    bg: "bg-amber-50/60",
    badge: "bg-[#B45309] text-white",
    label: "Atención",
  },
  info: {
    border: "border-blue-200",
    bg: "bg-blue-50/60",
    badge: "bg-[#1E3A8A] text-white",
    label: "Info",
  },
};

export function PerformanceDiagnostics({ alerts }: { alerts: AlertInfo[] }) {
  if (!alerts.length) {
    return null;
  }

  return (
    <section
      aria-label="Diagnóstico de rendimiento"
      className="rounded-xl border border-[#E2E8F0] bg-white p-4 sm:p-5"
    >
      <div className="flex items-center justify-between mb-3">
        <h2 className="font-heading text-sm font-bold text-[#0F172A]">
          Diagnóstico automático ({alerts.length})
        </h2>
        <span className="text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
          Reglas 28 días
        </span>
      </div>
      <div className="flex flex-col gap-2.5">
        {alerts.map((alert) => {
          const style = ALERT_STYLES[alert.type];
          return (
            <div
              key={`${alert.code}-${alert.id ?? "eval"}`}
              className={`rounded-lg border ${style.border} ${style.bg} p-3 flex flex-col sm:flex-row sm:items-start gap-2.5`}
            >
              <span
                className={`inline-flex self-start items-center px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider shrink-0 ${style.badge}`}
              >
                {style.label}
              </span>
              <div className="min-w-0">
                <p className="text-sm font-semibold text-[#0F172A] leading-snug">
                  {alert.title}
                </p>
                <p className="text-xs text-[#475569] mt-0.5 leading-relaxed">
                  {alert.message}
                </p>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
