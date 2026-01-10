import { useState } from 'react';
import { Play, Loader2 } from 'lucide-react';
import { InputSlider } from './InputSlider';
import { SimulationResults } from './SimulationResults';
import { runSimulation, convertParamsForApi, formatResponseForFrontend } from '@/services/api';

interface StrategyTabProps {
  strategyId: 'traditional' | 'onetime' | 'gradual';
  title: string;
  description: string;
  colorClass: string;
}

interface Inputs {
  startingBalance: number;
  expectedReturn: number;
  volatility: number;
  taxRate: number;
  capitalGainsRate: number;
}

const defaultInputs: Inputs = {
  startingBalance: 1000000,
  expectedReturn: 6,
  volatility: 10,
  taxRate: 30,
  capitalGainsRate: 20,
};

export function StrategyTab({ strategyId, title, description, colorClass }: StrategyTabProps) {
  const [inputs, setInputs] = useState<Inputs>(defaultInputs);
  const [isSimulating, setIsSimulating] = useState(false);
  const [showResults, setShowResults] = useState(false);
  const [results, setResults] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const handleInputChange = (key: keyof Inputs, value: number) => {
    setInputs((prev: Inputs) => ({ ...prev, [key]: value }));
  };

  const handleRunSimulation = async () => {
    setIsSimulating(true);
    setError(null);
    setShowResults(false);

    try {
      // Convert frontend inputs to API format
      const apiParams = convertParamsForApi(inputs);

      // Call the backend API
      const response = await runSimulation(apiParams);

      // Format the response for the frontend
      const formattedResults = formatResponseForFrontend(response, strategyId);

      // Update state with results
      setResults(formattedResults);
      setShowResults(true);
    } catch (err: any) {
      console.error('Simulation error:', err);
      setError(err.message || 'Failed to run simulation. Please check that the backend server is running.');
    } finally {
      setIsSimulating(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Strategy Header */}
      <div className="flex gap-4">
        <div className={`w-1.5 ${colorClass} rounded-full flex-shrink-0`} />
        <div>
          <h2 className="text-2xl font-display font-bold mb-2">{title}</h2>
          <p className="text-muted-foreground">{description}</p>
        </div>
      </div>

      {/* Input Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Input Panel */}
        <div className="lg:col-span-2 card-elevated-lg p-6 space-y-6">
          <div>
            <h3 className="text-lg font-semibold mb-4">Simulation Parameters</h3>
            <div className="space-y-6">
              <InputSlider
                label="Starting Balance"
                tooltip="Initial Traditional IRA balance at age 72"
                value={inputs.startingBalance}
                onChange={(value) => handleInputChange('startingBalance', value)}
                min={100000}
                max={5000000}
                step={50000}
                prefix="$"
              />

              <InputSlider
                label="Expected Annual Return"
                tooltip="Average annual return on investments before inflation"
                value={inputs.expectedReturn}
                onChange={(value) => handleInputChange('expectedReturn', value)}
                min={0}
                max={15}
                step={0.5}
                suffix="%"
              />

              <InputSlider
                label="Volatility (Standard Deviation)"
                tooltip="Annual variation in returns. Higher volatility means more uncertainty."
                value={inputs.volatility}
                onChange={(value) => handleInputChange('volatility', value)}
                min={0}
                max={30}
                step={1}
                suffix="%"
              />

              <InputSlider
                label="Marginal Tax Rate"
                tooltip="Your marginal income tax rate for conversions and withdrawals"
                value={inputs.taxRate}
                onChange={(value) => handleInputChange('taxRate', value)}
                min={10}
                max={37}
                step={1}
                suffix="%"
              />

              <InputSlider
                label="Capital Gains Tax Rate"
                tooltip="Long-term capital gains tax rate for taxable brokerage accounts"
                value={inputs.capitalGainsRate}
                onChange={(value) => handleInputChange('capitalGainsRate', value)}
                min={0}
                max={25}
                step={1}
                suffix="%"
              />
            </div>
          </div>
        </div>

        {/* Run Simulation Panel */}
        <div className="card-elevated-lg p-6 flex flex-col h-fit lg:sticky lg:top-24">
          <h3 className="text-lg font-semibold mb-4">Run Simulation</h3>
          
          <div className="space-y-4 mb-6">
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">Simulations</span>
                <span className="font-medium">100,000</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">Time Period</span>
                <span className="font-medium">Age 72-82</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">Tax System</span>
                <span className="font-medium">Progressive</span>
              </div>
            </div>
          </div>

          <button
            onClick={handleRunSimulation}
            disabled={isSimulating}
            className={`w-full ${colorClass} text-white font-semibold py-3 px-6 rounded-lg 
              flex items-center justify-center gap-2 transition-all
              hover:opacity-90 disabled:opacity-50 disabled:cursor-not-allowed
              focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary`}
          >
            {isSimulating ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                Running Simulation...
              </>
            ) : (
              <>
                <Play className="w-5 h-5" />
                Run Simulation
              </>
            )}
          </button>

          {error && (
            <div className="mt-4 p-3 bg-destructive/10 border border-destructive/20 rounded-lg">
              <p className="text-sm text-destructive">{error}</p>
            </div>
          )}

          <p className="text-xs text-muted-foreground mt-4">
            This may take 10-30 seconds depending on server load.
          </p>
        </div>
      </div>

      {/* Results Section */}
      {showResults && results && (
        <div className="mt-8">
          <SimulationResults strategy={strategyId} results={results} />
        </div>
      )}
    </div>
  );
}