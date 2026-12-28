import type { AIProvider } from "@/shared/lib/types";

const PROVIDER_KEY = "pulseboard_ai_provider";
const API_KEY_KEY = "pulseboard_ai_api_key";

export interface BYOKConfig {
  provider: AIProvider;
  apiKey: string;
}

/**
 * Store BYOK configuration exclusively in sessionStorage (cleared on tab close).
 * Never uses localStorage or persistent cookies.
 */
export function getBYOKConfig(): BYOKConfig {
  if (typeof window === "undefined") {
    return { provider: "mock", apiKey: "" };
  }
  const rawProvider = window.sessionStorage.getItem(PROVIDER_KEY);
  const provider: AIProvider =
    rawProvider === "gemini" || rawProvider === "openai" || rawProvider === "mock"
      ? rawProvider
      : "mock";
  const apiKey = window.sessionStorage.getItem(API_KEY_KEY) || "";
  return { provider, apiKey };
}

export function saveBYOKConfig(config: BYOKConfig): void {
  if (typeof window === "undefined") return;
  window.sessionStorage.setItem(PROVIDER_KEY, config.provider);
  if (config.provider === "mock" || !config.apiKey.trim()) {
    window.sessionStorage.removeItem(API_KEY_KEY);
  } else {
    window.sessionStorage.setItem(API_KEY_KEY, config.apiKey.trim());
  }
}

export function clearBYOKConfig(): void {
  if (typeof window === "undefined") return;
  window.sessionStorage.removeItem(PROVIDER_KEY);
  window.sessionStorage.removeItem(API_KEY_KEY);
}
