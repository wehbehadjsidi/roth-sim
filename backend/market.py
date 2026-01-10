"""
Market return simulation for Monte Carlo analysis

This module generates random market returns for all simulation paths.
Returns are drawn from a normal distribution with configurable mean and volatility.

Each simulation path gets its own sequence of annual returns, allowing us to
model uncertainty in investment outcomes.
"""

import numpy as np
from config import (
    NUM_SIMULATIONS,
    EXPECTED_RETURN,
    VOLATILITY,
    RANDOM_SEED,
    get_simulation_years,
)


# ============================================================================
# RETURN GENERATION
# ============================================================================

def generate_annual_returns(
    num_simulations=NUM_SIMULATIONS,
    num_years=None,
    expected_return=EXPECTED_RETURN,
    volatility=VOLATILITY,
    seed=RANDOM_SEED,
):
    """
    Generate random annual returns for Monte Carlo simulation.

    Returns are drawn independently each year from a normal distribution.

    Args:
        num_simulations (int): Number of Monte Carlo paths
        num_years (int): Number of years to simulate
        expected_return (float): Mean annual return (0.06 = 6%)
        volatility (float): Standard deviation of returns
        seed (int or None): Random seed for reproducibility

    Returns:
        np.ndarray: Shape (num_simulations, num_years)
    """
    if num_years is None:
        num_years = get_simulation_years()

    if seed is not None:
        np.random.seed(seed)

    returns = np.random.normal(
        loc=expected_return,
        scale=volatility,
        size=(num_simulations, num_years)
    )

    return returns


def apply_returns_to_balance(initial_balance, returns):
    """
    Apply a sequence of annual returns to an initial balance.

    Args:
        initial_balance (float or np.ndarray): Starting balance
        returns (np.ndarray): Annual returns

    Returns:
        np.ndarray: Balance at end of each year
    """
    growth_factors = 1 + returns
    cumulative_growth = np.cumprod(growth_factors, axis=-1)
    balances = initial_balance * cumulative_growth

    return balances


def simulate_account_growth(
    initial_balance,
    num_simulations=NUM_SIMULATIONS,
    num_years=None,
    expected_return=EXPECTED_RETURN,
    volatility=VOLATILITY,
    seed=RANDOM_SEED,
):
    """
    Simulate account growth using Monte Carlo returns.

    Returns:
        tuple: (balances, returns)
    """
    returns = generate_annual_returns(
        num_simulations=num_simulations,
        num_years=num_years,
        expected_return=expected_return,
        volatility=volatility,
        seed=seed,
    )

    balances = apply_returns_to_balance(initial_balance, returns)

    return balances, returns


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def get_return_statistics(returns):
    """
    Calculate summary statistics for generated returns.
    """
    return {
        "mean": np.mean(returns),
        "std": np.std(returns),
        "min": np.min(returns),
        "max": np.max(returns),
        "median": np.median(returns),
        "p10": np.percentile(returns, 10),
        "p90": np.percentile(returns, 90),
    }


def apply_single_year_return(balance, annual_return):
    """
    Apply a single year's return to a balance.
    """
    return balance * (1 + annual_return)


# ============================================================================
# VALIDATION
# ============================================================================

def validate_market_functions():
    """
    Run validation tests on market simulation functions.
    """
    returns = generate_annual_returns(100, 10, 0.06, 0.10, seed=42)
    assert returns.shape == (100, 10)

    mean_return = np.mean(returns)
    assert abs(mean_return - 0.06) < 0.03

    assert apply_single_year_return(1_000_000, 0.06) == 1_060_000
    assert apply_single_year_return(1_000_000, -0.10) == 900_000

    test_returns = np.array([0.06, 0.08, -0.02])
    balances = apply_returns_to_balance(1_000_000, test_returns)
    expected_final = 1_000_000 * 1.06 * 1.08 * 0.98
    assert np.isclose(balances[-1], expected_final)

    balances, returns = simulate_account_growth(1_000_000, 100, 10, 0.06, 0.10, seed=42)
    assert balances.shape == (100, 10)
    assert returns.shape == (100, 10)

    print("All market function validations passed")


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    validate_market_functions()

    print("\nMarket Return Simulation Summary\n")

    returns = generate_annual_returns()
    stats = get_return_statistics(returns)

    print(f"Expected return: {EXPECTED_RETURN * 100:.1f}%")
    print(f"Volatility: {VOLATILITY * 100:.1f}%")
    print(f"Mean simulated return: {stats['mean'] * 100:.2f}%")
    print(f"Std dev: {stats['std'] * 100:.2f}%")

    balances, _ = simulate_account_growth(1_000_000)
    final_balances = balances[:, -1]

    print("\nFinal Balance Statistics")
    print(f"Average: ${np.mean(final_balances):,.0f}")
    print(f"Median: ${np.median(final_balances):,.0f}")
    print(f"10th percentile: ${np.percentile(final_balances, 10):,.0f}")
    print(f"90th percentile: ${np.percentile(final_balances, 90):,.0f}")

    expected_value = 1_000_000 * (1 + EXPECTED_RETURN) ** get_simulation_years()
    print(f"\nTheoretical expected value: ${expected_value:,.0f}")
