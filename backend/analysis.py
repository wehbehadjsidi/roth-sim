"""
Results Analysis and Statistics

This module analyzes simulation results and produces:
- Summary statistics (mean, median, percentiles)
- Strategy comparisons
- Distribution analysis
- Performance rankings
- Formatted output for reporting

Takes raw simulation results and produces actionable insights.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from typing import Dict, Any

from config import STRATEGIES


# ============================================================================
# STATISTICAL ANALYSIS
# ============================================================================

def calculate_summary_statistics(final_wealth_array: np.ndarray) -> Dict[str, Any]:
    """
    Calculate summary stats for a wealth distribution.
    """
    arr = np.asarray(final_wealth_array, dtype=float)

    mean = float(np.mean(arr)) if len(arr) else float("nan")
    std = float(np.std(arr)) if len(arr) else float("nan")

    return {
        "mean": mean,
        "median": float(np.median(arr)) if len(arr) else float("nan"),
        "std": std,
        "min": float(np.min(arr)) if len(arr) else float("nan"),
        "max": float(np.max(arr)) if len(arr) else float("nan"),
        "p10": float(np.percentile(arr, 10)) if len(arr) else float("nan"),
        "p25": float(np.percentile(arr, 25)) if len(arr) else float("nan"),
        "p75": float(np.percentile(arr, 75)) if len(arr) else float("nan"),
        "p90": float(np.percentile(arr, 90)) if len(arr) else float("nan"),
        "coefficient_of_variation": float(std / mean) if (len(arr) and mean != 0) else float("nan"),
        "count": int(len(arr)),
    }


def analyze_single_simulation(simulation_results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze results from one simulation run (one scenario).
    """
    analysis: Dict[str, Any] = {
        "parameters": simulation_results.get("parameters", {}),
        "strategy_statistics": {},
        "rankings": {},
    }

    strategies_dict = simulation_results["strategies"]

    # per-strategy stats
    for strategy_code, strategy_results in strategies_dict.items():
        final_wealth = np.asarray(strategy_results["final_wealth"], dtype=float)

        stats = calculate_summary_statistics(final_wealth)

        analysis["strategy_statistics"][strategy_code] = {
            "name": STRATEGIES[strategy_code]["name"],
            "statistics": stats,
            "raw_data": final_wealth,  # keep for internal use
        }

    # rankings by mean
    strategy_means = {
        code: analysis["strategy_statistics"][code]["statistics"]["mean"]
        for code in strategies_dict.keys()
    }
    ranked = sorted(strategy_means.items(), key=lambda x: x[1], reverse=True)

    analysis["rankings"]["by_mean_wealth"] = [
        {
            "rank": i + 1,
            "strategy": code,
            "strategy_name": STRATEGIES[code]["name"],
            "mean_wealth": float(mean_val),
        }
        for i, (code, mean_val) in enumerate(ranked)
    ]

    return analysis


# ============================================================================
# COMPARATIVE ANALYSIS
# ============================================================================

def compare_strategies(simulation_results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Pairwise comparisons: mean diffs + win rates.
    """
    strategies = simulation_results["strategies"]
    strategy_codes = list(strategies.keys())

    comparisons: Dict[str, Any] = {}

    for i, a in enumerate(strategy_codes):
        for b in strategy_codes[i + 1 :]:
            wealth_a = np.asarray(strategies[a]["final_wealth"], dtype=float)
            wealth_b = np.asarray(strategies[b]["final_wealth"], dtype=float)

            mean_a = float(np.mean(wealth_a))
            mean_b = float(np.mean(wealth_b))

            absolute_diff = mean_a - mean_b
            percent_diff = (absolute_diff / mean_b) * 100 if mean_b != 0 else float("nan")
            win_rate_a = float(np.mean(wealth_a > wealth_b) * 100)

            key = f"{a}_vs_{b}"
            comparisons[key] = {
                "strategy_a": STRATEGIES[a]["name"],
                "strategy_b": STRATEGIES[b]["name"],
                "mean_wealth_a": mean_a,
                "mean_wealth_b": mean_b,
                "absolute_difference": absolute_diff,
                "percent_difference": percent_diff,
                "win_rate_a": win_rate_a,
                "better_strategy": a if absolute_diff > 0 else b,
            }

    return comparisons


def calculate_probability_best(simulation_results: Dict[str, Any]) -> Dict[str, Any]:
    """
    For each path, which strategy had the max wealth? Return % wins.
    """
    strategies = simulation_results["strategies"]
    strategy_codes = list(strategies.keys())

    wealth_arrays = np.array(
        [np.asarray(strategies[c]["final_wealth"], dtype=float) for c in strategy_codes]
    )  # (num_strategies, num_sims)

    best_idx = np.argmax(wealth_arrays, axis=0)

    probabilities: Dict[str, Any] = {}
    for i, code in enumerate(strategy_codes):
        wins = int(np.sum(best_idx == i))
        prob = float((wins / len(best_idx)) * 100) if len(best_idx) else float("nan")

        probabilities[code] = {
            "name": STRATEGIES[code]["name"],
            "probability_best": prob,
            "times_best": wins,
        }

    return probabilities


# ============================================================================
# MULTI-SCENARIO ANALYSIS
# ============================================================================

def create_summary_table_across_tax_rates(multi_scenario_results: Dict[float, Dict[str, Any]]) -> pd.DataFrame:
    """
    Build a DataFrame comparing strategies across tax rates.
    multi_scenario_results format: {tax_rate: simulation_results}
    """
    rows = []

    for tax_rate, simulation_results in sorted(multi_scenario_results.items(), key=lambda x: x[0]):
        for strategy_code, strategy_results in simulation_results["strategies"].items():
            fw = np.asarray(strategy_results["final_wealth"], dtype=float)

            rows.append({
                "tax_rate": f"{tax_rate*100:.0f}%",
                "tax_rate_numeric": float(tax_rate),
                "strategy": STRATEGIES[strategy_code]["name"],
                "strategy_code": strategy_code,
                "mean_wealth": float(np.mean(fw)),
                "median_wealth": float(np.median(fw)),
                "p10_wealth": float(np.percentile(fw, 10)),
                "p90_wealth": float(np.percentile(fw, 90)),
                "std_wealth": float(np.std(fw)),
            })

    return pd.DataFrame(rows)


def analyze_multiple_tax_rates(multi_scenario_results: Dict[float, Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze multiple scenarios keyed by tax rate.
    """
    analysis_by_tax_rate: Dict[float, Any] = {}

    for tax_rate, simulation_results in multi_scenario_results.items():
        analysis_by_tax_rate[tax_rate] = {
            "single_simulation_analysis": analyze_single_simulation(simulation_results),
            "strategy_comparisons": compare_strategies(simulation_results),
            "probability_best": calculate_probability_best(simulation_results),
        }

    summary_table = create_summary_table_across_tax_rates(multi_scenario_results)

    return {
        "by_tax_rate": analysis_by_tax_rate,
        "summary_table": summary_table,
    }


# ============================================================================
# FORMATTED OUTPUT / REPORT
# ============================================================================

def print_analysis_summary(analysis: Dict[str, Any]) -> None:
    print("\n" + "=" * 80)
    print("ANALYSIS SUMMARY")
    print("=" * 80)

    params = analysis.get("parameters", {})
    if params:
        print("\nSimulation Parameters:")
        for k, v in params.items():
            if k == "tax_config":
                print("  tax_config: (see config)")
            else:
                print(f"  {k}: {v}")

    print("\nStrategy Performance:")
    print("-" * 80)
    for _, strat in analysis["strategy_statistics"].items():
        stats = strat["statistics"]
        print(f"\n{strat['name']}:")
        print(f"  Mean:   ${stats['mean']:,.0f}")
        print(f"  Median: ${stats['median']:,.0f}")
        print(f"  P10:    ${stats['p10']:,.0f}")
        print(f"  P90:    ${stats['p90']:,.0f}")
        print(f"  Std:    ${stats['std']:,.0f}")

    print("\nStrategy Rankings (by Mean Wealth):")
    print("-" * 80)
    for row in analysis["rankings"]["by_mean_wealth"]:
        print(f"  {row['rank']}. {row['strategy_name']:<40} ${row['mean_wealth']:>15,.0f}")

    print("=" * 80 + "\n")


def print_comparison_summary(comparisons: Dict[str, Any]) -> None:
    print("\n" + "=" * 80)
    print("STRATEGY COMPARISONS")
    print("=" * 80)

    for _, c in comparisons.items():
        print(f"\n{c['strategy_a']} vs {c['strategy_b']}:")
        print(f"  Mean Wealth Difference: ${c['absolute_difference']:,.0f}")
        print(f"  Percentage Difference:  {c['percent_difference']:.2f}%")
        print(f"  Win Rate (Strategy A):  {c['win_rate_a']:.1f}%")
        print(f"  Better Strategy Code:   {c['better_strategy']}")

    print("=" * 80 + "\n")


def print_probability_best(probabilities: Dict[str, Any]) -> None:
    print("\n" + "=" * 80)
    print("PROBABILITY OF BEST OUTCOME")
    print("=" * 80)

    sorted_probs = sorted(probabilities.items(), key=lambda x: x[1]["probability_best"], reverse=True)

    for _, data in sorted_probs:
        print(f"  {data['name']:<40} {data['probability_best']:>6.2f}%  ({data['times_best']:,} times)")

    print("=" * 80 + "\n")


def create_analysis_report(simulation_results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create a complete analysis report for ONE simulation scenario.
    Returns dict with analysis + comparisons + probabilities.
    """
    analysis = analyze_single_simulation(simulation_results)
    comparisons = compare_strategies(simulation_results)
    probabilities = calculate_probability_best(simulation_results)

    # Print summaries (nice for CLI)
    print_analysis_summary(analysis)
    print_comparison_summary(comparisons)
    print_probability_best(probabilities)

    return {
        "analysis": analysis,
        "comparisons": comparisons,
        "probabilities": probabilities,
    }