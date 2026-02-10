import { clsx } from 'clsx';

interface ScoreBadgeProps {
  score: number;
  label?: string;
  size?: 'sm' | 'md' | 'lg';
}

export default function ScoreBadge({ score, label, size = 'md' }: ScoreBadgeProps) {
  const color =
    score >= 80
      ? 'bg-green-100 text-green-800'
      : score >= 60
      ? 'bg-yellow-100 text-yellow-800'
      : score >= 40
      ? 'bg-orange-100 text-orange-800'
      : 'bg-red-100 text-red-800';

  const sizeClasses = {
    sm: 'text-xs px-2 py-0.5',
    md: 'text-sm px-3 py-1',
    lg: 'text-lg px-4 py-2',
  };

  return (
    <span className={clsx('score-badge', color, sizeClasses[size])}>
      {score}%{label && <span className="ml-1 font-normal">{label}</span>}
    </span>
  );
}
