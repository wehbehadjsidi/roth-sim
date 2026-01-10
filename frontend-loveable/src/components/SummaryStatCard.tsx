
interface SummaryStatCardProps {
  label: string;
  value: string;
  subtext?: string;
  colorClass?: string;
  delay?: number;
}

export function SummaryStatCard({
  label,
  value,
  subtext,
  colorClass = 'bg-primary',
  delay = 0,
}: SummaryStatCardProps) {
  return (
    <div
      className="card-elevated p-6 animate-in-up"
      style={{ animationDelay: `${delay}ms` }}
    >
      <div className="flex items-start gap-3">
        <div className={`w-1 h-12 ${colorClass} rounded-full`} />
        <div className="flex-1">
          <p className="stat-label mb-2">{label}</p>
          <p className="stat-value">{value}</p>
          {subtext && (
            <p className="text-xs text-muted-foreground mt-1">{subtext}</p>
          )}
        </div>
      </div>
    </div>
  );
}