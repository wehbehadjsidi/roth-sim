import { TrendingUp, BookOpen, Landmark, Zap } from 'lucide-react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { OverviewTab } from '@/components/OverviewTab';
import { StrategyTab } from '@/components/StrategyTab';
import { DisclaimerBlock } from '@/components/DisclaimerBlock';

const strategies = [
  {
    id: 'traditional' as const,
    title: 'Traditional IRA Only',
    description: 'No Roth conversion. Required Minimum Distributions begin at age 73, taxed at marginal rate. After-tax proceeds invested in taxable brokerage.',
    colorClass: 'bg-blue-600',
    icon: Landmark,
  },
  {
    id: 'onetime' as const,
    title: 'One-Time Roth Conversion',
    description: 'Convert the full Traditional IRA to a Roth at age 72. Pay taxes upfront, then enjoy tax-free growth with no RMDs.',
    colorClass: 'bg-teal-600',
    icon: Zap,
  },
  {
    id: 'gradual' as const,
    title: 'Gradual Roth Conversion',
    description: 'Convert $100,000 per year for 10 years starting at age 72. Spread the tax burden while transitioning to tax-free growth.',
    colorClass: 'bg-purple-600',
    icon: TrendingUp,
  },
];

export default function Index() {
  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="sticky top-0 z-50 border-b border-border bg-background/80 backdrop-blur-sm">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-primary/5 flex items-center justify-center">
                <TrendingUp className="w-6 h-6 text-primary" />
              </div>
              <div>
                <h1 className="text-xl font-display font-bold tracking-tight">
                  Roth Conversion Simulator
                </h1>
                <p className="text-xs text-muted-foreground hidden sm:block">
                  Monte Carlo analysis for retirement tax strategies
                </p>
              </div>
            </div>
            <div className="hidden md:flex items-center gap-2 text-xs">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
              <span className="text-muted-foreground">100,000 simulations</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">
        <Tabs defaultValue="overview" className="space-y-6">
          <TabsList className="grid w-full grid-cols-4 lg:w-auto lg:inline-grid bg-muted/50 p-1 rounded-xl">
            <TabsTrigger 
              value="overview" 
              className="data-[state=active]:bg-card data-[state=active]:shadow-sm rounded-lg"
            >
              <BookOpen className="w-4 h-4 mr-2" />
              <span className="hidden sm:inline">Overview</span>
              <span className="sm:hidden">Info</span>
            </TabsTrigger>
            <TabsTrigger 
              value="traditional"
              className="data-[state=active]:bg-card data-[state=active]:shadow-sm rounded-lg"
            >
              <Landmark className="w-4 h-4 mr-2" />
              <span className="hidden lg:inline">Traditional IRA</span>
              <span className="hidden sm:inline lg:hidden">Traditional</span>
              <span className="sm:hidden">Trad</span>
            </TabsTrigger>
            <TabsTrigger 
              value="onetime"
              className="data-[state=active]:bg-card data-[state=active]:shadow-sm rounded-lg"
            >
              <Zap className="w-4 h-4 mr-2" />
              <span className="hidden lg:inline">One-Time Conversion</span>
              <span className="hidden sm:inline lg:hidden">One-Time</span>
              <span className="sm:hidden">Once</span>
            </TabsTrigger>
            <TabsTrigger 
              value="gradual"
              className="data-[state=active]:bg-card data-[state=active]:shadow-sm rounded-lg"
            >
              <TrendingUp className="w-4 h-4 mr-2" />
              <span className="hidden lg:inline">Gradual Conversion</span>
              <span className="hidden sm:inline lg:hidden">Gradual</span>
              <span className="sm:hidden">Grad</span>
            </TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-6">
            <OverviewTab />
          </TabsContent>

          {strategies.map((strategy) => (
            <TabsContent key={strategy.id} value={strategy.id} className="space-y-6">
              <StrategyTab
                strategyId={strategy.id}
                title={strategy.title}
                description={strategy.description}
                colorClass={strategy.colorClass}
              />
            </TabsContent>
          ))}
        </Tabs>

        {/* Disclaimer */}
        <div className="mt-12">
          <DisclaimerBlock />
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-border mt-12 py-8">
        <div className="container mx-auto px-4 text-center text-sm text-muted-foreground">
          <p>
            Built for educational purposes. Not financial advice. Consult a professional advisor.
          </p>
        </div>
      </footer>
    </div>
  );
}