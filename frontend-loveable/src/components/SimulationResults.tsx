import { Lightbulb } from 'lucide-react';
import {
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';
import { SummaryStatCard } from './SummaryStatCard';

interface SimulationResultsProps {
  strategy: string;
  results: {
    median: number;
    percentile10: number;
    percentile90: number;
    distribution: { range: string; count: number }[];
    timeline: { age: number; p10: number; median: number; p90: number }[];
    executionTime?: number;
  };
}

// Strategy color mapping
const getStrategyColor = (strategy: string) => {
  const colors = {
    traditional: 'hsl(var(--strategy-traditional))',
    onetime: 'hsl(var(--strategy-onetime))',
    gradual: 'hsl(var(--strategy-gradual))',
  };
  return colors[strategy as keyof typeof colors] || colors.traditional;
};

// Currency formatter
const formatCurrency = (value: number) => {
  if (value >= 1000000) {
    return `$${(value / 1000000).toFixed(2)}M`;
  }
  if (value >= 1000) {
    return `$${(value / 1000).toFixed(0)}K`;
  }
  return `$${value.toFixed(0)}`;
};

export function SimulationResults({ strategy, results }: SimulationResultsProps) {
  const strategyColor = getStrategyColor(strategy);

  // Custom tooltip for charts
  const CustomTooltip = ({ active, payload, label }: any) => {
    if (!active || !payload) return null;

    return (
      <div className="bg-card border border-border rounded-lg p-3 shadow-lg">
        <p className="text-sm font-medium mb-1">{label}</p>
        {payload.map((entry: any, index: number) => (
          <p key={index} className="text-xs" style={{ color: entry.color }}>
            {entry.name}: {formatCurrency(entry.value)}
          </p>
        ))}
      </div>
    );
  };

  return (
    <div className="space-y-6 animate-in-fade">
      {/* Summary Statistics */}
      <div>
        <h3 className="section-title mb-4">Projected Final Balance at Age 82</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <SummaryStatCard
            label="Median Outcome"
            value={formatCurrency(results.median)}
            subtext="50th percentile"
            colorClass={`bg-[${strategyColor}]`}
            delay={0}
          />
          <SummaryStatCard
            label="Conservative Estimate"
            value={formatCurrency(results.percentile10)}
            subtext="10th percentile"
            colorClass="bg-muted-foreground"
            delay={100}
          />
          <SummaryStatCard
            label="Optimistic Estimate"
            value={formatCurrency(results.percentile90)}
            subtext="90th percentile"
            colorClass="bg-accent"
            delay={200}
          />
        </div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Distribution Chart */}
        <div className="card-elevated-lg p-6">
          <div className="mb-4">
            <h4 className="text-sm font-semibold mb-1">Outcome Distribution</h4>
            <p className="text-xs text-muted-foreground">
              Frequency of final balance ranges across 100,000 simulations
            </p>
          </div>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={results.distribution}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
              <XAxis
                dataKey="range"
                tick={{ fontSize: 10 }}
                stroke="hsl(var(--muted-foreground))"
              />
              <YAxis
                tick={{ fontSize: 10 }}
                stroke="hsl(var(--muted-foreground))"
              />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="count" fill={strategyColor} radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Timeline Chart */}
        <div className="card-elevated-lg p-6">
          <div className="mb-4">
            <h4 className="text-sm font-semibold mb-1">Balance Over Time</h4>
            <p className="text-xs text-muted-foreground">
              Projected account balance growth from age 72 to 82
            </p>
          </div>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={results.timeline}>
              <defs>
                <linearGradient id="colorMedian" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={strategyColor} stopOpacity={0.3} />
                  <stop offset="95%" stopColor={strategyColor} stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
              <XAxis
                dataKey="age"
                tick={{ fontSize: 10 }}
                stroke="hsl(var(--muted-foreground))"
              />
              <YAxis
                tickFormatter={formatCurrency}
                tick={{ fontSize: 10 }}
                stroke="hsl(var(--muted-foreground))"
              />
              <Tooltip content={<CustomTooltip />} />
              <Legend wrapperStyle={{ fontSize: '12px' }} />
              <Area
                type="monotone"
                dataKey="p10"
                stroke={strategyColor}
                strokeWidth={1}
                strokeDasharray="5 5"
                fill="none"
                name="10th Percentile"
              />
              <Area
                type="monotone"
                dataKey="median"
                stroke={strategyColor}
                strokeWidth={2}
                fill="url(#colorMedian)"
                name="Median"
              />
              <Area
                type="monotone"
                dataKey="p90"
                stroke={strategyColor}
                strokeWidth={1}
                strokeDasharray="5 5"
                fill="none"
                name="90th Percentile"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Interpretation */}
      <div className="card-elevated p-6">
        <div className="flex gap-4">
          <div className="flex-shrink-0">
            <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center">
              <Lightbulb className="w-5 h-5 text-primary" />
            </div>
          </div>
          <div className="flex-1">
            <h4 className="text-sm font-semibold mb-2">Understanding Your Results</h4>
            <div className="space-y-2 text-sm text-muted-foreground">
              <p>
                These projections are based on 100,000 Monte Carlo simulations using your
                specified assumptions for returns, volatility, and tax rates.
              </p>
              <p>
                The <strong className="text-foreground">median outcome</strong> represents
                the middle result—half of simulations resulted in higher balances, half in lower.
              </p>
              <p>
                The <strong className="text-foreground">10th and 90th percentiles</strong> show
                the range of possible outcomes, helping you understand both downside risk and
                upside potential.
              </p>
              {results.executionTime && (
                <p className="text-xs text-muted-foreground/70 mt-3">
                  Simulation completed in {results.executionTime.toFixed(2)} seconds
                </p>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}