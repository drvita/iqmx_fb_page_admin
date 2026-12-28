import { cookies } from "next/headers";
import { NextResponse } from "next/server";
import { getApiBaseUrl } from "@/shared/lib/api";

export async function POST(
  request: Request,
  context: { params: Promise<{ pageId: string }> }
) {
  const { pageId } = await context.params;
  const cookieStore = await cookies();
  const token = cookieStore.get("session_token")?.value;

  if (!token) {
    return NextResponse.json({ detail: "Sesión expirada." }, { status: 401 });
  }

  const headers: Record<string, string> = {
    Authorization: `Bearer ${token}`,
    "Content-Type": "application/json",
  };

  const provider = request.headers.get("X-AI-Provider");
  const apiKey = request.headers.get("X-AI-Api-Key");
  if (provider) headers["X-AI-Provider"] = provider;
  if (apiKey) headers["X-AI-Api-Key"] = apiKey;

  try {
    const upstream = await fetch(`${getApiBaseUrl()}/api/v1/reports/${pageId}`, {
      method: "POST",
      headers,
    });
    const data = await upstream.json();
    return NextResponse.json(data, { status: upstream.status });
  } catch {
    return NextResponse.json(
      { detail: "Error de conexión con la API de reportes." },
      { status: 502 }
    );
  }
}
