"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { syncPagesAction } from "@/features/dashboard/actions";

export function SyncButton({ pageId, label = "Sincronizar" }: { pageId?: number; label?: string }) {
  const router = useRouter();
  const [isSyncing, setIsSyncing] = useState(false);
  const [statusMessage, setStatusMessage] = useState<{
    type: "success" | "error";
    text: string;
  } | null>(null);

  const handleSync = async () => {
    setIsSyncing(true);
    setStatusMessage(null);
    const result = await syncPagesAction(pageId);
    setIsSyncing(false);

    if (result.success) {
      setStatusMessage({
        type: "success",
        text: `${result.data.synced_pages} página(s) sincronizada(s)`,
      });
      router.refresh();
    } else {
      setStatusMessage({ type: "error", text: result.error });
    }
  };

  return (
    <div className="flex flex-col items-end gap-1.5">
      <button
        type="button"
        onClick={handleSync}
        disabled={isSyncing}
        className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-[#1D4ED8] hover:bg-[#1E40AF] text-white text-xs font-semibold transition-colors disabled:opacity-60 cursor-pointer whitespace-nowrap"
      >
        <svg
          className={`w-3.5 h-3.5 stroke-current fill-none ${isSyncing ? "animate-spin" : ""}`}
          viewBox="0 0 24 24"
          strokeWidth="2.2"
          strokeLinecap="round"
          strokeLinejoin="round"
          aria-hidden="true"
        >
          <polyline points="23 4 23 10 17 10" />
          <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10" />
        </svg>
        <span>{isSyncing ? "Sincronizando..." : label}</span>
      </button>
      {statusMessage && (
        <span
          className={`text-[11px] font-medium ${
            statusMessage.type === "success" ? "text-[#15803D]" : "text-[#B91C1C]"
          }`}
        >
          {statusMessage.text}
        </span>
      )}
    </div>
  );
}
