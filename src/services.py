from typing import Dict, Any

from .config import UserInputs, MarketConfig, TaxConfig, SimulationConfig
from .simulation import run_all_strategies
from .analysis import summarize_all, compute_win_probabilities


def run_traditional_vs_roth(
    *,
    current_age: int,
    retirement_age: int,
    initial_balance: float,
    horizon_years: int,
    annual_spending: float = 0.0,
    filing_status: str = "single",
    n_paths: int = 50_000,
    mean_return: float = 0.06,
    volatility: float = 0.15,
) -> Dict[str, Any]:
    """
    Realistic 'Traditional v Roth IRA' simulation with progressive tax brackets.
    Returns a dict with summary statistics + win probabilities.
    """

    user = UserInputs(
        current_age=current_age,
        retirement_age=retirement_age,
        initial_traditional_balance=initial_balance,
        horizon_years_after_retirement=horizon_years,
        annual_spending=annual_spending,
        filing_status=filing_status,
    )

    mkt_cfg = MarketConfig(
        mean_return=mean_return,
        volatility=volatility,
        distribution="t",
        df_t=5,
    )

    tax_cfg = TaxConfig()  # progressive brackets
    sim_cfg = SimulationConfig(
        n_paths=n_paths,
        max_age=100,
        seed=42,
    )

    results = run_all_strategies(user, mkt_cfg, tax_cfg, sim_cfg)
    summary_df = summarize_all(results)
    win_probs = compute_win_probabilities(results)

    return {
        "summary": summary_df.to_dict(orient="records"),
        "win_probabilities": win_probs.to_dict(),
    }


def run_wsj_baseline(
    *,
    initial_balance: float,
    horizon_years: int = 10,
    flat_rate: float = 0.30,
    n_paths: int = 50_000,
    mean_return: float = 0.06,
    volatility: float = 0.15,
) -> Dict[str, Any]:
    """
    WSJ-style baseline model using a flat marginal tax rate (Horstmeyer-style).
    """

    user = UserInputs(
        current_age=73,
        retirement_age=73,
        initial_traditional_balance=initial_balance,
        horizon_years_after_retirement=horizon_years,
        annual_spending=0.0,
        filing_status="single",
    )

    mkt_cfg = MarketConfig(
        mean_return=mean_return,
        volatility=volatility,
        distribution="t",
        df_t=5,
    )

    # Flat tax: everything at the same marginal rate
    tax_cfg = TaxConfig(
        brackets=[(float("inf"), flat_rate)],
        cap_gains_rate=0.20,
        ss_taxation=False,
        medicare_irmaa=False,
    )

    sim_cfg = SimulationConfig(
        n_paths=n_paths,
        max_age=100,
        seed=123,
    )

    results = run_all_strategies(user, mkt_cfg, tax_cfg, sim_cfg)
    summary_df = summarize_all(results)
    win_probs = compute_win_probabilities(results)

    return {
        "summary": summary_df.to_dict(orient="records"),
        "win_probabilities": win_probs.to_dict(),
    }
