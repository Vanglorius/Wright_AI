"use client";

import { getScoreColor } from "@/lib/utils";

interface ScoreGaugeProps {
  score: number | null;
  size?: "sm" | "md" | "lg";
  label?: string;
}

export function ScoreGauge({ score, size = "md", label }: ScoreGaugeProps) {
  const sizeClasses = {
    sm: "h-16 w-16 text-lg",
    md: "h-24 w-24 text-2xl",
    lg: "h-32 w-32 text-3xl",
  };

  const circumference = 2 * Math.PI * 40;
  const progress = score != null ? (score / 100) * circumference : 0;

  return (
    <div className="flex flex-col items-center gap-2">
      <div className={`relative ${sizeClasses[size]} flex items-center justify-center`}>
        <svg className="absolute inset-0 -rotate-90" viewBox="0 0 100 100">
          <circle
            cx="50"
            cy="50"
            r="40"
            fill="none"
            stroke="currentColor"
            strokeWidth="8"
            className="text-gray-100"
          />
          {score != null && (
            <circle
              cx="50"
              cy="50"
              r="40"
              fill="none"
              stroke="currentColor"
              strokeWidth="8"
              strokeDasharray={circumference}
              strokeDashoffset={circumference - progress}
              strokeLinecap="round"
              className={getScoreColor(score)}
            />
          )}
        </svg>
        <span className={`font-bold ${getScoreColor(score)}`}>
          {score != null ? Math.round(score) : "—"}
        </span>
      </div>
      {label && <span className="text-xs font-medium text-gray-500">{label}</span>}
    </div>
  );
}
