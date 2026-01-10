import { Landmark, PiggyBank, TrendingUp, ArrowRight } from 'lucide-react';

export function OverviewTab() {
  return (
    <div className="space-y-8">
      {/* Hero Section */}
      <div className="text-center space-y-4">
        <div className="inline-flex items-center gap-2 bg-primary/5 text-primary px-4 py-2 rounded-full text-sm font-medium">
          <span className="w-2 h-2 bg-primary rounded-full animate-pulse" />
          Educational Monte Carlo Simulation
        </div>
        <h2 className="text-3xl md:text-4xl font-display font-bold tracking-tight">
          Understanding Roth IRA Conversions
        </h2>
        <p className="text-lg text-muted-foreground max-w-3xl mx-auto">
          Explore how different Roth conversion strategies may impact your retirement savings
          through sophisticated Monte Carlo analysis.
        </p>
      </div>

      {/* Key Concepts Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card-interactive p-6 group">
          <div className="w-12 h-12 rounded-xl bg-blue-500/10 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
            <Landmark className="w-6 h-6 text-blue-600" />
          </div>
          <h3 className="text-lg font-semibold mb-2">Traditional IRA</h3>
          <p className="text-sm text-muted-foreground">
            Contributions are tax-deductible, but withdrawals in retirement are taxed as
            ordinary income. Required Minimum Distributions (RMDs) begin at age 73.
          </p>
        </div>

        <div className="card-interactive p-6 group">
          <div className="w-12 h-12 rounded-xl bg-teal-500/10 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
            <PiggyBank className="w-6 h-6 text-teal-600" />
          </div>
          <h3 className="text-lg font-semibold mb-2">Roth IRA</h3>
          <p className="text-sm text-muted-foreground">
            Contributions are made with after-tax dollars, but qualified withdrawals in
            retirement are completely tax-free. No RMDs required during your lifetime.
          </p>
        </div>

        <div className="card-interactive p-6 group">
          <div className="w-12 h-12 rounded-xl bg-purple-500/10 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
            <TrendingUp className="w-6 h-6 text-purple-600" />
          </div>
          <h3 className="text-lg font-semibold mb-2">When to Convert</h3>
          <p className="text-sm text-muted-foreground">
            Converting may be advantageous when you expect higher tax rates in retirement,
            want to reduce RMDs, or have a longer time horizon for tax-free growth.
          </p>
        </div>
      </div>

      {/* Methodology Section */}
      <div className="card-elevated-lg p-8">
        <h3 className="text-2xl font-display font-bold mb-6">Our Methodology</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-4">
            <div className="flex gap-4">
              <div className="flex-shrink-0">
                <div className="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center">
                  <span className="text-sm font-bold text-primary">1</span>
                </div>
              </div>
              <div>
                <h4 className="font-semibold mb-1">Monte Carlo Simulation</h4>
                <p className="text-sm text-muted-foreground">
                  We run 100,000 independent simulations with randomized market returns to
                  model realistic outcome ranges.
                </p>
              </div>
            </div>

            <div className="flex gap-4">
              <div className="flex-shrink-0">
                <div className="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center">
                  <span className="text-sm font-bold text-primary">2</span>
                </div>
              </div>
              <div>
                <h4 className="font-semibold mb-1">Market Volatility</h4>
                <p className="text-sm text-muted-foreground">
                  Returns are drawn from a normal distribution with your specified expected
                  return and volatility parameters.
                </p>
              </div>
            </div>
          </div>

          <div className="space-y-4">
            <div className="flex gap-4">
              <div className="flex-shrink-0">
                <div className="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center">
                  <span className="text-sm font-bold text-primary">3</span>
                </div>
              </div>
              <div>
                <h4 className="font-semibold mb-1">Tax Modeling</h4>
                <p className="text-sm text-muted-foreground">
                  We apply progressive 2024 federal tax brackets to conversions and withdrawals,
                  plus capital gains tax on taxable brokerage accounts.
                </p>
              </div>
            </div>

            <div className="flex gap-4">
              <div className="flex-shrink-0">
                <div className="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center">
                  <span className="text-sm font-bold text-primary">4</span>
                </div>
              </div>
              <div>
                <h4 className="font-semibold mb-1">Statistical Analysis</h4>
                <p className="text-sm text-muted-foreground">
                  Results show median outcomes plus 10th and 90th percentiles to illustrate
                  both downside risk and upside potential.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* CTA Section */}
      <div className="card-elevated p-8 text-center">
        <h3 className="text-xl font-display font-bold mb-2">Ready to Explore?</h3>
        <p className="text-muted-foreground mb-6 max-w-2xl mx-auto">
          Navigate to the strategy tabs above to adjust assumptions and run simulations.
          Start with <strong>Traditional IRA Only</strong> as your baseline comparison.
        </p>
        <div className="inline-flex items-center gap-2 text-primary font-medium">
          <span>Get Started</span>
          <ArrowRight className="w-4 h-4" />
        </div>
      </div>
    </div>
  );
}