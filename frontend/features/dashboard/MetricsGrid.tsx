import React from "react";

interface MetricsGridProps {
  followers: number;
  followersChange: number;
  reach: number;
  reachChange: number;
  engagement: number;
  engagementChange: number;
  newPostsCount: number;
  newPostsChange: number;
}

function formatDelta(value: number, suffix = "%") {
  const isPositive = value > 0;
  const isNegative = value < 0;
  const colorClass = isPositive
    ? "text-[#15803D] bg-emerald-50 border-emerald-200"
    : isNegative
    ? "text-[#B91C1C] bg-red-50 border-red-200"
    : "text-[#475569] bg-slate-100 border-slate-200";
  const prefix = isPositive ? "+" : "";
  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-semibold border tabular-nums ${colorClass}`}
    >
      {prefix}
      {value}
      {suffix}
    </span>
  );
}

export function MetricsGrid({
  followers,
  followersChange,
  reach,
  reachChange,
  engagement,
  engagementChange,
  newPostsCount,
  newPostsChange,
}: MetricsGridProps) {
  const items = [
    {
      label: "Seguidores",
      value: followers.toLocaleString("es-MX"),
      delta: formatDelta(followersChange, "%"),
      helper: "Total acumulado",
    },
    {
      label: "Alcance (28d)",
      value: reach.toLocaleString("es-MX"),
      delta: formatDelta(reachChange, "%"),
      helper: "Ventana móvil",
    },
    {
      label: "Interacciones (28d)",
      value: engagement.toLocaleString("es-MX"),
      delta: formatDelta(engagementChange, "%"),
      helper: "Reacciones y comentarios",
    },
    {
      label: "Publicaciones (28d)",
      value: newPostsCount.toLocaleString("es-MX"),
      delta: formatDelta(newPostsChange, ""),
      helper: "vs. ciclo previo",
    },
  ];

  return (
    <section aria-label="Métricas clave" className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
      {items.map((item) => (
        <div
          key={item.label}
          className="rounded-xl border border-[#E2E8F0] bg-white p-4 flex flex-col justify-between min-h-[108px]"
        >
          <div className="flex items-start justify-between gap-2">
            <span className="text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
              {item.label}
            </span>
          </div>
          <div className="mt-3 flex items-baseline justify-between gap-2 flex-wrap">
            <span className="font-heading text-2xl sm:text-3xl font-bold text-[#0F172A] tabular-nums tracking-tight">
              {item.value}
            </span>
            {item.delta}
          </div>
          <span className="mt-1.5 text-[11px] text-[#64748B]">{item.helper}</span>
        </div>
      ))}
    </section>
  );
}
