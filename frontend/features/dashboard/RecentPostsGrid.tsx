import React from "react";
import { StatusBadge } from "@/shared/components/StatusBadge";
import type { PostInfo } from "@/shared/lib/types";

const RATING_VARIANT: Record<
  PostInfo["rating_status"],
  "success" | "warning" | "danger" | "primary"
> = {
  excellent: "success",
  moderate: "warning",
  poor: "danger",
  recent: "primary",
};

function formatDate(raw: string | null): string {
  if (!raw) return "Sin fecha";
  try {
    return new Date(raw).toLocaleDateString("es-MX", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
  } catch {
    return "Sin fecha";
  }
}

export function RecentPostsGrid({ posts }: { posts: PostInfo[] }) {
  return (
    <section aria-label="Publicaciones recientes" className="flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <h2 className="font-heading text-sm font-bold text-[#0F172A]">
          Publicaciones recientes ({posts.length})
        </h2>
        <span className="text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
          Rendimiento individual
        </span>
      </div>

      {posts.length === 0 ? (
        <div className="rounded-xl border border-dashed border-[#CBD5E1] bg-white p-8 text-center">
          <p className="text-sm text-[#64748B]">
            Aún no hay publicaciones sincronizadas para esta página.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
          {posts.map((post) => (
            <article
              key={post.id}
              className="rounded-xl border border-[#E2E8F0] bg-white p-4 flex flex-col justify-between gap-3"
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-2.5">
                  <span className="text-xs font-medium text-[#64748B] tabular-nums">
                    {formatDate(post.created_time)}
                  </span>
                  <StatusBadge variant={RATING_VARIANT[post.rating_status]}>
                    {post.rating_label}
                  </StatusBadge>
                </div>
                <p className="text-sm text-[#0F172A] leading-relaxed line-clamp-3">
                  {post.message || "Publicación sin texto"}
                </p>
              </div>

              <div className="grid grid-cols-4 gap-2 pt-3 border-t border-[#E2E8F0] text-center">
                <div>
                  <span className="block text-[10px] font-semibold uppercase text-[#64748B]">
                    Reacc.
                  </span>
                  <span className="text-sm font-bold text-[#0F172A] tabular-nums">
                    {post.reactions_count.toLocaleString("es-MX")}
                  </span>
                </div>
                <div>
                  <span className="block text-[10px] font-semibold uppercase text-[#64748B]">
                    Coment.
                  </span>
                  <span className="text-sm font-bold text-[#0F172A] tabular-nums">
                    {post.comments_count.toLocaleString("es-MX")}
                  </span>
                </div>
                <div>
                  <span className="block text-[10px] font-semibold uppercase text-[#64748B]">
                    Comp.
                  </span>
                  <span className="text-sm font-bold text-[#0F172A] tabular-nums">
                    {post.shares_count.toLocaleString("es-MX")}
                  </span>
                </div>
                <div>
                  <span className="block text-[10px] font-semibold uppercase text-[#1E3A8A]">
                    Total
                  </span>
                  <span className="text-sm font-bold text-[#1E3A8A] tabular-nums">
                    {post.total_interactions.toLocaleString("es-MX")}
                  </span>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
