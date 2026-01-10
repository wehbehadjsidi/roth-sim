from __future__ import annotations

from typing import Optional, Sequence

from config import TaxConfig, IRMAAConfig, IRMAA_LAG_YEARS


def compute_ordinary_tax(taxable_income: float, tax_cfg: TaxConfig) -> float:
    """
    Compute tax owed on ordinary income using progressive brackets.

    Assumes tax_cfg.brackets is a list of (top_of_bracket_threshold, marginal_rate),
    e.g. [(11_600, 0.10), (47_150, 0.12), ..., (inf, 0.37)].

    Brackets do not need to be pre-sorted; we sort defensively.
    """
    if taxable_income <= 0:
        return 0.0

    tax = 0.0
    prev_threshold = 0.0
    remaining = taxable_income

    for threshold, rate in sorted(tax_cfg.brackets, key=lambda x: x[0]):
        span = threshold - prev_threshold
        income_in_bracket = min(remaining, span)

        # If span is non-positive (bad/duplicate thresholds) or nothing left to tax, stop.
        if income_in_bracket <= 0:
            break

        tax += income_in_bracket * rate
        remaining -= income_in_bracket
        prev_threshold = threshold

        if remaining <= 0:
            break

    return max(tax, 0.0)


def compute_capital_gains_tax(gain: float, tax_cfg: TaxConfig) -> float:
    """
    Compute tax on long-term capital gains (simplified flat rate).
    """
    if gain <= 0:
        return 0.0
    return gain * tax_cfg.cap_gains_rate


def compute_irmaa_cost(
    annual_income: float,
    irmaa_cfg: IRMAAConfig,
    *,
    lag_years: int = IRMAA_LAG_YEARS,
    income_history: Optional[Sequence[float]] = None,
    year_index: Optional[int] = None,
) -> float:
    """
    Compute annual Medicare Part B premium based on income tiers (IRMAA).

    This models the TOTAL Part B premium (base + IRMAA combined), annualized.

    Real-world note: IRMAA typically uses a lookback (commonly ~2 years). This function
    supports that:
      - If income_history and year_index are provided, we use income_history[year_index - lag_years]
      - If there isn't enough history yet (index < 0), we return 0.0 by default (no IRMAA assessed yet)
      - If income_history/year_index are not provided, we fall back to using annual_income directly

    Args:
        annual_income: Current-year MAGI (or your model's MAGI proxy), used if no history is provided.
        irmaa_cfg: IRMAAConfig containing brackets/premiums.
        lag_years: Number of years to look back for IRMAA income (default from config).
        income_history: Sequence of annual incomes (MAGI or proxy) by simulation year index.
        year_index: Current simulation year index into income_history (0-based).

    Returns:
        Annual Medicare Part B premium in dollars.
    """
    if lag_years < 0:
        raise ValueError("lag_years must be >= 0")

    # Select the income used for IRMAA determination
    income_used = annual_income
    if income_history is not None and year_index is not None:
        lag_idx = year_index - lag_years
        if lag_idx < 0:
            return 0.0  # not enough lookback history yet
        income_used = float(income_history[lag_idx])

    if income_used <= 0:
        return 0.0

    return irmaa_cfg.calculate_annual_cost(income_used)
