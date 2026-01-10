"""
Business Logic Layer for API
"""
import math
import numpy as np
from typing import Dict, Any

from config import (
    DEFAULT_TAX_CONFIG,
    TaxConfig,
    TEST_TAX_RATES,
    EXPECTED_RETURN,
    VOLATILITY,
    NUM_SIMULATIONS,
    STRATEGIES,
    FEDERAL_TAX_BRACKETS_2024,
    CAPITAL_GAINS_TAX_RATE,
)
from simulation import run_simulation, run_multiple_tax_scenarios
from analysis import (
    analyze_single_simulation,
    compare_strategies,
    calculate_probability_best,
)


# ============================================================================
# REQUEST VALIDATION
# ============================================================================

def validate_simulation_params(params: Dict[str, Any]) -> Dict[str, Any]:
    validated: Dict[str, Any] = {}

    # Capital gains rate (allow override always)
    cap_gains_rate = params.get("cap_gains_rate", CAPITAL_GAINS_TAX_RATE)
    if not isinstance(cap_gains_rate, (int, float)) or not (0 <= cap_gains_rate <= 1):
        raise ValueError("cap_gains_rate must be between 0 and 1")
    cap_gains_rate = float(cap_gains_rate)

    # Tax brackets (optional)
    tax_brackets = params.get("tax_brackets", None)

    if tax_brackets is not None:
        if not isinstance(tax_brackets, list):
            raise ValueError("tax_brackets must be a list of [threshold, rate] pairs")

        cleaned_brackets = []
        for i, bracket in enumerate(tax_brackets):
            if not isinstance(bracket, (list, tuple)) or len(bracket) != 2:
                raise ValueError(f"Each bracket must be [threshold, rate]. Bracket #{i} got: {bracket!r}")

            raw_threshold, raw_rate = bracket

            # -------------------------
            # Normalize threshold
            # -------------------------
            threshold = raw_threshold

            # JSON cannot represent Infinity; JS Infinity becomes null (None in Python)
            if threshold is None:
                threshold = float("inf")

            # Accept strings: "inf", "Infinity", "100000"
            if isinstance(threshold, str):
                t = threshold.strip().lower()
                if t in ("inf", "infinity"):
                    threshold = float("inf")
                else:
                    try:
                        threshold = float(threshold)
                    except ValueError:
                        raise ValueError(
                            f"Bracket threshold must be a non-negative number or Infinity. "
                            f"Bracket #{i} threshold got: {raw_threshold!r}"
                        )

            # Reject NaN explicitly
            if isinstance(threshold, float) and math.isnan(threshold):
                raise ValueError(
                    f"Bracket threshold cannot be NaN. Bracket #{i} threshold got: {raw_threshold!r}"
                )

            # ✅ Allow Infinity, otherwise threshold must be >= 0
            if not isinstance(threshold, (int, float)) or (
                not math.isinf(threshold) and threshold < 0
            ):
                raise ValueError(
                    f"Bracket threshold must be a non-negative number or Infinity. "
                    f"Bracket #{i} threshold got: {raw_threshold!r}"
                )

            # -------------------------
            # Normalize + validate rate
            # -------------------------
            try:
                rate = float(raw_rate)
            except (TypeError, ValueError):
                raise ValueError(f"Tax rate must be a number between 0 and 1. Bracket #{i} rate got: {raw_rate!r}")

            if not (0 <= rate <= 1):
                raise ValueError(f"Tax rate must be between 0 and 1. Bracket #{i} rate got: {raw_rate!r}")

            cleaned_brackets.append((float(threshold), float(rate)))

        validated["tax_config"] = TaxConfig(
            brackets=cleaned_brackets,
            cap_gains_rate=cap_gains_rate,
        )
    else:
        # Use default brackets but allow cap gains override
        validated["tax_config"] = TaxConfig(
            brackets=list(DEFAULT_TAX_CONFIG.brackets),
            cap_gains_rate=cap_gains_rate,
        )

    # Expected return
    expected_return = params.get("expected_return", EXPECTED_RETURN)
    if not isinstance(expected_return, (int, float)) or not (-0.5 <= expected_return <= 0.5):
        raise ValueError("expected_return must be between -0.5 and 0.5")
    validated["expected_return"] = float(expected_return)

    # Volatility
    volatility = params.get("volatility", VOLATILITY)
    if not isinstance(volatility, (int, float)) or not (0 <= volatility <= 1):
        raise ValueError("volatility must be between 0 and 1")
    validated["volatility"] = float(volatility)

    # Num simulations
    num_sims = params.get("num_simulations", NUM_SIMULATIONS)
    if not isinstance(num_sims, int) or not (100 <= num_sims <= 1_000_000):
        raise ValueError("num_simulations must be between 100 and 1,000,000")
    validated["num_simulations"] = int(num_sims)

    # Random seed
    seed = params.get("random_seed", None)
    if seed is not None and not isinstance(seed, int):
        raise ValueError("random_seed must be an integer")
    validated["random_seed"] = int(seed) if seed is not None else None

    return validated


# ============================================================================
# RESPONSE FORMATTING
# ============================================================================

def format_tax_config_for_response(tax_config: Any) -> Dict[str, Any]:
    """
    Always return JSON-safe tax config.
    - Converts infinite thresholds to the string "inf"
    - Normalizes bracket formats
    """
    def norm_threshold(x: Any) -> Any:
        if isinstance(x, (int, float)) and math.isinf(x):
            return "inf"
        if isinstance(x, str) and x.strip().lower() in ("inf", "infinity"):
            return "inf"
        return float(x)

    def norm_rate(x: Any) -> float:
        return float(x)

    # If tax_config is already a dict
    if isinstance(tax_config, dict):
        brackets = tax_config.get("brackets", [])
        cap_gains_rate = float(tax_config.get("cap_gains_rate", 0.0))

        normalized = []
        for b in brackets:
            if isinstance(b, dict):
                threshold = b.get("threshold")
                rate = b.get("rate")
            else:
                threshold, rate = b

            normalized.append({
                "threshold": norm_threshold(threshold),
                "rate": norm_rate(rate),
            })

        return {
            "brackets": normalized,
            "cap_gains_rate": cap_gains_rate,
        }

    # Otherwise assume TaxConfig object
    return {
        "brackets": [
            {
                "threshold": norm_threshold(threshold),
                "rate": norm_rate(rate),
            }
            for threshold, rate in tax_config.brackets
        ],
        "cap_gains_rate": float(tax_config.cap_gains_rate),
    }

def format_simulation_response(simulation_results: Dict[str, Any]) -> Dict[str, Any]:
    params = simulation_results["parameters"]
    response = {
        "parameters": {
            "tax_config": format_tax_config_for_response(params.get("tax_config")),
            "expected_return": float(params["expected_return"]),
            "volatility": float(params["volatility"]),
            "num_simulations": int(params["num_simulations"]),
            "num_years": int(params.get("num_years", 0)),
        },
        "execution_time": float(simulation_results["execution_time"]),
        "strategies": {},
    }

    for strategy_name, strategy_results in simulation_results["strategies"].items():
        final_wealth = strategy_results["final_wealth"]

        response["strategies"][strategy_name] = {
            "name": STRATEGIES[strategy_name]["name"],
            "description": STRATEGIES[strategy_name]["description"],
            "statistics": {
                "mean": float(np.mean(final_wealth)),
                "median": float(np.median(final_wealth)),
                "std": float(np.std(final_wealth)),
                "min": float(np.min(final_wealth)),
                "max": float(np.max(final_wealth)),
                "p10": float(np.percentile(final_wealth, 10)),
                "p25": float(np.percentile(final_wealth, 25)),
                "p75": float(np.percentile(final_wealth, 75)),
                "p90": float(np.percentile(final_wealth, 90)),
            },
        }

    return response


def format_analysis_response(simulation_results: Dict[str, Any]) -> Dict[str, Any]:
    response = format_simulation_response(simulation_results)

    comparisons = compare_strategies(simulation_results)
    probabilities = calculate_probability_best(simulation_results)

    response["analysis"] = {
        "comparisons": [
            {
                "strategy_a": comp["strategy_a"],
                "strategy_b": comp["strategy_b"],
                "absolute_difference": float(comp["absolute_difference"]),
                "percent_difference": float(comp["percent_difference"]),
                "win_rate_a": float(comp["win_rate_a"]),
                "better_strategy": comp["better_strategy"],
            }
            for comp in comparisons.values()
        ],
        "probability_best": sorted(
            [
                {
                    "strategy": strategy_code,
                    "name": data["name"],
                    "probability_best": float(data["probability_best"]),
                    "times_best": int(data["times_best"]),
                }
                for strategy_code, data in probabilities.items()
            ],
            key=lambda x: x["probability_best"],
            reverse=True,
        ),
    }

    return response


def format_multi_scenario_response(multi_scenario_results: Dict[str, Any]) -> Dict[str, Any]:
    response = {"scenarios": {}, "summary": []}

    for scenario_key, simulation_results in multi_scenario_results.items():
        response["scenarios"][scenario_key] = format_analysis_response(simulation_results)

    for i, rate in enumerate(TEST_TAX_RATES, 1):
        scenario_key = f"scenario_{i}"
        if scenario_key not in multi_scenario_results:
            continue

        sim = multi_scenario_results[scenario_key]
        scenario_summary = {
            "tax_rate": f"{rate*100:.0f}%",
            "tax_rate_numeric": float(rate),
            "strategies": {},
        }

        for strategy_name, strategy_results in sim["strategies"].items():
            fw = strategy_results["final_wealth"]
            scenario_summary["strategies"][strategy_name] = {
                "name": STRATEGIES[strategy_name]["name"],
                "mean_wealth": float(np.mean(fw)),
                "median_wealth": float(np.median(fw)),
            }

        best_code, best_obj = max(
            scenario_summary["strategies"].items(),
            key=lambda x: x[1]["mean_wealth"],
        )
        scenario_summary["best_strategy"] = {"name": best_obj["name"], "code": best_code}

        response["summary"].append(scenario_summary)

    return response


# ============================================================================
# SERVICE FUNCTIONS
# ============================================================================
def run_simulation_service(params: Dict[str, Any]) -> Dict[str, Any]:
    v = validate_simulation_params(params)

    sim = run_simulation(
        tax_config=v["tax_config"],
        expected_return=v["expected_return"],
        volatility=v["volatility"],
        num_simulations=v["num_simulations"],
        random_seed=v["random_seed"],
        verbose=False,
    )

    return format_simulation_response(sim)


def run_analysis_service(params: Dict[str, Any]) -> Dict[str, Any]:
    v = validate_simulation_params(params)

    sim = run_simulation(
        tax_config=v["tax_config"],
        expected_return=v["expected_return"],
        volatility=v["volatility"],
        num_simulations=v["num_simulations"],
        random_seed=v["random_seed"],
        verbose=False,
    )

    return format_analysis_response(sim)


def run_multi_scenario_service(params: Dict[str, Any]) -> Dict[str, Any]:
    params_copy = dict(params)
    params_copy["tax_brackets"] = [
        [float(t), float(r)] for t, r in FEDERAL_TAX_BRACKETS_2024
    ]
    v = validate_simulation_params(params_copy)

    tax_scenarios = [
        TaxConfig(brackets=[(float("inf"), rate)], cap_gains_rate=CAPITAL_GAINS_TAX_RATE)
        for rate in TEST_TAX_RATES
    ]

    multi = run_multiple_tax_scenarios(
        tax_scenarios=tax_scenarios,
        expected_return=v["expected_return"],
        volatility=v["volatility"],
        num_simulations=v["num_simulations"],
        random_seed=v["random_seed"],
        verbose=False,
    )

    return format_multi_scenario_response(multi)


# ============================================================================
# STANDARDIZED RESPONSES
# ============================================================================
def create_error_response(error: Exception) -> Dict[str, Any]:
    return {
        "success": False,
        "error": {"type": type(error).__name__, "message": str(error)},
    }


def create_success_response(data: Dict[str, Any]) -> Dict[str, Any]:
    return {"success": True, "data": data}
