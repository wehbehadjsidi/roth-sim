"""
Roth IRA Conversion Strategy Implementations (TaxConfig version with IRMAA)

Implements:
1) traditional_only
2) one_time_conversion
3) gradual_conversion

All taxes are computed via TaxConfig progressive brackets (ordinary)
and TaxConfig cap gains rate (capital gains).

IRMAA (Medicare Part B total premium) is applied each year.
IMPORTANT: IRMAA uses a lookback (configured via IRMAA_LAG_YEARS in config).
"""

from __future__ import annotations

import numpy as np

from config import (
    STARTING_BALANCE,
    START_AGE,
    END_AGE,
    RMD_START_AGE,
    RMD_RATE,
    CONVERSION_AGE,
    GRADUAL_CONVERSION_AMOUNT,
    GRADUAL_CONVERSION_YEARS,
    DEFAULT_TAX_CONFIG,
    DEFAULT_IRMAA_CONFIG,
    IRMAA_ENABLED,
    IRMAA_LAG_YEARS,
)
from taxes import compute_ordinary_tax, compute_capital_gains_tax
from market import apply_single_year_return


def calculate_rmd(balance: np.ndarray, rmd_rate: float) -> np.ndarray:
    return balance * float(rmd_rate)


def _annual_part_b_premium_from_income(income_for_irmaa: float, irmaa_cfg) -> float:
    """
    Returns TOTAL annual Part B premium (base + IRMAA).

    We want base premium even if income is 0, so we use max(income, 1.0)
    since IRMAA brackets are keyed off positive thresholds.
    """
    income_used = max(float(income_for_irmaa), 1.0)
    return float(irmaa_cfg.calculate_annual_cost(income_used))


def _vector_irmaa_premiums(income_vec: np.ndarray, irmaa_cfg) -> np.ndarray:
    """
    Vectorized-ish wrapper (list comprehension) to compute annual Part B premium
    for each simulation path.
    """
    return np.array([_annual_part_b_premium_from_income(x, irmaa_cfg) for x in income_vec], dtype=float)


def _lagged_income(history: list[np.ndarray], year_idx: int, lag_years: int) -> np.ndarray:
    """
    Get lagged income for IRMAA determination. If insufficient history, return zeros.
    """
    lag_idx = year_idx - int(lag_years)
    if lag_idx < 0:
        return np.zeros_like(history[0])
    return history[lag_idx]


# ============================================================================
# STRATEGY 1: TRADITIONAL IRA ONLY (with IRMAA)
# ============================================================================

def strategy_traditional_only(
    returns: np.ndarray,
    tax_config=DEFAULT_TAX_CONFIG,
    irmaa_config=DEFAULT_IRMAA_CONFIG,
):
    """
    Strategy 1: Traditional IRA Only - No Roth Conversion

    Cash flows:
    - If age >= RMD_START_AGE: take RMD, pay ordinary tax, deposit after-tax to brokerage.
    - Brokerage & Traditional both earn returns annually.
    - Liquidate both at end (traditional taxed as ordinary, brokerage taxed on gains).

    IRMAA:
    - Each year you pay Medicare Part B premium (base + IRMAA).
    - Premium is determined by lagged income using IRMAA_LAG_YEARS.
    - We use a simplified MAGI proxy: that year's RMD amount (0 before RMD start).
    - Premium is paid first from that year's after-tax RMD cash flow; any shortfall is
      paid from existing brokerage balance (not from traditional).
    """
    num_simulations, num_years = returns.shape

    traditional_balance = np.full(num_simulations, STARTING_BALANCE, dtype=float)
    brokerage_balance = np.zeros(num_simulations, dtype=float)
    brokerage_cost_basis = np.zeros(num_simulations, dtype=float)

    total_irmaa_paid = np.zeros(num_simulations, dtype=float)

    # Income proxy history for IRMAA lookback (per-year arrays)
    income_history: list[np.ndarray] = []

    for year_idx in range(num_years):
        current_age = START_AGE + year_idx
        year_return = returns[:, year_idx]

        # Income proxy for this year (RMD, else 0)
        income_proxy = np.zeros(num_simulations, dtype=float)

        if current_age >= RMD_START_AGE:
            rmd = calculate_rmd(traditional_balance, RMD_RATE)
            income_proxy = rmd.copy()

            # Ordinary tax on RMD
            rmd_tax = np.array([compute_ordinary_tax(float(x), tax_config) for x in rmd], dtype=float)
            after_tax_cash = rmd - rmd_tax

            # Reduce traditional by the gross RMD
            traditional_balance -= rmd

            # Deposit after-tax cash to brokerage
            brokerage_balance += after_tax_cash
            brokerage_cost_basis += after_tax_cash

        income_history.append(income_proxy)

        # Apply IRMAA premium for this year based on lagged income
        if IRMAA_ENABLED:
            income_for_irmaa = _lagged_income(income_history, year_idx, IRMAA_LAG_YEARS)
            irmaa_premium = _vector_irmaa_premiums(income_for_irmaa, irmaa_config)

            total_irmaa_paid += irmaa_premium

            # Pay premium: first from brokerage (since after-tax cash already deposited),
            # but if brokerage is too small, allow it to go to zero (no negative balances).
            pay_from_brokerage = np.minimum(brokerage_balance, irmaa_premium)
            brokerage_balance -= pay_from_brokerage
            # any unpaid remainder is ignored (you can choose to allow negatives, but this keeps it stable)

        # Apply market returns at end of year
        traditional_balance = apply_single_year_return(traditional_balance, year_return)
        brokerage_balance = apply_single_year_return(brokerage_balance, year_return)

    # Liquidation at end
    traditional_tax = np.array([compute_ordinary_tax(float(x), tax_config) for x in traditional_balance], dtype=float)
    traditional_after_tax = traditional_balance - traditional_tax

    gains = np.maximum(brokerage_balance - brokerage_cost_basis, 0.0)
    gains_tax = np.array([compute_capital_gains_tax(float(g), tax_config) for g in gains], dtype=float)
    brokerage_after_tax = brokerage_balance - gains_tax

    final_wealth = traditional_after_tax + brokerage_after_tax

    return {
        "final_wealth": final_wealth,
        "traditional_balance": traditional_balance,
        "traditional_after_tax": traditional_after_tax,
        "brokerage_balance": brokerage_balance,
        "brokerage_after_tax": brokerage_after_tax,
        "brokerage_cost_basis": brokerage_cost_basis,
        "total_irmaa_paid": total_irmaa_paid,
    }


# ============================================================================
# STRATEGY 2: ONE-TIME CONVERSION (with IRMAA)
# ============================================================================

def strategy_one_time_conversion(
    returns: np.ndarray,
    tax_config=DEFAULT_TAX_CONFIG,
    irmaa_config=DEFAULT_IRMAA_CONFIG,
):
    """
    Strategy 2: One-Time Roth Conversion at Age 72

    Mechanics:
    - Convert entire Traditional IRA at age 72.
    - Pay ordinary income tax on the conversion (withheld from conversion).
    - Net goes into Roth, which grows tax-free.

    IRMAA:
    - You pay Part B premium every year.
    - Premium is determined using lagged income (IRMAA_LAG_YEARS).
    - Income proxy: conversion amount occurs at age 72 (year_idx=0), then 0 afterward.
    - The conversion impacts premiums in the lagged year(s), not necessarily the same year.
    """
    num_simulations, num_years = returns.shape

    # Conversion at age 72 (year 0)
    conversion_amount = float(STARTING_BALANCE)
    conversion_tax = float(compute_ordinary_tax(conversion_amount, tax_config))
    net_to_roth = conversion_amount - conversion_tax

    roth_balance = np.full(num_simulations, net_to_roth, dtype=float)
    total_irmaa_paid = np.zeros(num_simulations, dtype=float)

    # Income proxy history for IRMAA lookback
    income_history: list[np.ndarray] = []
    income_history.append(np.full(num_simulations, conversion_amount, dtype=float))  # year 0 conversion income

    for year_idx in range(num_years):
        year_return = returns[:, year_idx]

        # For years after year 0, income proxy is 0 (no RMDs, no conversions)
        if year_idx > 0:
            income_history.append(np.zeros(num_simulations, dtype=float))

        # Apply IRMAA premium for this year based on lagged income
        if IRMAA_ENABLED:
            income_for_irmaa = _lagged_income(income_history, year_idx, IRMAA_LAG_YEARS)
            irmaa_premium = _vector_irmaa_premiums(income_for_irmaa, irmaa_config)

            total_irmaa_paid += irmaa_premium
            # Pay premium from Roth balance
            pay_from_roth = np.minimum(roth_balance, irmaa_premium)
            roth_balance -= pay_from_roth

        roth_balance = apply_single_year_return(roth_balance, year_return)

    return {
        "final_wealth": roth_balance,
        "roth_balance": roth_balance,
        "conversion_tax": conversion_tax,
        "net_converted": net_to_roth,
        "total_irmaa_paid": total_irmaa_paid,
    }


# ============================================================================
# STRATEGY 3: GRADUAL CONVERSION (with IRMAA)
# ============================================================================

def strategy_gradual_conversion(
    returns: np.ndarray,
    tax_config=DEFAULT_TAX_CONFIG,
    irmaa_config=DEFAULT_IRMAA_CONFIG,
):
    """
    Strategy 3: Gradual Roth Conversion over 10 Years

    Mechanics:
    - Convert up to $100k/year starting at age 72 for 10 years (ages 72–81).
    - Taxes withheld each year from the conversion amount.
    - Roth grows tax-free.
    - At age 82, liquidate any remaining Traditional (ordinary tax).

    IRMAA:
    - Pay Part B premium every year.
    - Premium determined via lagged income (IRMAA_LAG_YEARS).
    - Income proxy: each year's conversion amount (0 in years with no conversion).
    - Elevated premiums can persist after conversions due to lookback.
    """
    num_simulations, num_years = returns.shape

    traditional_balance = np.full(num_simulations, STARTING_BALANCE, dtype=float)
    roth_balance = np.zeros(num_simulations, dtype=float)

    total_conversion_tax = np.zeros(num_simulations, dtype=float)
    total_irmaa_paid = np.zeros(num_simulations, dtype=float)

    income_history: list[np.ndarray] = []

    for year_idx in range(num_years):
        current_age = START_AGE + year_idx
        year_return = returns[:, year_idx]

        # conversion_year: 0 at age 72, 1 at 73, ..., 9 at 81
        conversion_year = current_age - CONVERSION_AGE

        income_proxy = np.zeros(num_simulations, dtype=float)

        if 0 <= conversion_year < GRADUAL_CONVERSION_YEARS:
            conversion_amount = np.minimum(traditional_balance, float(GRADUAL_CONVERSION_AMOUNT))
            income_proxy = conversion_amount.copy()

            conversion_tax = np.array([compute_ordinary_tax(float(x), tax_config) for x in conversion_amount], dtype=float)
            net_to_roth = conversion_amount - conversion_tax

            traditional_balance -= conversion_amount
            roth_balance += net_to_roth

            total_conversion_tax += conversion_tax

        income_history.append(income_proxy)

        # Apply IRMAA premium for this year based on lagged income
        if IRMAA_ENABLED:
            income_for_irmaa = _lagged_income(income_history, year_idx, IRMAA_LAG_YEARS)
            irmaa_premium = _vector_irmaa_premiums(income_for_irmaa, irmaa_config)

            total_irmaa_paid += irmaa_premium
            pay_from_roth = np.minimum(roth_balance, irmaa_premium)
            roth_balance -= pay_from_roth

        traditional_balance = apply_single_year_return(traditional_balance, year_return)
        roth_balance = apply_single_year_return(roth_balance, year_return)

    # Liquidation
    traditional_tax = np.array([compute_ordinary_tax(float(x), tax_config) for x in traditional_balance], dtype=float)
    traditional_after_tax = traditional_balance - traditional_tax

    final_wealth = roth_balance + traditional_after_tax

    return {
        "final_wealth": final_wealth,
        "roth_balance": roth_balance,
        "roth_after_tax": roth_balance,
        "traditional_balance": traditional_balance,
        "traditional_after_tax": traditional_after_tax,
        "total_conversion_tax": total_conversion_tax,
        "total_irmaa_paid": total_irmaa_paid,
    }


# ============================================================================
# STRATEGY DISPATCH
# ============================================================================

def execute_strategy(
    strategy_name: str,
    returns: np.ndarray,
    tax_config=DEFAULT_TAX_CONFIG,
    irmaa_config=DEFAULT_IRMAA_CONFIG,
):
    strategies = {
        "traditional_only": strategy_traditional_only,
        "one_time_conversion": strategy_one_time_conversion,
        "gradual_conversion": strategy_gradual_conversion,
    }

    if strategy_name not in strategies:
        raise ValueError(f"Invalid strategy: {strategy_name}. Must be one of {list(strategies.keys())}")

    return strategies[strategy_name](returns, tax_config, irmaa_config)
