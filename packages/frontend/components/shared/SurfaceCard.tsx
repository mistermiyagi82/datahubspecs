import type { ReactNode } from "react";

interface SurfaceCardProps {
  children: ReactNode;
  accent?: boolean;
  className?: string;
}

export function SurfaceCard({
  children,
  accent = false,
  className = "",
}: SurfaceCardProps) {
  return (
    <div
      className={`bg-surface-container-lowest rounded-xl p-6 ${
        accent ? "border-l-4 border-secondary-container" : ""
      } ${className}`}
    >
      {children}
    </div>
  );
}
