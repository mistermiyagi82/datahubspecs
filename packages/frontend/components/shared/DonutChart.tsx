"use client";

import { useEffect, useRef, useState } from "react";

interface DonutChartProps {
  errors: number;
  warnings: number;
  passed: number;
  size?: number;
  strokeWidth?: number;
}

export function DonutChart({
  errors,
  warnings,
  passed,
  size = 120,
  strokeWidth = 14,
}: DonutChartProps) {
  const [animated, setAnimated] = useState(false);
  const ref = useRef<SVGSVGElement>(null);

  useEffect(() => {
    // Trigger animation on mount
    const timer = setTimeout(() => setAnimated(true), 50);
    return () => clearTimeout(timer);
  }, []);

  const total = errors + warnings + passed;
  if (total === 0) return null;

  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const cx = size / 2;
  const cy = size / 2;

  const segments = [
    { value: passed, color: "#6cf8bb" },
    { value: warnings, color: "#6b4200" },
    { value: errors, color: "#ba1a1a" },
  ];

  let offset = 0;

  return (
    <svg ref={ref} width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
      {/* Background circle */}
      <circle
        cx={cx}
        cy={cy}
        r={radius}
        fill="none"
        stroke="#e8e7f1"
        strokeWidth={strokeWidth}
      />
      {segments.map((seg, i) => {
        if (seg.value === 0) return null;
        const dashLength = (seg.value / total) * circumference;
        const dashOffset = -offset;
        offset += dashLength;

        return (
          <circle
            key={i}
            cx={cx}
            cy={cy}
            r={radius}
            fill="none"
            stroke={seg.color}
            strokeWidth={strokeWidth}
            strokeDasharray={`${animated ? dashLength : 0} ${circumference}`}
            strokeDashoffset={dashOffset}
            strokeLinecap="round"
            transform={`rotate(-90 ${cx} ${cy})`}
            style={{
              transition: "stroke-dasharray 0.8s ease-out",
            }}
          />
        );
      })}
      {/* Center text */}
      <text
        x={cx}
        y={cy}
        textAnchor="middle"
        dominantBaseline="central"
        className="fill-on-surface text-headline-sm font-semibold"
      >
        {total}
      </text>
    </svg>
  );
}
