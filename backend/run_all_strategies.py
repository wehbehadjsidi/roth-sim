"""
Convenience script to run all strategies and generate complete analysis.

Run:
  python run_all_strategies.py
Optional:
  python run_all_strategies.py --quick
  python run_all_strategies.py --yes
"""

import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

from config import print_config_summary, STRATEGIES
from run_simulation import run_full_analysis


# ============================================================================
# MAIN FUNCTION
# ============================================================================

def main(skip_prompts: bool = False):
    print("\n" + "=" * 80)
    print("ROTH IRA CONVERSION SIMULATION - COMPLETE ANALYSIS")
    print("=" * 80)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    print_config_summary()

    if not skip_prompts:
        print("\nThis will run one full multi-scenario analysis (all configured tax scenarios).")
        response = input("\nProceed? (y/n): ").lower().strip()
        if response != "y":
            print("\nCancelled by user.")
            return None

    print("\n" + "=" * 80)
    print("RUNNING FULL ANALYSIS")
    print("=" * 80)

    results = run_full_analysis(verbose=True)

    print("\n" + "=" * 80)
    print("RECOMMENDATIONS")
    print("=" * 80)

    print_recommendations(results)

    if not skip_prompts:
        save_response = input("\nSave results to CSV? (y/n): ").lower().strip()
        if save_response == "y":
            save_results(results)

    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80 + "\n")

    return results


# ============================================================================
# RECOMMENDATIONS
# ============================================================================

def print_recommendations(results):
    summary_df = results["full_analysis"]["summary_table"]

    print("\nBased on the simulation results:")
    print("-" * 80)

    tax_rates = sorted(summary_df["tax_rate_numeric"].unique())

    for tax_rate in tax_rates:
        tax_rate_data = summary_df[summary_df["tax_rate_numeric"] == tax_rate]

        best_idx = tax_rate_data["mean_wealth"].idxmax()
        best_strategy = tax_rate_data.loc[best_idx]

        worst_idx = tax_rate_data["mean_wealth"].idxmin()
        worst_strategy = tax_rate_data.loc[worst_idx]

        advantage = best_strategy["mean_wealth"] - worst_strategy["mean_wealth"]
        advantage_pct = (advantage / worst_strategy["mean_wealth"]) * 100 if worst_strategy["mean_wealth"] != 0 else float("nan")

        print(f"\n{tax_rate * 100:.0f}% Effective Tax Rate Scenario:")
        print(f"  ✓ Best Strategy: {best_strategy['strategy']}")
        print(f"    Expected wealth: ${best_strategy['mean_wealth']:,.0f}")
        print(f"  ✗ Worst Strategy: {worst_strategy['strategy']}")
        print(f"    Expected wealth: ${worst_strategy['mean_wealth']:,.0f}")
        print(f"  Advantage: ${advantage:,.0f} ({advantage_pct:.1f}% better)")

    print("\n" + "-" * 80)
    print("\nGeneral Insights:")
    print("  • Results depend heavily on the assumed taxes, expected returns, and volatility")
    print("  • Strategy rankings can change across scenarios")
    print("  • Individual circumstances vary, consult a fee-only CFP or tax advisor")


# ============================================================================
# SAVE RESULTS
# ============================================================================

def save_results(results):
    os.makedirs("results", exist_ok=True)

    summary_df = results["full_analysis"]["summary_table"]
    filename = f"results/roth_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    summary_df.to_csv(filename, index=False)
    print(f"\n✓ Summary saved to: {filename}")

    for tax_rate, scenario_results in results["multi_scenario_results"].items():
        tax_rate_str = f"{tax_rate * 100:.0f}pct"

        rows = []
        for strategy_code, strat_results in scenario_results["strategies"].items():
            fw = strat_results["final_wealth"]

            rows.append({
                "tax_rate": float(tax_rate),
                "strategy_code": strategy_code,
                "strategy_name": STRATEGIES.get(strategy_code, {}).get("name", strategy_code),
                "mean": float(np.mean(fw)),
                "median": float(np.median(fw)),
                "std": float(np.std(fw)),
                "min": float(np.min(fw)),
                "max": float(np.max(fw)),
            })

        detail_df = pd.DataFrame(rows)
        detail_filename = f"results/roth_detail_{tax_rate_str}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        detail_df.to_csv(detail_filename, index=False)
        print(f"✓ Detailed results for {tax_rate * 100:.0f}% saved to: {detail_filename}")


# ============================================================================
# QUICK MODE
# ============================================================================

def quick_mode():
    print("\n" + "=" * 80)
    print("QUICK MODE - REDUCED SIMULATIONS")
    print("=" * 80)
    print("Running with 1,000 simulations per scenario for quick testing")
    print("=" * 80 + "\n")

    results = run_full_analysis(num_simulations=1000, verbose=True)

    print("\n✓ Quick mode complete!")
    print("  For full accuracy, run: python run_all_strategies.py")

    return results


# ============================================================================
# CLI
# ============================================================================

if __name__ == "__main__":
    args = set(sys.argv[1:])

    if "--quick" in args or "-q" in args:
        quick_mode()
    else:
        skip_prompts = ("--yes" in args or "-y" in args)
        main(skip_prompts=skip_prompts)