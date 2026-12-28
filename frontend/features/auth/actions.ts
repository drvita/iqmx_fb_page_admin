"use server";

import { cookies } from "next/headers";
import { apiClient } from "@/shared/lib/api";
import type { AuthTokenResponse } from "@/shared/lib/types";

export interface FacebookAuthData {
  accessToken: string;
  expiresIn?: number;
  signedRequest?: string;
  userID?: string;
}

async function persistSessionCookie(token: string) {
  const cookieStore = await cookies();
  const expireDays = parseInt(process.env.JWT_EXPIRE_DAYS || "7", 10);
  cookieStore.set("session_token", token, {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    maxAge: 60 * 60 * 24 * expireDays,
    path: "/",
    sameSite: "lax",
  });
}

export async function loginDemoAction() {
  try {
    const data = await apiClient<AuthTokenResponse>("/auth/demo", {
      method: "POST",
    });
    await persistSessionCookie(data.access_token);
    return { success: true as const, user: data.user };
  } catch (error) {
    const message =
      error instanceof Error ? error.message : "No se pudo iniciar el Modo Demo.";
    return { success: false as const, error: message };
  }
}

export async function loginWithFacebookAction(authData: FacebookAuthData) {
  try {
    const data = await apiClient<AuthTokenResponse>("/auth/facebook", {
      method: "POST",
      body: { access_token: authData.accessToken },
    });
    await persistSessionCookie(data.access_token);
    return { success: true as const, user: data.user };
  } catch (error) {
    const message =
      error instanceof Error ? error.message : "No se pudo autenticar con Facebook.";
    return { success: false as const, error: message };
  }
}

export async function logoutAction() {
  const cookieStore = await cookies();
  cookieStore.delete("session_token");
  return { success: true as const };
}
