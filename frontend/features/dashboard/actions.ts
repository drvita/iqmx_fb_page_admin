"use server";

import { revalidatePath } from "next/cache";
import { apiClient } from "@/shared/lib/api";
import type { SyncPagesResponse } from "@/shared/lib/types";

export async function syncPagesAction(pageId?: number) {
  try {
    const data = await apiClient<SyncPagesResponse>("/pages/sync", {
      method: "POST",
      body: { days: 28 },
    });
    revalidatePath("/dashboard");
    if (pageId) {
      revalidatePath(`/dashboard/${pageId}/fanpage`);
    }
    return { success: true as const, data };
  } catch (error) {
    const message =
      error instanceof Error ? error.message : "Error al sincronizar datos.";
    return { success: false as const, error: message };
  }
}
