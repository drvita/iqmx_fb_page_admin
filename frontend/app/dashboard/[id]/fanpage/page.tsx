import React from "react";
import { cookies } from "next/headers";
import Link from "next/link";
import { redirect } from "next/navigation";
import { AIReportPanel } from "@/features/ai-reports/AIReportPanel";
import { MetricsGrid } from "@/features/dashboard/MetricsGrid";
import { PerformanceDiagnostics } from "@/features/dashboard/PerformanceDiagnostics";
import { RecentPostsGrid } from "@/features/dashboard/RecentPostsGrid";
import { SyncButton } from "@/features/dashboard/SyncButton";
import { ErrorState } from "@/shared/components/ErrorState";
import { StatusBadge } from "@/shared/components/StatusBadge";
import { apiClient } from "@/shared/lib/api";
import type { AIReport, DashboardData } from "@/shared/lib/types";

export default async function FanPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const cookieStore = await cookies();
  const token = cookieStore.get("session_token")?.value;

  if (!token) {
    redirect("/");
  }

  const { id } = await params;
  const pageId = parseInt(id, 10);

  let dashboard: DashboardData | null = null;
  let reports: AIReport[] = [];
  let hasError = false;
  let shouldRedirect = false;

  try {
    dashboard = await apiClient<DashboardData>(`/pages/${pageId}/dashboard`, {
      cache: "no-store",
    });
    reports = await apiClient<AIReport[]>(`/reports/${pageId}`, {
      cache: "no-store",
    });
  } catch (error) {
    const msg = error instanceof Error ? error.message.toLowerCase() : "";
    if (msg.includes("401") || msg.includes("unauthorized") || msg.includes("token")) {
      shouldRedirect = true;
    } else {
      hasError = true;
    }
  }

  if (shouldRedirect) {
    redirect("/");
  }

  return (
    <div className="flex flex-col gap-6 w-full">
      <Link href="/dashboard" className="dash-btn-back mb-0">
        <span aria-hidden="true">←</span>
        <span>Volver a páginas</span>
      </Link>

      {hasError || !dashboard ? (
        <ErrorState />
      ) : (
        <>
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-4 border-b border-[#E2E8F0]">
            <div>
              <div className="flex items-center gap-2 flex-wrap mb-1">
                <h1 className="font-heading text-2xl font-extrabold text-[#0F172A]">
                  {dashboard.page.name}
                </h1>
                <StatusBadge variant="primary">{dashboard.page.platform}</StatusBadge>
              </div>
              <p className="text-xs text-[#64748B]">
                {dashboard.page.category || "Página social"} · Ventana móvil de 28 días
              </p>
            </div>
            <SyncButton pageId={dashboard.page.id} label="Sincronizar" />
          </div>

          <MetricsGrid
            followers={dashboard.page.followers}
            followersChange={dashboard.page.followers_change}
            reach={dashboard.page.reach}
            reachChange={dashboard.page.reach_change}
            engagement={dashboard.page.engagement}
            engagementChange={dashboard.page.engagement_change}
            newPostsCount={dashboard.page.new_posts_count}
            newPostsChange={dashboard.page.new_posts_change}
          />

          <AIReportPanel pageId={dashboard.page.id} initialReports={reports} />

          <PerformanceDiagnostics alerts={dashboard.alerts} />

          <RecentPostsGrid posts={dashboard.posts} />
        </>
      )}
    </div>
  );
}
