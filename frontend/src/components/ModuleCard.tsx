'use client';

import { useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';
import ScoreBadge from './ScoreBadge';

interface ModuleCardProps {
  title: string;
  icon: React.ReactNode;
  summary: string;
  score?: number;
  children: React.ReactNode;
  defaultOpen?: boolean;
}

export default function ModuleCard({
  title,
  icon,
  summary,
  score,
  children,
  defaultOpen = false,
}: ModuleCardProps) {
  const [open, setOpen] = useState(defaultOpen);

  return (
    <div className="module-section">
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between text-left"
      >
        <div className="flex items-center gap-3">
          <div className="p-2 bg-primary-50 rounded-lg text-primary-600">
            {icon}
          </div>
          <div>
            <h3 className="font-semibold text-gray-900">{title}</h3>
            <p className="text-sm text-gray-500 mt-0.5 line-clamp-1">{summary}</p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          {score !== undefined && <ScoreBadge score={score} />}
          {open ? (
            <ChevronUp className="h-5 w-5 text-gray-400" />
          ) : (
            <ChevronDown className="h-5 w-5 text-gray-400" />
          )}
        </div>
      </button>
      {open && <div className="mt-4 pt-4 border-t border-gray-100">{children}</div>}
    </div>
  );
}
