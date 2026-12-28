import React from "react";

interface BadgeProps {
  variant?: "neutral" | "primary" | "success" | "warning" | "danger";
  children: React.ReactNode;
  className?: string;
}

const VARIANT_CLASSES: Record<NonNullable<BadgeProps["variant"]>, string> = {
  neutral: "bg-slate-100 text-slate-700 border-slate-200",
  primary: "bg-blue-50 text-[#1E3A8A] border-blue-200",
  success: "bg-emerald-50 text-[#15803D] border-emerald-200",
  warning: "bg-amber-50 text-[#B45309] border-amber-200",
  danger: "bg-red-50 text-[#B91C1C] border-red-200",
};

export function StatusBadge({ variant = "neutral", children, className = "" }: BadgeProps) {
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border whitespace-nowrap ${VARIANT_CLASSES[variant]} ${className}`}
    >
      {children}
    </span>
  );
}
