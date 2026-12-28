import { cookies } from "next/headers";

interface ApiOptions extends Omit<RequestInit, "body"> {
  body?: unknown;
  token?: string;
}

export function getApiBaseUrl(): string {
  const configured = process.env.API_URL || process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
  return configured.replace(/\/+$/, "");
}

/**
 * Typed server-to-server HTTP client targeting PulseBoard AI FastAPI `/api/v1/*`.
 * Automatically attaches the JWT from the HttpOnly `session_token` cookie when available.
 */
export async function apiClient<T = unknown>(
  path: string,
  options: ApiOptions = {}
): Promise<T> {
  const cleanPath = path.startsWith("/") ? path : `/${path}`;
  const fullUrl = `${getApiBaseUrl()}/api/v1${cleanPath}`;

  const { body, headers = {}, token: explicitToken, ...rest } = options;

  let token = explicitToken;
  if (!token) {
    try {
      const cookieStore = await cookies();
      token = cookieStore.get("session_token")?.value;
    } catch {
      token = undefined;
    }
  }

  const mergedHeaders: Record<string, string> = {
    "Content-Type": "application/json",
    ...(headers as Record<string, string>),
  };

  if (token) {
    mergedHeaders["Authorization"] = `Bearer ${token}`;
  }

  const response = await fetch(fullUrl, {
    ...rest,
    headers: mergedHeaders,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;
    try {
      const errBody = await response.json();
      if (errBody && typeof errBody.detail === "string") {
        detail = errBody.detail;
      }
    } catch {
      // keep status text
    }
    throw new Error(detail);
  }

  if (response.status === 204) {
    return null as T;
  }

  return (await response.json()) as T;
}
