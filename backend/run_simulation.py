"""
Main Entry Point for Roth IRA Conversion Simulation

Usage:
    python run_simulation.py

Or programmatically:
    from run_simulation import run_full_analysis
    results = run_full_analysis()
"""

import sys
import os
from datetime import datetime

# Ensure modules can be imported
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import (
    DEFAULT_TAX_CONFIG,
    TaxConfig,
    TEST_TAX_RATES,
    EXPECTED_RETURN,
    VOLATILITY,
    NUM_SIMULATIONS,
    CAPITAL_GAINS_TAX_RATE,
    print_config_summary,
)
from simulation import run_simulation, run_multiple_tax_scenarios
from analysis import create_analysis_report, analyze_multiple_tax_rates


# ============================================================================
# MAIN ANALYSIS FUNCTIONS
# ============================================================================

def run_single_analysis(
    tax_config=DEFAULT_TAX_CONFIG,
    expected_return=EXPECTED_RETURN,
    volatility=VOLATILITY,
    num_simulations=NUM_SIMULATIONS,
    verbose=True,
):
    """
    Run a complete analysis for a single tax scenario.
    """
    if verbose:
        print("\n" + "=" * 80)
        print("ROTH IRA CONVERSION ANALYSIS - SINGLE SCENARIO")
        print("=" * 80)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)

    simulation_results = run_simulation(
        tax_config=tax_config,
        expected_return=expected_return,
        volatility=volatility,
        num_simulations=num_simulations,
        verbose=verbose,
    )

    if verbose:
        print("\nAnalyzing results...")

    analysis_report = create_analysis_report(simulation_results)

    if verbose:
        print("\n" + "=" * 80)
        print("ANALYSIS COMPLETE")
        print("=" * 80)
        print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80 + "\n")

    return {
        "simulation_results": simulation_results,
        "analysis_report": analysis_report,
    }


def run_full_analysis(
    expected_return=EXPECTED_RETURN,
    volatility=VOLATILITY,
    num_simulations=NUM_SIMULATIONS,
    verbose=True,
):
    """
    Run complete analysis across multiple simplified (flat) tax rate scenarios.

    Tests TEST_TAX_RATES (ex: 10%, 20%, 30%) as flat-rate TaxConfigs.
    """
    if verbose:
        print("\n" + "=" * 80)
        print("ROTH IRA CONVERSION ANALYSIS - FULL MULTI-SCENARIO")
        print("=" * 80)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)

    # Build flat-rate TaxConfig scenarios
    tax_scenarios = [
        TaxConfig(brackets=[(float("inf"), rate)], cap_gains_rate=CAPITAL_GAINS_TAX_RATE)
        for rate in TEST_TAX_RATES
    ]

    multi_scenario_results = run_multiple_tax_scenarios(
        tax_scenarios=tax_scenarios,
        expected_return=expected_return,
        volatility=volatility,
        num_simulations=num_simulations,
        verbose=verbose,
    )

    # Convert to format expected by analyze_multiple_tax_rates: {tax_rate: simulation_results}
    results_by_tax_rate = {}
    for idx, rate in enumerate(TEST_TAX_RATES, start=1):
        results_by_tax_rate[rate] = multi_scenario_results[f"scenario_{idx}"]

    if verbose:
        print("\n" + "=" * 80)
        print("ANALYZING RESULTS ACROSS ALL TAX RATES")
        print("=" * 80)

    full_analysis = analyze_multiple_tax_rates(results_by_tax_rate)

    if verbose:
        print("\n" + "=" * 80)
        print("SUMMARY TABLE: ALL STRATEGIES ACROSS ALL TAX RATES")
        print("=" * 80)
        print("\n" + str(full_analysis["summary_table"].to_string(index=False)))
        print("\n" + "=" * 80)

        print("\nBEST STRATEGY BY TAX RATE:")
        print("-" * 80)

        summary_df = full_analysis["summary_table"]
        for tax_rate in TEST_TAX_RATES:
            tax_rate_data = summary_df[summary_df["tax_rate_numeric"] == tax_rate]
            best_idx = tax_rate_data["mean_wealth"].idxmax()
            best_strategy = tax_rate_data.loc[best_idx]

            print(f"\n{tax_rate * 100:.0f}% Tax Rate:")
            print(f"  Best Strategy: {best_strategy['strategy']}")
            print(f"  Mean Wealth: ${best_strategy['mean_wealth']:,.0f}")

        print("\n" + "=" * 80)
        print("FULL ANALYSIS COMPLETE")
        print("=" * 80)
        print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80 + "\n")

    return {
        "multi_scenario_results": results_by_tax_rate,
        "full_analysis": full_analysis,
    }


# ============================================================================
# QUICK RUN
# ============================================================================

def quick_test():
    print("\n" + "=" * 80)
    print("QUICK TEST MODE")
    print("=" * 80)
    print("Running with 1,000 simulations for fast validation")
    print("=" * 80 + "\n")

    results = run_single_analysis(
        num_simulations=1000,
        verbose=True,
    )

    print("\n✓ Quick test complete!")
    print("  To run full simulation with 100,000 paths, use:")
    print("  python run_simulation.py --full\n")

    return results


# ============================================================================
# CLI
# ============================================================================

def print_help():
    print("\n" + "=" * 80)
    print("ROTH IRA CONVERSION SIMULATION - HELP")
    print("=" * 80)
    print("\nUsage: python run_simulation.py [options]")
    print("\nOptions:")
    print("  --quick, -q     Run quick test with 1,000 simulations")
    print("  --single, -s    Run single scenario (progressive tax brackets)")
    print("  --full, -f      Run full analysis across simplified tax rates")
    print("  --help, -h      Show this help message")
    print("=" * 80 + "\n")


def main():
    print_config_summary()

    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()

        if mode in ["--quick", "-q"]:
            return quick_test()
        if mode in ["--full", "-f"]:
            return run_full_analysis(verbose=True)
        if mode in ["--single", "-s"]:
            return run_single_analysis(verbose=True)
        if mode in ["--help", "-h"]:
            print_help()
            return None

        print(f"\nUnknown option: {mode}")
        print_help()
        return None

    print("\nRunning default single scenario analysis...")
    print("(Use --help to see other options)\n")
    return run_single_analysis(verbose=True)


# ============================================================================
# PROGRAMMATIC
# ============================================================================

def run_custom_scenario(
    tax_config=DEFAULT_TAX_CONFIG,
    expected_return=0.06,
    volatility=0.10,
    num_simulations=100000,
):
    return run_single_analysis(
        tax_config=tax_config,
        expected_return=expected_return,
        volatility=volatility,
        num_simulations=num_simulations,
        verbose=True,
    )


if __name__ == "__main__":
    main()