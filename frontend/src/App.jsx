import React, { useState, useMemo } from "react";
import {
  simulateTraditionalVsRoth,
  simulateWsjBaseline,
} from "./api";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { motion, AnimatePresence } from "framer-motion";
import {
  Coins,
  LineChart,
  Info,
  Sparkles,
  Trophy,
  AlertCircle,
} from "lucide-react";

const STRATEGY_LABELS = {
  traditional_rmd: "Traditional IRA (RMDs)",
  one_time_roth: "One-Time Roth Conversion",
  equal_installment_roth: "Equal-Installment Roth Conversion",
};

const defaultAdvancedInputs = {
  current_age: 55,
  retirement_age: 65,
  initial_balance: 1000000,
  horizon_years: 20,
  annual_spending: 0,
  filing_status: "single",
  n_paths: 50000,
  mean_return: 0.06,
  volatility: 0.15,
  heavy_tails: true, // optional flag; backend can ignore if unused
};

const defaultWsjInputs = {
  initial_balance: 1000000,
  horizon_years: 10,
  flat_rate_percent: 30,
  n_paths: 50000,
  mean_return: 0.06,
  volatility: 0.15,
};

function formatCurrency(value) {
  if (value == null || isNaN(value)) return "-";
  const abs = Math.abs(value);
  if (abs >= 1_000_000_000) return `$${(value / 1_000_000_000).toFixed(2)}B`;
  if (abs >= 1_000_000) return `$${(value / 1_000_000).toFixed(2)}M`;
  if (abs >= 1_000) return `$${(value / 1_000).toFixed(1)}K`;
  return `$${value.toFixed(0)}`;
}

function getWinner(summary, winProbabilities) {
  if (!summary || !winProbabilities) return null;
  let bestStrategy = null;
  let bestProb = -1;

  for (const [key, prob] of Object.entries(winProbabilities)) {
    if (prob > bestProb) {
      bestProb = prob;
      bestStrategy = key;
    }
  }
  if (!bestStrategy) return null;
  const stats = summary.find((row) => row.strategy === bestStrategy);
  return {
    strategyKey: bestStrategy,
    label: STRATEGY_LABELS[bestStrategy] || bestStrategy,
    winProbability: bestProb,
    stats,
  };
}

function StrategyCard({ strategy, stats, winProbability, isWinner }) {
  const pct = winProbability != null ? winProbability : 0;

  return (
    <motion.div
      layout
      className={`relative rounded-2xl border bg-white p-5 shadow-sm transition-all ${
        isWinner
          ? "border-primary-dark shadow-lg"
          : "border-gray-200 shadow-sm"
      }`}
      whileHover={{
        y: -3,
        boxShadow: isWinner
          ? "0 15px 30px rgba(5, 150, 105, 0.35)"
          : "0 10px 20px rgba(15, 23, 42, 0.12)",
      }}
    >
      {isWinner && (
        <div className="absolute -top-3 right-4 flex items-center gap-1 rounded-full bg-primary text-white px-3 py-1 text-xs font-semibold shadow">
          <Trophy className="h-3 w-3" />
          Winner
        </div>
      )}

      <div className="flex items-center gap-3 mb-3">
        <div
          className={`flex h-9 w-9 items-center justify-center rounded-full ${
            isWinner ? "bg-primary-light text-primary-dark" : "bg-bg-subtle"
          }`}
        >
          <Coins className="h-5 w-5" />
        </div>
        <div>
          <h3 className="text-sm font-semibold text-primary-darker">
            {STRATEGY_LABELS[strategy] || strategy}
          </h3>
          <p className="text-xs text-gray-500">
            {isWinner
              ? "Most likely to maximize after-tax wealth"
              : "Alternative retirement tax strategy"}
          </p>
        </div>
      </div>

      <div className="mb-4">
        <p className="text-xs font-medium text-gray-500 mb-1">
          Win Probability
        </p>
        <div className="flex items-baseline gap-2">
          <p
            className={`text-2xl font-bold ${
              isWinner ? "text-primary-dark" : "text-gray-900"
            }`}
          >
            {(pct * 100).toFixed(2)}%
          </p>
          <p className="text-xs text-gray-500">of simulated futures</p>
        </div>
        <div className="mt-2 w-full h-2 rounded-full bg-gray-100 overflow-hidden">
          <div
            className={`h-2 rounded-full ${
              isWinner ? "bg-primary" : "bg-primary-light"
            }`}
            style={{ width: `${Math.min(pct * 100, 100)}%` }}
          />
        </div>
      </div>

      {stats && (
        <div className="grid grid-cols-2 gap-3 text-xs">
          <div>
            <p className="text-gray-500 mb-1">Mean Final Wealth</p>
            <p className="font-semibold text-gray-900">
              {formatCurrency(stats.mean)}
            </p>
          </div>
          <div>
            <p className="text-gray-500 mb-1">Median Final Wealth</p>
            <p className="font-semibold text-gray-900">
              {formatCurrency(stats.median)}
            </p>
          </div>
          <div>
            <p className="text-gray-500 mb-1">5th Percentile</p>
            <p className="font-semibold text-gray-900">
              {formatCurrency(stats.p5)}
            </p>
          </div>
          <div>
            <p className="text-gray-500 mb-1">95th Percentile</p>
            <p className="font-semibold text-gray-900">
              {formatCurrency(stats.p95)}
            </p>
          </div>
        </div>
      )}
    </motion.div>
  );
}

function WinProbabilityChart({ winProbabilities }) {
  const data = useMemo(() => {
    if (!winProbabilities) return [];
    return Object.entries(winProbabilities).map(([key, value]) => ({
      strategyKey: key,
      strategy: STRATEGY_LABELS[key] || key,
      winProbability: value * 100,
    }));
  }, [winProbabilities]);

  if (!data.length) return null;

  return (
    <div className="rounded-2xl bg-white p-5 shadow-sm border border-gray-200 h-full">
      <div className="flex items-center justify-between mb-3">
        <div>
          <h3 className="text-sm font-semibold text-primary-darker flex items-center gap-2">
            <LineChart className="h-4 w-4 text-primary-dark" />
            Win Probability by Strategy
          </h3>
          <p className="text-xs text-gray-500">
            Percentage of Monte Carlo paths where each strategy produced the
            highest after-tax wealth.
          </p>
        </div>
      </div>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={data}
            layout="vertical"
            margin={{ left: 80, right: 20 }}
          >
            <CartesianGrid strokeDasharray="3 3" horizontal={false} />
            <XAxis type="number" tickFormatter={(v) => `${v.toFixed(0)}%`} />
            <YAxis
              type="category"
              dataKey="strategy"
              tick={{ fontSize: 11 }}
              width={150}
            />
            <Tooltip
              formatter={(value) => `${value.toFixed(2)}%`}
              cursor={{ fill: "rgba(16, 185, 129, 0.08)" }}
            />
            <Bar dataKey="winProbability" radius={[4, 4, 4, 4]} fill="#10B981" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

function Header({ modelType, onModelChange }) {
  return (
    <header className="w-full border-b border-emerald-100 bg-white/80 backdrop-blur-sm sticky top-0 z-20">
      <div className="mx-auto max-w-6xl px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-primary-light text-primary-dark shadow-sm">
            <Sparkles className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-primary-darker">
              Retirement Tax Strategy Simulator
            </h1>
            <p className="text-xs text-gray-600">
              Institutional-grade Monte Carlo analysis for Traditional vs Roth
              IRA decisions.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <div className="flex items-center gap-3 bg-bg-subtle rounded-full px-2 py-1 border border-emerald-100">
            <button
              onClick={() => onModelChange("advanced")}
              className={`text-xs font-medium px-3 py-1 rounded-full transition ${
                modelType === "advanced"
                  ? "bg-primary text-white shadow-sm"
                  : "text-gray-600 hover:bg-white"
              }`}
            >
              Advanced Model
            </button>
            <button
              onClick={() => onModelChange("wsj")}
              className={`text-xs font-medium px-3 py-1 rounded-full transition ${
                modelType === "wsj"
                  ? "bg-primary text-white shadow-sm"
                  : "text-gray-600 hover:bg-white"
              }`}
            >
              WSJ Baseline
            </button>
          </div>
          <div className="flex items-center gap-1 text-xs text-gray-500">
            <Info className="h-4 w-4 text-primary-dark" />
            <span className="hidden sm:inline">
              Toggle to compare realistic vs simplified tax models.
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}

function InputField({ label, type = "text", value, onChange, ...rest }) {
  return (
    <label className="flex flex-col gap-1">
      <span className="text-xs font-medium text-gray-600">{label}</span>
      <input
        type={type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        {...rest}
        className="rounded-lg border border-gray-200 bg-bg-subtle px-3 py-1.5 text-xs text-gray-800 focus:border-primary-dark focus:ring-1 focus:ring-primary/60"
      />
    </label>
  );
}

function SelectField({ label, value, onChange, options }) {
  return (
    <label className="flex flex-col gap-1 text-xs">
      <span className="font-medium text-gray-600">{label}</span>
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="rounded-lg border border-gray-200 bg-bg-subtle px-3 py-1.5 text-xs text-gray-800 focus:border-primary-dark focus:ring-1 focus:ring-primary/60"
      >
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
    </label>
  );
}

function ToggleField({ label, checked, onChange }) {
  return (
    <label className="flex items-center justify-between text-xs">
      <span className="font-medium text-gray-600">{label}</span>
      <button
        type="button"
        onClick={() => onChange(!checked)}
        className={`relative inline-flex h-5 w-9 items-center rounded-full transition ${
          checked ? "bg-primary" : "bg-gray-300"
        }`}
      >
        <span
          className={`inline-block h-4 w-4 transform rounded-full bg-white shadow transition ${
            checked ? "translate-x-4" : "translate-x-1"
          }`}
        />
      </button>
    </label>
  );
}

function App() {
  const [modelType, setModelType] = useState("advanced");
  const [advancedInputs, setAdvancedInputs] = useState(defaultAdvancedInputs);
  const [wsjInputs, setWsjInputs] = useState(defaultWsjInputs);

  const [advancedResults, setAdvancedResults] = useState(null);
  const [wsjResults, setWsjResults] = useState(null);

  const [loading, setLoading] = useState(false);
  const [loadingMsg, setLoadingMsg] = useState("");
  const [error, setError] = useState("");

  const activeResults = modelType === "advanced" ? advancedResults : wsjResults;

  const winner = useMemo(() => {
    if (!activeResults) return null;
    return getWinner(activeResults.summary, activeResults.win_probabilities);
  }, [activeResults]);

  const currentInputs = modelType === "advanced" ? advancedInputs : wsjInputs;
  const setCurrentInputs =
    modelType === "advanced" ? setAdvancedInputs : setWsjInputs;

  function handleNumericChange(field, rawValue) {
    // allow empty string in UI; coerce to number at API call
    setCurrentInputs((prev) => ({
      ...prev,
      [field]: rawValue === "" ? "" : Number(rawValue),
    }));
  }

  function handleTextChange(field, value) {
    setCurrentInputs((prev) => ({
      ...prev,
      [field]: value,
    }));
  }

  async function handleRunSimulation() {
    setError("");
    setLoading(true);
    setLoadingMsg(
      modelType === "advanced"
        ? "Running 50,000+ paths with progressive brackets and RMD logic..."
        : "Running WSJ-style flat-tax Monte Carlo benchmark..."
    );

    try
    {
      if (modelType === "advanced") {
        const payload = {
          ...advancedInputs,
          current_age: Number(advancedInputs.current_age),
          retirement_age: Number(advancedInputs.retirement_age),
          initial_balance: Number(advancedInputs.initial_balance),
          horizon_years: Number(advancedInputs.horizon_years),
          annual_spending: Number(advancedInputs.annual_spending || 0),
          n_paths: Number(advancedInputs.n_paths),
          mean_return: Number(advancedInputs.mean_return),
          volatility: Number(advancedInputs.volatility),
        };
        const data = await simulateTraditionalVsRoth(payload);
        setAdvancedResults(data);
      } else {
        const payload = {
          ...wsjInputs,
          initial_balance: Number(wsjInputs.initial_balance),
          horizon_years: Number(wsjInputs.horizon_years),
          flat_rate_percent: Number(wsjInputs.flat_rate_percent),
          n_paths: Number(wsjInputs.n_paths),
          mean_return: Number(wsjInputs.mean_return),
          volatility: Number(wsjInputs.volatility),
        };
        const data = await simulateWsjBaseline(payload);
        setWsjResults(data);
      }
    } catch (e) {
      console.error(e);
      setError(
        "Something went wrong while running the simulation. Please check the backend and try again."
      );
    } finally {
      setLoading(false);
      setLoadingMsg("");
    }
  }

  const modelSubtitle =
    modelType === "advanced"
      ? "Progressive brackets, RMDs, capital gains, and heavy-tailed risk."
      : "Flat tax rate benchmark replicating WSJ methodology.";

  return (
    <div className="min-h-screen flex flex-col bg-bg">
      <Header modelType={modelType} onModelChange={setModelType} />

      <main className="flex-1">
        <div className="mx-auto max-w-6xl px-4 py-6 grid grid-cols-1 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1.5fr)] gap-6">
          {/* Input Panel */}
          <section className="space-y-4">
            <div className="rounded-2xl bg-white border border-emerald-100 shadow-sm p-4">
              <div className="flex items-center justify-between mb-3">
                <div>
                  <h2 className="text-sm font-semibold text-primary-darker flex items-center gap-2">
                    <Coins className="h-4 w-4 text-primary-dark" />
                    {modelType === "advanced"
                      ? "Advanced Model Inputs"
                      : "WSJ Baseline Inputs"}
                  </h2>
                  <p className="text-xs text-gray-500">
                    Configure your assumptions, then run the Monte Carlo
                    simulation.
                  </p>
                </div>
                <button
                  onClick={() =>
                    modelType === "advanced"
                      ? setAdvancedInputs(defaultAdvancedInputs)
                      : setWsjInputs(defaultWsjInputs)
                  }
                  className="text-xs text-gray-500 hover:text-primary-dark underline"
                >
                  Reset to defaults
                </button>
              </div>

              {/* Core inputs */}
              {modelType === "advanced" ? (
                <div className="space-y-4">
                  <div className="rounded-xl border border-emerald-50 bg-bg-subtle p-3">
                    <p className="text-xs font-semibold text-primary-darker mb-2">
                      Core Profile
                    </p>
                    <div className="grid grid-cols-2 gap-3">
                      <InputField
                        label="Current age"
                        type="number"
                        value={currentInputs.current_age}
                        onChange={(v) => handleNumericChange("current_age", v)}
                        min={25}
                        max={85}
                      />
                      <InputField
                        label="Retirement age"
                        type="number"
                        value={currentInputs.retirement_age}
                        onChange={(v) =>
                          handleNumericChange("retirement_age", v)
                        }
                        min={30}
                        max={90}
                      />
                      <InputField
                        label="Years in retirement to simulate"
                        type="number"
                        value={currentInputs.horizon_years}
                        onChange={(v) =>
                          handleNumericChange("horizon_years", v)
                        }
                        min={5}
                        max={40}
                      />
                      <SelectField
                        label="Filing status"
                        value={currentInputs.filing_status}
                        onChange={(v) => handleTextChange("filing_status", v)}
                        options={[
                          { value: "single", label: "Single" },
                          {
                            value: "married_filing_jointly",
                            label: "Married Filing Jointly",
                          },
                          {
                            value: "head_of_household",
                            label: "Head of Household",
                          },
                        ]}
                      />
                    </div>
                  </div>

                  <div className="rounded-xl border border-emerald-50 bg-bg-subtle p-3">
                    <p className="text-xs font-semibold text-primary-darker mb-2">
                      Balances & Spending
                    </p>
                    <div className="grid grid-cols-2 gap-3">
                      <InputField
                        label="Starting Traditional IRA balance ($)"
                        type="number"
                        value={currentInputs.initial_balance}
                        onChange={(v) =>
                          handleNumericChange("initial_balance", v)
                        }
                        min={0}
                        step={1000}
                      />
                      <InputField
                        label="Annual spending needs in retirement ($)"
                        type="number"
                        value={currentInputs.annual_spending}
                        onChange={(v) =>
                          handleNumericChange("annual_spending", v)
                        }
                        min={0}
                        step={1000}
                      />
                    </div>
                  </div>

                  <div className="rounded-xl border border-emerald-50 bg-bg-subtle p-3">
                    <p className="text-xs font-semibold text-primary-darker mb-2">
                      Investment Assumptions
                    </p>
                    <div className="grid grid-cols-2 gap-3">
                      <InputField
                        label="Expected annual return (%)"
                        type="number"
                        value={Number(currentInputs.mean_return) * 100}
                        onChange={(v) =>
                          handleNumericChange("mean_return", v / 100)
                        }
                        min={0}
                        max={15}
                        step={0.1}
                      />
                      <InputField
                        label="Volatility / standard deviation (%)"
                        type="number"
                        value={Number(currentInputs.volatility) * 100}
                        onChange={(v) =>
                          handleNumericChange("volatility", v / 100)
                        }
                        min={5}
                        max={30}
                        step={0.5}
                      />
                    </div>
                  </div>

                  <div className="rounded-xl border border-emerald-50 bg-bg-subtle p-3">
                    <p className="text-xs font-semibold text-primary-darker mb-2">
                      Simulation Settings
                    </p>
                    <div className="grid grid-cols-2 gap-3">
                      <SelectField
                        label="Number of Monte Carlo paths"
                        value={currentInputs.n_paths}
                        onChange={(v) => handleNumericChange("n_paths", v)}
                        options={[
                          { value: 10000, label: "10,000" },
                          { value: 25000, label: "25,000" },
                          { value: 50000, label: "50,000 (recommended)" },
                          { value: 100000, label: "100,000" },
                        ]}
                      />
                      <ToggleField
                        label="Include heavy-tailed risk (t-distribution)"
                        checked={!!currentInputs.heavy_tails}
                        onChange={(checked) =>
                          setAdvancedInputs((prev) => ({
                            ...prev,
                            heavy_tails: checked,
                          }))
                        }
                      />
                    </div>
                    <p className="mt-2 text-[11px] text-gray-500">
                      Heavy-tailed risk better captures real-world drawdowns and
                      fat tails.
                    </p>
                  </div>
                </div>
              ) : (
                // WSJ baseline inputs
                <div className="space-y-4">
                  <div className="rounded-xl border border-emerald-50 bg-bg-subtle p-3">
                    <p className="text-xs font-semibold text-primary-darker mb-2">
                      Core Scenario
                    </p>
                    <div className="grid grid-cols-2 gap-3">
                      <InputField
                        label="Starting Traditional IRA balance ($)"
                        type="number"
                        value={currentInputs.initial_balance}
                        onChange={(v) =>
                          handleNumericChange("initial_balance", v)
                        }
                        min={0}
                        step={1000}
                      />
                      <InputField
                        label="Years from age 73 to simulate"
                        type="number"
                        value={currentInputs.horizon_years}
                        onChange={(v) =>
                          handleNumericChange("horizon_years", v)
                        }
                        min={5}
                        max={20}
                      />
                    </div>
                  </div>

                  <div className="rounded-xl border border-emerald-50 bg-bg-subtle p-3">
                    <p className="text-xs font-semibold text-primary-darker mb-2">
                      Tax & Market Assumptions
                    </p>
                    <div className="grid grid-cols-2 gap-3">
                      <InputField
                        label="Flat tax rate (%)"
                        type="number"
                        value={currentInputs.flat_rate_percent}
                        onChange={(v) =>
                          handleNumericChange("flat_rate_percent", v)
                        }
                        min={0}
                        max={60}
                      />
                      <SelectField
                        label="Number of Monte Carlo paths"
                        value={currentInputs.n_paths}
                        onChange={(v) => handleNumericChange("n_paths", v)}
                        options={[
                          { value: 10000, label: "10,000" },
                          { value: 25000, label: "25,000" },
                          { value: 50000, label: "50,000 (WSJ-style)" },
                          { value: 100000, label: "100,000" },
                        ]}
                      />
                      <InputField
                        label="Expected annual return (%)"
                        type="number"
                        value={Number(currentInputs.mean_return) * 100}
                        onChange={(v) =>
                          handleNumericChange("mean_return", v / 100)
                        }
                        min={0}
                        max={15}
                        step={0.1}
                      />
                      <InputField
                        label="Volatility / standard deviation (%)"
                        type="number"
                        value={Number(currentInputs.volatility) * 100}
                        onChange={(v) =>
                          handleNumericChange("volatility", v / 100)
                        }
                        min={5}
                        max={30}
                        step={0.5}
                      />
                    </div>
                  </div>
                </div>
              )}

              <div className="mt-4 flex flex-col gap-2">
                <button
                  onClick={handleRunSimulation}
                  disabled={loading}
                  className="inline-flex items-center justify-center rounded-xl bg-primary text-white text-xs font-semibold px-4 py-2 shadow-sm hover:bg-primary-dark disabled:opacity-60 disabled:cursor-not-allowed w-full"
                >
                  {loading ? "Running simulation..." : "Run Simulation"}
                </button>
                <p className="text-[11px] text-gray-500">
                  {modelSubtitle}
                </p>
              </div>

              <AnimatePresence>
                {loading && (
                  <motion.div
                    initial={{ opacity: 0, y: 6 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: 6 }}
                    className="mt-3 flex items-center gap-2 rounded-lg border border-emerald-100 bg-emerald-50 px-3 py-2"
                  >
                    <div className="h-4 w-4 rounded-full border-2 border-emerald-500 border-t-transparent animate-spin" />
                    <p className="text-[11px] text-emerald-800">
                      {loadingMsg ||
                        "Running thousands of Monte Carlo paths. This may take a moment."}
                    </p>
                  </motion.div>
                )}
              </AnimatePresence>

              {error && (
                <div className="mt-3 flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 px-3 py-2">
                  <AlertCircle className="h-4 w-4 text-red-500 mt-[2px]" />
                  <p className="text-[11px] text-red-700">{error}</p>
                </div>
              )}
            </div>

            {/* Educational / context panel */}
            <div className="rounded-2xl bg-white border border-emerald-100 shadow-sm p-4 space-y-3">
              <h3 className="text-xs font-semibold text-primary-darker flex items-center gap-2">
                <Info className="h-4 w-4 text-primary-dark" />
                Why this model matters
              </h3>
              <p className="text-[11px] text-gray-600">
                This tool runs thousands of Monte Carlo paths to model how
                markets and taxes interact over decades. It compares three
                strategies: staying in a Traditional IRA with RMDs, converting
                all at once to a Roth, or converting gradually over time.
              </p>
              <ul className="text-[11px] text-gray-600 space-y-1 list-disc pl-4">
                <li>Win probability shows how often each strategy comes out ahead.</li>
                <li>
                  Heavy-tailed risk captures rare but severe market moves that
                  simple calculators often ignore.
                </li>
                <li>
                  The Advanced Model includes progressive tax brackets, RMD
                  timing, and capital gains interactions.
                </li>
              </ul>
              <p className="text-[11px] text-gray-500">
                Results are probabilistic, not guarantees. For personal advice,
                talk to a financial advisor or tax professional.
              </p>
            </div>
          </section>

          {/* Results Dashboard */}
          <section className="space-y-4">
            <div className="rounded-2xl bg-white border border-emerald-100 shadow-sm p-4">
              <div className="flex items-center justify-between mb-3">
                <div>
                  <h2 className="text-sm font-semibold text-primary-darker flex items-center gap-2">
                    <LineChart className="h-4 w-4 text-primary-dark" />
                    {modelType === "advanced"
                      ? "Advanced Model Results"
                      : "WSJ Baseline Results"}
                  </h2>
                  <p className="text-xs text-gray-500">
                    {modelType === "advanced"
                      ? "Progressive brackets, RMD rules, and multi-decade risk."
                      : "Flat tax rate, simplified structure, and WSJ-style logic."}
                  </p>
                </div>
              </div>

              {!activeResults ? (
                <div className="rounded-xl border border-dashed border-emerald-100 bg-bg-subtle p-4 text-xs text-gray-500">
                  <p className="font-semibold text-primary-darker mb-1">
                    No results yet
                  </p>
                  <p>
                    Configure your assumptions on the left, then click{" "}
                    <span className="font-semibold text-primary-dark">
                      Run Simulation
                    </span>{" "}
                    to see which strategy wins more often in your scenario.
                  </p>
                </div>
              ) : (
                <div className="space-y-4">
                  {/* Executive summary */}
                  {winner && (
                    <div className="rounded-xl border border-emerald-200 bg-gradient-to-r from-emerald-50 to-emerald-100 p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                      <div className="flex items-start gap-3">
                        <div className="flex h-9 w-9 items-center justify-center rounded-full bg-primary text-white shadow">
                          <Trophy className="h-5 w-5" />
                        </div>
                        <div>
                          <p className="text-[11px] font-semibold uppercase tracking-wide text-emerald-700">
                            Strategy most likely to win
                          </p>
                          <h3 className="text-sm font-bold text-primary-darker">
                            {winner.label}
                          </h3>
                          <p className="text-[11px] text-gray-600 mt-1">
                            In this configuration,{" "}
                            <span className="font-semibold text-primary-dark">
                              {winner.label}
                            </span>{" "}
                            produces the highest after-tax wealth in{" "}
                            <span className="font-semibold">
                              {(winner.winProbability * 100).toFixed(2)}%
                            </span>{" "}
                            of Monte Carlo simulations.
                          </p>
                          <p className="text-[11px] text-gray-600 mt-1">
                            That means this approach is more likely than the
                            others to leave you with more money at the end of
                            your retirement horizon given these assumptions.
                          </p>
                        </div>
                      </div>
                      {winner.stats && (
                        <div className="grid grid-cols-2 gap-3 text-[11px]">
                          <div>
                            <p className="text-gray-500 mb-1">Mean Final Wealth</p>
                            <p className="font-semibold text-primary-darker">
                              {formatCurrency(winner.stats.mean)}
                            </p>
                          </div>
                          <div>
                            <p className="text-gray-500 mb-1">Median Final Wealth</p>
                            <p className="font-semibold text-primary-darker">
                              {formatCurrency(winner.stats.median)}
                            </p>
                          </div>
                          <div>
                            <p className="text-gray-500 mb-1">5th percentile (downside)</p>
                            <p className="font-semibold text-gray-900">
                              {formatCurrency(winner.stats.p5)}
                            </p>
                          </div>
                          <div>
                            <p className="text-gray-500 mb-1">95th percentile (upside)</p>
                            <p className="font-semibold text-gray-900">
                              {formatCurrency(winner.stats.p95)}
                            </p>
                          </div>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Strategy cards */}
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                    {(activeResults.summary || []).map((row) => (
                      <StrategyCard
                        key={row.strategy}
                        strategy={row.strategy}
                        stats={row}
                        winProbability={
                          activeResults.win_probabilities?.[row.strategy] ?? 0
                        }
                        isWinner={winner && winner.strategyKey === row.strategy}
                      />
                    ))}
                  </div>

                  {/* Win probability + stats table */}
                  <div className="grid grid-cols-1 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1.1fr)] gap-4">
                    <WinProbabilityChart
                      winProbabilities={activeResults.win_probabilities}
                    />

                    <div className="rounded-2xl bg-white border border-gray-200 p-5 shadow-sm">
                      <h3 className="text-sm font-semibold text-primary-darker mb-2">
                        Detailed Statistics
                      </h3>
                      <p className="text-[11px] text-gray-500 mb-2">
                        Key distributional metrics for each strategy&apos;s
                        final after-tax wealth.
                      </p>
                      <div className="overflow-x-auto">
                        <table className="min-w-full text-[11px]">
                          <thead>
                            <tr className="text-left text-gray-500 border-b border-gray-100">
                              <th className="py-1 pr-3">Strategy</th>
                              <th className="py-1 pr-3">Mean</th>
                              <th className="py-1 pr-3">Median</th>
                              <th className="py-1 pr-3">5th %</th>
                              <th className="py-1 pr-3">25th %</th>
                              <th className="py-1 pr-3">75th %</th>
                              <th className="py-1 pr-3">95th %</th>
                            </tr>
                          </thead>
                          <tbody>
                            {(activeResults.summary || []).map((row) => (
                              <tr
                                key={row.strategy}
                                className="border-b border-gray-50"
                              >
                                <td className="py-1 pr-3 text-gray-700">
                                  {STRATEGY_LABELS[row.strategy] ||
                                    row.strategy}
                                </td>
                                <td className="py-1 pr-3">
                                  {formatCurrency(row.mean)}
                                </td>
                                <td className="py-1 pr-3">
                                  {formatCurrency(row.median)}
                                </td>
                                <td className="py-1 pr-3">
                                  {formatCurrency(row.p5)}
                                </td>
                                <td className="py-1 pr-3">
                                  {formatCurrency(row.p25 ?? row.p5)}
                                </td>
                                <td className="py-1 pr-3">
                                  {formatCurrency(row.p75 ?? row.p95)}
                                </td>
                                <td className="py-1 pr-3">
                                  {formatCurrency(row.p95)}
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                      <p className="mt-2 text-[11px] text-gray-500">
                        Use these numbers to understand not just the average,
                        but the range of outcomes each strategy can produce.
                      </p>
                    </div>
                  </div>

                  {/* Placeholder for deeper visualizations (wealth over time, taxes, etc.) */}
                  <div className="rounded-2xl border border-dashed border-emerald-100 bg-bg-subtle p-4 text-[11px] text-gray-500">
                    <p className="font-semibold text-primary-darker mb-1">
                      Wealth over time, outcome distributions, and tax impact
                    </p>
                    <p>
                      Your backend can expose year-by-year paths and tax
                      breakdowns. Once those endpoints are wired, this section
                      can show:
                    </p>
                    <ul className="list-disc pl-4 mt-1 space-y-1">
                      <li>Median wealth over time for each strategy</li>
                      <li>Histograms of final wealth outcomes</li>
                      <li>Cumulative taxes paid under each approach</li>
                      <li>
                        Head-to-head matrices (e.g., &quot;Strategy A beats B in
                        X% of scenarios&quot;)
                      </li>
                    </ul>
                  </div>
                </div>
              )}
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}

export default App;