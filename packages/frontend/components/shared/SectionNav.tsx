"use client";

import { useCallback } from "react";
import type { SectionInfo, PhaseStatus } from "@/lib/types";

interface SectionNavProps {
  sections: SectionInfo[];
  activeSectionNumber?: number;
}

function statusDotColor(
  status: SectionInfo["status"],
  phaseStatuses: PhaseStatus[]
): string {
  if (status === "hidden") return "bg-surface-container-high";
  if (status === "streaming") return "bg-primary animate-pulse";
  if (status === "error") return "bg-error";

  // complete — derive from phase statuses
  if (phaseStatuses.some((s) => s === "FAILED")) return "bg-error";
  if (phaseStatuses.some((s) => s === "WARNINGS"))
    return "bg-tertiary-container";
  if (phaseStatuses.every((s) => s === "PASSED"))
    return "bg-secondary-container";
  return "bg-surface-container-high";
}

export function SectionNav({ sections, activeSectionNumber }: SectionNavProps) {
  const scrollTo = useCallback((sectionNumber: number) => {
    const el = document.getElementById(`section-${sectionNumber}`);
    if (el) {
      el.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, []);

  return (
    <nav className="flex flex-col gap-1 py-4" aria-label="Secties">
      {sections.map((section) => {
        const isActive = activeSectionNumber === section.number;
        const isClickable = section.status !== "hidden";

        return (
          <button
            key={section.number}
            type="button"
            onClick={() => isClickable && scrollTo(section.number)}
            disabled={!isClickable}
            className={`flex items-center gap-3 px-4 py-2.5 rounded-xl text-left transition-colors ${
              isActive
                ? "bg-surface-container-lowest text-primary font-semibold"
                : isClickable
                  ? "text-on-surface-variant hover:bg-surface-container-high"
                  : "text-on-surface-variant/40 cursor-default"
            }`}
          >
            <span
              className={`w-2.5 h-2.5 rounded-full shrink-0 ${statusDotColor(section.status, section.phaseStatuses)}`}
            />
            <span className="text-body-md">{section.label}</span>
          </button>
        );
      })}
    </nav>
  );
}
