import type { ReactNode } from "react";

interface EmptyStateProps {
  icon: string;
  title: string;
  description: string;
  action?: ReactNode;
}

export function EmptyState({ icon, title, description, action }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center">
      <span className="material-symbols-outlined text-6xl text-on-surface-variant/30 mb-6">
        {icon}
      </span>
      <h2 className="text-display-lg text-on-surface mb-3">{title}</h2>
      <p className="text-body-lg text-on-surface-variant max-w-md mb-8">
        {description}
      </p>
      {action}
    </div>
  );
}
