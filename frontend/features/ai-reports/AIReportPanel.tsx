"use client";

import React, { useState, useSyncExternalStore } from "react";
import { AIProviderModal } from "@/features/ai-reports/AIProviderModal";
import { StatusBadge } from "@/shared/components/StatusBadge";
import { getBYOKConfig, type BYOKConfig } from "@/shared/lib/byok";
import type { AIProvider, AIReport } from "@/shared/lib/types";

interface AIReportPanelProps {
  pageId: number;
  initialReports: AIReport[];
}

const PROVIDER_LABELS: Record<AIReport["provider"], string> = {
  mock: "Mock (Demo)",
  gemini: "Gemini BYOK",
  openai: "OpenAI BYOK",
};

const subscribeNoop = () => () => {};

export function AIReportPanel({ pageId, initialReports }: AIReportPanelProps) {
  const [reports, setReports] = useState<AIReport[]>(initialReports);
  const [overrideConfig, setOverrideConfig] = useState<BYOKConfig | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const storedProvider = useSyncExternalStore<AIProvider>(
    subscribeNoop,
    () => getBYOKConfig().provider,
    () => "mock"
  );
  const config: BYOKConfig = overrideConfig ?? {
    provider: storedProvider,
    apiKey: "",
  };
  const setConfig = (next: BYOKConfig) => setOverrideConfig(next);

  const latestReport = reports[0] ?? null;

  const handleGenerate = async () => {
    setError(null);
    setIsGenerating(true);
    try {
      const activeConfig = getBYOKConfig();
      const headers: Record<string, string> = {
        "Content-Type": "application/json",
        "X-AI-Provider": activeConfig.provider,
      };
      if (activeConfig.provider !== "mock" && activeConfig.apiKey) {
        headers["X-AI-Api-Key"] = activeConfig.apiKey;
      }

      const response = await fetch(`/api/reports/${pageId}`, {
        method: "POST",
        headers,
      });

      const body = await response.json();
      if (!response.ok) {
        throw new Error(body?.detail || "No se pudo generar el reporte IA.");
      }

      setReports((prev) => [body as AIReport, ...prev]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error inesperado al generar el reporte.");
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <section
      aria-label="Reporte estratégico IA"
      className="rounded-xl border border-[#E2E8F0] bg-white p-4 sm:p-5"
    >
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-[#E2E8F0]">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h2 className="font-heading text-base font-bold text-[#0F172A]">
              Reporte Estratégico IA
            </h2>
            <StatusBadge variant={config.provider === "mock" ? "primary" : "success"}>
              {PROVIDER_LABELS[config.provider]}
            </StatusBadge>
          </div>
          <p className="text-xs text-[#64748B] mt-1">
            Resumen ejecutivo, hallazgos clave y 3 acciones recomendadas para los próximos 28 días.
          </p>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <button
            type="button"
            onClick={() => setIsModalOpen(true)}
            className="px-3 py-2 rounded-lg border border-[#E2E8F0] bg-white hover:bg-slate-50 text-xs font-semibold text-[#0F172A] cursor-pointer whitespace-nowrap"
          >
            Configurar IA
          </button>
          <button
            type="button"
            onClick={handleGenerate}
            disabled={isGenerating}
            className="px-3.5 py-2 rounded-lg bg-[#1E3A8A] hover:bg-[#1D4ED8] text-white text-xs font-semibold transition-colors disabled:opacity-60 cursor-pointer whitespace-nowrap"
          >
            {isGenerating ? "Generando..." : "Generar reporte IA"}
          </button>
        </div>
      </div>

      {error && (
        <div className="mt-4 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-[#B91C1C] font-medium">
          {error}
        </div>
      )}

      {!latestReport ? (
        <div className="mt-4 rounded-lg border border-dashed border-[#CBD5E1] bg-[#F8FAFC] p-6 text-center">
          <p className="text-sm font-medium text-[#475569]">
            Aún no has generado un reporte estratégico para esta página.
          </p>
          <p className="text-xs text-[#64748B] mt-1">
            Pulsa &ldquo;Generar reporte IA&rdquo; para obtener un diagnóstico inmediato.
          </p>
        </div>
      ) : (
        <div className="mt-4 flex flex-col gap-4">
          <div className="rounded-lg border border-blue-200 bg-blue-50/50 p-4">
            <div className="flex items-center justify-between gap-2 mb-1.5 flex-wrap">
              <span className="text-[11px] font-bold uppercase tracking-wider text-[#1E3A8A]">
                Resumen ejecutivo
              </span>
              <span className="text-[11px] text-[#64748B] tabular-nums">
                {new Date(latestReport.created_at).toLocaleString("es-MX", {
                  day: "2-digit",
                  month: "short",
                  hour: "2-digit",
                  minute: "2-digit",
                })}
              </span>
            </div>
            <p className="text-sm text-[#0F172A] leading-relaxed">
              {latestReport.executive_summary}
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-4">
              <h3 className="text-xs font-bold uppercase tracking-wider text-[#475569] mb-2.5">
                Hallazgos clave
              </h3>
              <ul className="flex flex-col gap-2">
                {latestReport.key_findings.map((finding, idx) => (
                  <li key={idx} className="text-sm text-[#0F172A] flex items-start gap-2 leading-snug">
                    <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-[#1E3A8A] shrink-0" />
                    <span>{finding}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-4">
              <h3 className="text-xs font-bold uppercase tracking-wider text-[#15803D] mb-2.5">
                3 Recomendaciones accionables
              </h3>
              <ol className="flex flex-col gap-2">
                {latestReport.recommendations.map((rec, idx) => (
                  <li key={idx} className="text-sm text-[#0F172A] flex items-start gap-2 leading-snug">
                    <span className="inline-flex items-center justify-center w-5 h-5 rounded bg-[#15803D] text-white text-[11px] font-bold shrink-0 tabular-nums">
                      {idx + 1}
                    </span>
                    <span>{rec}</span>
                  </li>
                ))}
              </ol>
            </div>
          </div>
        </div>
      )}

      <AIProviderModal
        isOpen={isModalOpen}
        initialConfig={config}
        onClose={() => setIsModalOpen(false)}
        onSave={setConfig}
      />
    </section>
  );
}
