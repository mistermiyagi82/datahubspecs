"use client";

import { useState } from "react";
import type { CheckState } from "@/lib/types";

interface CheckProgressItemProps {
  check: CheckState;
}

function StatusIcon({ status }: { status: CheckState["status"] }) {
  switch (status) {
    case "running":
      return (
        <svg
          className="animate-spin h-5 w-5 text-primary"
          viewBox="0 0 24 24"
          fill="none"
        >
          <circle
            className="opacity-25"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            strokeWidth="3"
          />
          <path
            className="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
          />
        </svg>
      );
    case "passed":
      return (
        <span className="material-symbols-outlined text-secondary text-xl">
          check_circle
        </span>
      );
    case "failed":
      return (
        <span className="material-symbols-outlined text-error text-xl">
          cancel
        </span>
      );
    case "warning":
      return (
        <span className="material-symbols-outlined text-tertiary-container text-xl">
          warning
        </span>
      );
    case "skipped":
      return (
        <span className="material-symbols-outlined text-on-surface-variant text-xl">
          skip_next
        </span>
      );
    case "pending":
    default:
      return (
        <span className="w-5 h-5 rounded-full bg-surface-container-high" />
      );
  }
}

export function CheckProgressItem({ check }: CheckProgressItemProps) {
  const [expanded, setExpanded] = useState(false);
  const findingsCount = check.findings.length;

  return (
    <div className="flex flex-col">
      <button
        type="button"
        onClick={() => findingsCount > 0 && setExpanded(!expanded)}
        className={`flex items-center gap-3 py-2 px-3 rounded-xl transition-colors ${
          findingsCount > 0
            ? "hover:bg-surface-container-high cursor-pointer"
            : "cursor-default"
        }`}
      >
        <StatusIcon status={check.status} />
        <span className="text-body-md text-on-surface flex-1 text-left">
          {check.name}
        </span>
        {findingsCount > 0 && (
          <span className="text-label-md text-on-surface-variant">
            {findingsCount} bevinding{findingsCount !== 1 ? "en" : ""}
          </span>
        )}
        {findingsCount > 0 && (
          <span
            className={`material-symbols-outlined text-on-surface-variant text-sm transition-transform ${
              expanded ? "rotate-180" : ""
            }`}
          >
            expand_more
          </span>
        )}
      </button>
      {expanded && findingsCount > 0 && (
        <div className="ml-11 pb-2 space-y-1">
          {check.findings.map((f, i) => (
            <div
              key={`${f.check_id}-${i}`}
              className="text-body-md text-on-surface-variant py-1"
            >
              {f.description}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
