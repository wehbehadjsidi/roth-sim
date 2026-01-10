/// <reference types="vite/client" />

/**
 * API Service for Roth IRA Conversion Simulator
 * Connects to Python Flask backend
 */

import axios, { AxiosError } from 'axios';

// API Configuration
const API_BASE_URL = (import.meta.env.VITE_API_URL as string) || 'http://localhost:5001';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000, // 2 minutes for simulations
  headers: {
    'Content-Type': 'application/json',
  },
});

// ============================================================================
// TYPE DEFINITIONS
// ============================================================================

// Allow "inf" so JSON can represent Infinity safely
export type ThresholdValue = number | 'inf';

// Also allow null/undefined defensively (we normalize before sending)
export type TaxBracketInput = [ThresholdValue | null | undefined, number];

export interface SimulationParams {
  tax_brackets?: TaxBracketInput[]; // Optional custom brackets
  cap_gains_rate?: number;
  expected_return: number; // As decimal (e.g., 0.06 for 6%)
  volatility: number; // As decimal (e.g., 0.10 for 10%)
  num_simulations?: number;
  random_seed?: number;
}

export interface StrategyStatistics {
  mean: number;
  median: number;
  std: number;
  min: number;
  max: number;
  p10: number;
  p25: number;
  p75: number;
  p90: number;
}

export interface StrategyResult {
  name: string;
  description: string;
  statistics: StrategyStatistics;
}

// Success wrapper from backend
export interface SimulationResponseSuccess {
  success: true;
  data: {
    parameters: {
      tax_config: {
        brackets: { threshold: number; rate: number }[];
        cap_gains_rate: number;
      };
      expected_return: number;
      volatility: number;
      num_simulations: number;
    };
    execution_time: number;
    strategies: {
      traditional_only: StrategyResult;
      one_time_conversion: StrategyResult;
      gradual_conversion: StrategyResult;
    };
    analysis?: {
      comparisons: Array<{
        strategy_a: string;
        strategy_b: string;
        absolute_difference: number;
        percent_difference: number;
        win_rate_a: number;
        better_strategy: string;
      }>;
      probability_best: Array<{
        strategy: string;
        name: string;
        probability_best: number;
        times_best: number;
      }>;
    };
  };
}

export interface ApiError {
  success: false;
  error: {
    type: string;
    message: string;
  };
}

export type SimulationResponse = SimulationResponseSuccess | ApiError;

// ============================================================================
// HELPERS
// ============================================================================

function normalizeTaxBrackets(brackets?: TaxBracketInput[]): TaxBracketInput[] | undefined {
  if (!brackets) return undefined;

  return brackets.map(([t, r]) => {
    // Convert Infinity/NaN/null/undefined to "inf" (JSON-safe)
    if (t === null || t === undefined) return ['inf', r];

    if (typeof t === 'number') {
      if (!Number.isFinite(t)) return ['inf', r];
      return [t, r];
    }

    // string: allow "inf"
    const s = String(t).trim().toLowerCase();
    if (s === 'inf' || s === 'infinity') return ['inf', r];

    // If it's some other string, attempt to parse number
    const parsed = Number(s);
    if (!Number.isFinite(parsed)) return ['inf', r];
    return [parsed, r];
  });
}

// ============================================================================
// API FUNCTIONS
// ============================================================================

/**
 * Health check - verify API is running
 */
export async function healthCheck(): Promise<boolean> {
  try {
    const response = await apiClient.get('/api/health');
    return response.data.success === true;
  } catch (error) {
    console.error('Health check failed:', error);
    return false;
  }
}

/**
 * Run simulation for all three strategies
 * GUARANTEES: returns success payload or throws an Error
 */
export async function runSimulation(params: SimulationParams): Promise<SimulationResponseSuccess> {
  try {
    const payload: SimulationParams = {
      ...params,
      tax_brackets: normalizeTaxBrackets(params.tax_brackets),
    };

    const response = await apiClient.post<SimulationResponse>('/api/analyze', payload);

    // If backend returned error shape, throw it so UI doesn't try to read data.strategies
    if (!response.data || response.data.success !== true) {
      const msg =
        (response.data as ApiError | undefined)?.error?.message ||
        'Failed to run simulation';
      throw new Error(msg);
    }

    return response.data; // success: true
  } catch (error) {
    if (axios.isAxiosError(error)) {
      const axiosError = error as AxiosError<ApiError>;
      throw new Error(
        axiosError.response?.data?.error?.message ||
        'Failed to run simulation'
      );
    }
    throw error;
  }
}

/**
 * Run multi-scenario analysis (multiple tax rates)
 */
export async function runMultiScenario(
  params: Omit<SimulationParams, 'tax_brackets'>
): Promise<any> {
  try {
    const response = await apiClient.post('/api/multi-scenario', params);
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      const axiosError = error as AxiosError<ApiError>;
      throw new Error(
        axiosError.response?.data?.error?.message ||
        'Failed to run multi-scenario analysis'
      );
    }
    throw error;
  }
}

/**
 * Get API configuration (default parameters, available options)
 */
export async function getConfig(): Promise<any> {
  try {
    const response = await apiClient.get('/api/config');
    return response.data;
  } catch (error) {
    console.error('Failed to get config:', error);
    throw error;
  }
}

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

/**
 * Convert percentage inputs to decimal for API
 */
export function convertParamsForApi(frontendInputs: {
  startingBalance: number;
  expectedReturn: number; // Percentage (6 = 6%)
  volatility: number; // Percentage (10 = 10%)
  taxRate: number; // Percentage (30 = 30%)
  capitalGainsRate: number; // Percentage (20 = 20%)
}): SimulationParams {
  return {
    expected_return: frontendInputs.expectedReturn / 100,
    volatility: frontendInputs.volatility / 100,
    cap_gains_rate: frontendInputs.capitalGainsRate / 100,

    // For simplified testing: single "flat" bracket for all income.
    // Use "inf" (JSON-safe) instead of Infinity.
    tax_brackets: [['inf', frontendInputs.taxRate / 100]],

    num_simulations: 100000,
  };
}

/**
 * Format API response for frontend display
 */
export function formatResponseForFrontend(
  response: SimulationResponseSuccess,
  strategyId: 'traditional' | 'onetime' | 'gradual'
) {
  const strategyKey =
    strategyId === 'traditional' ? 'traditional_only' :
    strategyId === 'onetime' ? 'one_time_conversion' :
    'gradual_conversion';

  const strategy = response.data.strategies[strategyKey];

  const distribution = generateDistributionFromStats(strategy.statistics);
  const timeline = generateTimelineFromStats(strategy.statistics);

  return {
    median: strategy.statistics.median,
    percentile10: strategy.statistics.p10,
    percentile90: strategy.statistics.p90,
    distribution,
    timeline,
    executionTime: response.data.execution_time,
    parameters: response.data.parameters,
  };
}

/**
 * Generate distribution histogram from statistics
 * This is an approximation - backend could provide actual distribution
 */
function generateDistributionFromStats(stats: StrategyStatistics) {
  const { min, max, median } = stats;

  const numBins = 10;
  const binWidth = (max - min) / numBins;

  const distribution = [];
  for (let i = 0; i < numBins; i++) {
    const rangeStart = min + i * binWidth;
    const rangeEnd = min + (i + 1) * binWidth;

    const midpoint = (rangeStart + rangeEnd) / 2;
    const distance = Math.abs(midpoint - median);
    const maxDistance = max - median;
    const count = Math.max(0, 100 - (distance / maxDistance) * 80);

    distribution.push({
      range: `$${(rangeStart / 1000000).toFixed(1)}M - $${(rangeEnd / 1000000).toFixed(1)}M`,
      count: Math.round(count),
    });
  }

  return distribution;
}

/**
 * Generate timeline projection from statistics
 * This is an approximation - backend could provide actual year-by-year data
 */
function generateTimelineFromStats(stats: StrategyStatistics) {
  const { p10, median, p90 } = stats;
  const startAge = 72;
  const endAge = 82;
  const startingBalance = 1000000;

  const timeline = [];
  for (let age = startAge; age <= endAge; age++) {
    const progress = (age - startAge) / (endAge - startAge);

    timeline.push({
      age,
      p10: startingBalance + (p10 - startingBalance) * progress,
      median: startingBalance + (median - startingBalance) * progress,
      p90: startingBalance + (p90 - startingBalance) * progress,
    });
  }

  return timeline;
}

export default {
  healthCheck,
  runSimulation,
  runMultiScenario,
  getConfig,
  convertParamsForApi,
  formatResponseForFrontend,
};
