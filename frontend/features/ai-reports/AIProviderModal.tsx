"use client";

import React, { useState } from "react";
import { saveBYOKConfig, type BYOKConfig } from "@/shared/lib/byok";
import type { AIProvider } from "@/shared/lib/types";

interface AIProviderModalProps {
  isOpen: boolean;
  initialConfig: BYOKConfig;
  onClose: () => void;
  onSave: (config: BYOKConfig) => void;
}

const PROVIDERS: { id: AIProvider; label: string; description: string }[] = [
  {
    id: "mock",
    label: "Mock (Demo)",
    description: "Genera reportes deterministas sin red ni API key.",
  },
  {
    id: "gemini",
    label: "Google Gemini",
    description: "Usa tu propia API Key de Google AI Studio (BYOK en sesión).",
  },
  {
    id: "openai",
    label: "OpenAI",
    description: "Usa tu propia API Key de OpenAI (BYOK en sesión).",
  },
];

export function AIProviderModal({
  isOpen,
  initialConfig,
  onClose,
  onSave,
}: AIProviderModalProps) {
  const [provider, setProvider] = useState<AIProvider>(initialConfig.provider);
  const [apiKey, setApiKey] = useState<string>(initialConfig.apiKey);

  if (!isOpen) {
    return null;
  }

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    const nextConfig: BYOKConfig = {
      provider,
      apiKey: provider === "mock" ? "" : apiKey.trim(),
    };
    saveBYOKConfig(nextConfig);
    onSave(nextConfig);
    onClose();
  };

  return (
    <div
      className="fixed inset-0 z-50 bg-slate-900/40 flex items-center justify-center p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="ai-provider-modal-title"
    >
      <div className="w-full max-w-md rounded-xl border border-[#E2E8F0] bg-white p-6">
        <div className="flex items-start justify-between gap-4 mb-4">
          <div>
            <h3
              id="ai-provider-modal-title"
              className="font-heading text-lg font-bold text-[#0F172A]"
            >
              Configurar proveedor IA (BYOK)
            </h3>
            <p className="text-xs text-[#475569] mt-1">
              Tu clave se guarda únicamente en <code className="font-mono">sessionStorage</code> y
              nunca se persiste en la base de datos.
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Cerrar modal"
            className="text-[#64748B] hover:text-[#0F172A] text-lg font-bold px-2 cursor-pointer"
          >
            ×
          </button>
        </div>

        <form onSubmit={handleSave} className="flex flex-col gap-4">
          <div className="flex flex-col gap-2">
            {PROVIDERS.map((item) => {
              const selected = provider === item.id;
              return (
                <label
                  key={item.id}
                  className={`flex items-start gap-3 p-3 rounded-lg border cursor-pointer transition-colors ${
                    selected
                      ? "border-[#1E3A8A] bg-blue-50/50"
                      : "border-[#E2E8F0] bg-white hover:bg-slate-50"
                  }`}
                >
                  <input
                    type="radio"
                    name="ai-provider"
                    value={item.id}
                    checked={selected}
                    onChange={() => setProvider(item.id)}
                    className="mt-0.5 text-[#1E3A8A] focus:ring-[#1E3A8A]"
                  />
                  <div>
                    <span className="block text-sm font-semibold text-[#0F172A]">
                      {item.label}
                    </span>
                    <span className="block text-xs text-[#475569] mt-0.5">
                      {item.description}
                    </span>
                  </div>
                </label>
              );
            })}
          </div>

          {provider !== "mock" && (
            <div className="flex flex-col gap-1.5">
              <label
                htmlFor="byok-api-key"
                className="text-xs font-semibold uppercase tracking-wider text-[#475569]"
              >
                API Key ({provider === "gemini" ? "Gemini" : "OpenAI"})
              </label>
              <input
                id="byok-api-key"
                type="password"
                autoComplete="off"
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                placeholder={
                  provider === "gemini" ? "AIza..." : "sk-..."
                }
                className="w-full rounded-lg border border-[#CBD5E1] bg-white px-3 py-2 text-sm text-[#0F172A] focus:outline-none focus:border-[#1E3A8A]"
              />
              <span className="text-[11px] text-[#64748B]">
                Se elimina automáticamente al cerrar la pestaña del navegador.
              </span>
            </div>
          )}

          <div className="flex items-center justify-end gap-2 pt-2 border-t border-[#E2E8F0]">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 rounded-lg border border-[#E2E8F0] bg-white hover:bg-slate-50 text-xs font-semibold text-[#475569] cursor-pointer"
            >
              Cancelar
            </button>
            <button
              type="submit"
              className="px-4 py-2 rounded-lg bg-[#1E3A8A] hover:bg-[#1D4ED8] text-white text-xs font-semibold cursor-pointer"
            >
              Guardar en sesión
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
