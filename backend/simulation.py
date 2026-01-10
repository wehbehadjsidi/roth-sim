"""
Monte Carlo Simulation Orchestrator

Coordinates the simulation process:
1. Generate market returns for all Monte Carlo paths
2. Run each strategy using the same returns
3. Collect and organize results
4. Return structured output for analysis

This is the main simulation engine that brings together market.py and strategies.py.
"""

import time
from typing import Dict, Any, List, Optional
import numpy as np

from config import (
    NUM_SIMULATIONS,
    EXPECTED_RETURN,
    VOLATILITY,
    TEST_TAX_RATES,
    DEFAULT_TAX_CONFIG,
    DEFAULT_IRMAA_CONFIG,
    TaxConfig,
    STRATEGIES,
    RANDOM_SEED,
    get_simulation_years,
    CAPITAL_GAINS_TAX_RATE,
    IRMAA_ENABLED,
    IRMAA_LAG_YEARS,
)
from market import generate_annual_returns
from strategies import execute_strategy


# ============================================================================
# HELPERS
# ============================================================================

def serialize_tax_config(tax_config: TaxConfig) -> Dict[str, Any]:
    """Convert TaxConfig into a JSON-serializable dict."""
    return {
        "brackets": [(float(t), float(r)) for (t, r) in tax_config.brackets],
        "cap_gains_rate": float(tax_config.cap_gains_rate),
    }


# ============================================================================
# MAIN SIMULATION FUNCTION
# ============================================================================

def run_simulation(
    tax_config: TaxConfig = DEFAULT_TAX_CONFIG,
    expected_return: float = EXPECTED_RETURN,
    volatility: float = VOLATILITY,
    num_simulations: int = NUM_SIMULATIONS,
    random_seed: Optional[int] = RANDOM_SEED,
    verbose: bool = True,
    include_raw_returns: bool = False,
) -> Dict[str, Any]:
    """
    Run a Monte Carlo simulation for all three strategies under ONE tax_config scenario.
    """
    start_time = time.time()
    num_years = get_simulation_years()

    if verbose:
        print("\n" + "=" * 70)
        print("RUNNING MONTE CARLO SIMULATION")
        print("=" * 70)
        print(f"Simulations: {num_simulations:,}")
        print(f"Years: {num_years}")
        print(f"Expected Return: {expected_return * 100:.1f}%")
        print(f"Volatility: {volatility * 100:.1f}%")
        print("Tax System: Progressive brackets (TaxConfig)")
        print(f"IRMAA: {'Enabled' if IRMAA_ENABLED else 'Disabled'} ({IRMAA_LAG_YEARS}-year lookback)")
        print("=" * 70)

    # 1) Market returns
    if verbose:
        print("\n[1/4] Generating market returns...")

    returns = generate_annual_returns(
        num_simulations=num_simulations,
        num_years=num_years,
        expected_return=expected_return,
        volatility=volatility,
        seed=random_seed,
    )

    if verbose:
        print(f"      Generated {returns.shape[0]:,} paths × {returns.shape[1]} years")
        print(f"      Mean return: {np.mean(returns) * 100:.2f}%")
        print(f"      Std dev: {np.std(returns) * 100:.2f}%")

    # 2) Strategy 1
    if verbose:
        print("\n[2/4] Running Strategy 1: Traditional IRA Only...")

    results_traditional = execute_strategy("traditional_only", returns, tax_config, DEFAULT_IRMAA_CONFIG)

    if verbose:
        avg_wealth = np.mean(results_traditional["final_wealth"])
        avg_irmaa = np.mean(results_traditional.get("total_irmaa_paid", 0))
        print(f"      Average final wealth: ${avg_wealth:,.0f}")
        print(f"      Average total IRMAA: ${avg_irmaa:,.0f}")

    # 3) Strategy 2
    if verbose:
        print("\n[3/4] Running Strategy 2: One-Time Roth Conversion...")

    results_one_time = execute_strategy("one_time_conversion", returns, tax_config, DEFAULT_IRMAA_CONFIG)

    if verbose:
        avg_wealth = np.mean(results_one_time["final_wealth"])
        avg_irmaa = np.mean(results_one_time.get("total_irmaa_paid", 0))
        print(f"      Average final wealth: ${avg_wealth:,.0f}")
        print(f"      Average total IRMAA: ${avg_irmaa:,.0f}")

    # 4) Strategy 3
    if verbose:
        print("\n[4/4] Running Strategy 3: Gradual Roth Conversion...")

    results_gradual = execute_strategy("gradual_conversion", returns, tax_config, DEFAULT_IRMAA_CONFIG)

    if verbose:
        avg_wealth = np.mean(results_gradual["final_wealth"])
        avg_irmaa = np.mean(results_gradual.get("total_irmaa_paid", 0))
        print(f"      Average final wealth: ${avg_wealth:,.0f}")
        print(f"      Average total IRMAA: ${avg_irmaa:,.0f}")

    execution_time = time.time() - start_time

    if verbose:
        print(f"\n✓ Simulation complete in {execution_time:.2f} seconds")
        print("=" * 70 + "\n")

    returns_block: Dict[str, Any] = {
        "mean": float(np.mean(returns)),
        "std": float(np.std(returns)),
        "min": float(np.min(returns)),
        "max": float(np.max(returns)),
    }
    if include_raw_returns:
        returns_block["data"] = returns

    return {
        "parameters": {
            "tax_config": serialize_tax_config(tax_config),
            "expected_return": float(expected_return),
            "volatility": float(volatility),
            "num_simulations": int(num_simulations),
            "num_years": int(num_years),
            "random_seed": random_seed,
        },
        "returns": returns_block,
        "strategies": {
            "traditional_only": results_traditional,
            "one_time_conversion": results_one_time,
            "gradual_conversion": results_gradual,
        },
        "execution_time": execution_time,
    }


# ============================================================================
# MULTI-SCENARIO SIMULATION
# ============================================================================

def run_multiple_tax_scenarios(
    tax_scenarios: Optional[List[TaxConfig]] = None,
    expected_return: float = EXPECTED_RETURN,
    volatility: float = VOLATILITY,
    num_simulations: int = NUM_SIMULATIONS,
    random_seed: Optional[int] = RANDOM_SEED,
    verbose: bool = True,
) -> Dict[str, Any]:
    """
    Run simulations for multiple TaxConfig scenarios.
    If tax_scenarios is None, build flat-rate scenarios from TEST_TAX_RATES.
    """
    if tax_scenarios is None:
        tax_scenarios = [
            TaxConfig(brackets=[(float("inf"), float(rate))], cap_gains_rate=CAPITAL_GAINS_TAX_RATE)
            for rate in TEST_TAX_RATES
        ]

    if verbose:
        print("\n" + "=" * 70)
        print("RUNNING MULTI-SCENARIO SIMULATION")
        print("=" * 70)
        print(f"Testing {len(tax_scenarios)} tax scenarios")
        print("=" * 70)

    results_by_scenario: Dict[str, Any] = {}

    for i, tc in enumerate(tax_scenarios, 1):
        scenario_seed = (random_seed + i) if (random_seed is not None) else None

        if verbose:
            print(f"\n{'=' * 70}")
            print(f"SCENARIO {i}/{len(tax_scenarios)}")
            print(f"TaxConfig: {serialize_tax_config(tc)}")
            print(f"{'=' * 70}")

        results_by_scenario[f"scenario_{i}"] = run_simulation(
            tax_config=tc,
            expected_return=expected_return,
            volatility=volatility,
            num_simulations=num_simulations,
            random_seed=scenario_seed,
            verbose=verbose,
        )

    if verbose:
        print("\n" + "=" * 70)
        print("ALL SCENARIOS COMPLETE")
        print("=" * 70 + "\n")

    return results_by_scenario


def run_multiple_tax_rates(*args, **kwargs):
    """Alias for older naming. Keeps compatibility with services.py/server.py."""
    return run_multiple_tax_scenarios(*args, **kwargs)


# ============================================================================
# QUICK TEST
# ============================================================================

def run_quick_test(num_simulations: int = 1000) -> Dict[str, Any]:
    print("\n" + "=" * 70)
    print("RUNNING QUICK TEST")
    print("=" * 70)
    print("This is a fast validation run with fewer simulations")
    print("=" * 70)

    results = run_simulation(
        num_simulations=num_simulations,
        verbose=True,
        include_raw_returns=False,
    )

    print("\n✓ Quick test complete - simulation is working correctly!")
    return results


if __name__ == "__main__":
    print("\nRunning quick validation test...")
    test_results = run_quick_test(num_simulations=1000)

    print("\n" + "=" * 70)
    print("QUICK TEST SUMMARY")
    print("=" * 70)

    for strategy_name, strategy_results in test_results["strategies"].items():
        avg_wealth = np.mean(strategy_results["final_wealth"])
        median_wealth = np.median(strategy_results["final_wealth"])
        avg_irmaa = np.mean(strategy_results.get("total_irmaa_paid", 0))

        strategy_display_name = STRATEGIES[strategy_name]["name"]
        print(f"\n{strategy_display_name}:")
        print(f"  Average final wealth: ${avg_wealth:,.0f}")
        print(f"  Median final wealth: ${median_wealth:,.0f}")
        print(f"  Average IRMAA paid: ${avg_irmaa:,.0f}")

    print("\n" + "=" * 70)
    print("\nTo run full simulation, use:")
    print("  from backend.simulation import run_simulation")
    print("  results = run_simulation()")
    print("=" * 70 + "\n")
