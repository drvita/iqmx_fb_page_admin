"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { loginWithFacebookAction } from "@/features/auth/actions";

interface FBResponse {
  status: string;
  authResponse?: {
    accessToken: string;
    expiresIn: number;
    signedRequest: string;
    userID: string;
  };
}

interface FBInstance {
  init: (opts: { appId: string; cookie: boolean; xfbml: boolean; version: string }) => void;
  login: (
    callback: (response: FBResponse) => void,
    opts: { scope: string }
  ) => void;
}

declare global {
  interface Window {
    FB?: FBInstance;
    fbAsyncInit?: () => void;
  }
}

export function FacebookLoginButton({ disabled = false }: { disabled?: boolean }) {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const appId = process.env.NEXT_PUBLIC_FB_APP_ID || "";
  const apiVersion = process.env.NEXT_PUBLIC_FB_API_VERSION || "v25.0";

  useEffect(() => {
    if (!appId || typeof window === "undefined" || window.FB) return;

    window.fbAsyncInit = function () {
      window.FB?.init({
        appId,
        cookie: true,
        xfbml: true,
        version: apiVersion,
      });
    };

    const script = document.createElement("script");
    script.src = "https://connect.facebook.net/es_LA/sdk.js";
    script.async = true;
    script.defer = true;
    document.body.appendChild(script);
  }, [appId, apiVersion]);

  const handleClick = () => {
    setError(null);
    if (!appId) {
      setError("Facebook Login no está configurado en este entorno. Usa Modo Demo.");
      return;
    }
    if (!window.FB) {
      setError("SDK de Facebook aún cargando. Intenta de nuevo en un segundo.");
      return;
    }

    setIsLoading(true);
    window.FB.login(
      async (response) => {
        if (!response.authResponse) {
          setIsLoading(false);
          return;
        }
        const result = await loginWithFacebookAction(response.authResponse);
        if (result.success) {
          router.push("/dashboard");
          router.refresh();
        } else {
          setError(result.error);
          setIsLoading(false);
        }
      },
      { scope: "public_profile,email,pages_show_list,pages_read_engagement,read_insights" }
    );
  };

  return (
    <div className="flex flex-col gap-2 w-full">
      <button
        type="button"
        onClick={handleClick}
        disabled={disabled || isLoading}
        className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg border border-[#E2E8F0] bg-white hover:bg-slate-50 text-[#0F172A] text-sm font-semibold transition-colors disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer"
      >
        <svg className="w-4 h-4 fill-[#1D4ED8]" viewBox="0 0 24 24" aria-hidden="true">
          <path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z" />
        </svg>
        <span>{isLoading ? "Conectando..." : "Continuar con Facebook"}</span>
      </button>
      {error && <p className="text-xs text-[#B91C1C] font-medium">{error}</p>}
    </div>
  );
}
