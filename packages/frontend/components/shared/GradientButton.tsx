"use client";

import type { ReactNode, ButtonHTMLAttributes } from "react";

interface GradientButtonProps
  extends ButtonHTMLAttributes<HTMLButtonElement> {
  children: ReactNode;
  loading?: boolean;
}

export function GradientButton({
  children,
  loading = false,
  disabled,
  className = "",
  ...props
}: GradientButtonProps) {
  return (
    <button
      type="button"
      disabled={disabled || loading}
      className={`bg-gradient-to-br from-primary to-primary-container text-on-primary rounded-full px-6 py-3 font-semibold transition-all hover:brightness-110 disabled:opacity-50 disabled:cursor-not-allowed inline-flex items-center gap-2 ${className}`}
      {...props}
    >
      {loading && (
        <svg
          className="animate-spin h-4 w-4"
          viewBox="0 0 24 24"
          fill="none"
        >
          <circle
            className="opacity-25"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            strokeWidth="4"
          />
          <path
            className="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
          />
        </svg>
      )}
      {children}
    </button>
  );
}
