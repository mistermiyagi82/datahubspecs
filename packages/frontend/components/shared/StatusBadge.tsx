type BadgeStatus = "passed" | "failed" | "warning" | "info" | "skipped";

interface StatusBadgeProps {
  status: BadgeStatus;
  label?: string;
}

const STATUS_STYLES: Record<BadgeStatus, string> = {
  passed: "bg-secondary-fixed text-on-secondary-fixed",
  failed: "bg-error-container text-on-error-container",
  warning: "bg-tertiary-fixed text-tertiary-container",
  info: "bg-primary-fixed-dim text-primary",
  skipped: "bg-surface-container-high text-on-surface-variant",
};

const STATUS_LABELS: Record<BadgeStatus, string> = {
  passed: "Geslaagd",
  failed: "Gefaald",
  warning: "Waarschuwing",
  info: "Info",
  skipped: "Overgeslagen",
};

export function StatusBadge({ status, label }: StatusBadgeProps) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-3 py-1 text-label-md font-medium ${STATUS_STYLES[status]}`}
    >
      {label ?? STATUS_LABELS[status]}
    </span>
  );
}
