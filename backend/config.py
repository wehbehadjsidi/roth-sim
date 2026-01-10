"""
Configuration file for Roth IRA Conversion Strategy Simulation

Centralizes all parameters and assumptions so every module stays consistent.

Scope (Project 1):
- Single individual
- Age 72 to 82 (evaluate results at end of age 82)
- $1,000,000 Traditional IRA at age 72
- Compare three strategies:
  1) Traditional only with RMDs routed to taxable brokerage
  2) One-time Roth conversion at age 72 (taxes withheld from conversion)
  3) Gradual Roth conversion of $100k/year for 10 years (taxes withheld each year),
     then liquidate any remaining Traditional balance at age 82

Notes:
- IRMAA (Income-Related Monthly Adjustment Amount) for Medicare Part B is modeled.
- IMPORTANT: In reality, IRMAA is based on MAGI from ~2 years prior. This model supports that via IRMAA_LAG_YEARS.
- The model uses flat/constant marginal tax rates for comparability (10%, 20%, 30%),
  not progressive brackets, unless you explicitly switch the tax mode later.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple


# ============================================================================
# TAX ASSUMPTIONS (Flat marginal rates for comparability)
# ============================================================================

# Keep a single "default" that matches one of the tested scenarios
PRIMARY_MARGINAL_TAX_RATE = 0.30
DEFAULT_MARGINAL_TAX_RATE = PRIMARY_MARGINAL_TAX_RATE

# Tax rates used for the multi-scenario runs
MARGINAL_TAX_RATES: List[float] = [0.10, 0.20, 0.30]

# Long-term capital gains tax rate for taxable brokerage liquidation
CAPITAL_GAINS_TAX_RATE = 0.20


# ============================================================================
# OPTIONAL: Progressive brackets (not used by default)
# If you do not plan to implement progressive taxation, you can delete this.
# ============================================================================

@dataclass(frozen=True)
class TaxConfig:
    """Progressive tax config (optional)."""
    brackets: List[Tuple[float, float]]  # (threshold, rate)
    cap_gains_rate: float


# 2024 Federal Tax Brackets (Single Filer) — optional reference
# Format: (income_threshold, marginal_rate)
FEDERAL_TAX_BRACKETS_2024: List[Tuple[float, float]] = [
    (11_600, 0.10),
    (47_150, 0.12),
    (100_525, 0.22),
    (191_950, 0.24),
    (243_725, 0.32),
    (609_350, 0.35),
    (float("inf"), 0.37),
]

DEFAULT_TAX_CONFIG = TaxConfig(
    brackets=FEDERAL_TAX_BRACKETS_2024,
    cap_gains_rate=CAPITAL_GAINS_TAX_RATE,
)

# For backwards compatibility with earlier drafts
TEST_TAX_RATES = MARGINAL_TAX_RATES


# ============================================================================
# IRMAA (INCOME-RELATED MONTHLY ADJUSTMENT AMOUNT) CONFIGURATION
# Medicare Part B Only (2024)
# ============================================================================

# Flag to enable/disable IRMAA modeling
IRMAA_ENABLED = True  # Set to False to disable IRMAA calculations

# IRMAA is determined using MAGI from a prior year (commonly ~2-year lookback).
# Set to 0 if you intentionally want "same-year" IRMAA impact.
IRMAA_LAG_YEARS = 2


@dataclass(frozen=True)
class IRMAAConfig:
    """
    IRMAA (Income-Related Monthly Adjustment Amount) for Medicare Part B,
    based on Modified Adjusted Gross Income (MAGI).

    Brackets represent TOTAL Part B monthly premiums (base + IRMAA), not just the surcharge.
    """
    brackets: List[Tuple[float, float]]  # (income_threshold, monthly_total_premium)

    def calculate_annual_cost(self, annual_income: float) -> float:
        """
        Calculate annual Medicare Part B premium based on income.

        Args:
            annual_income: Modified Adjusted Gross Income (MAGI)

        Returns:
            Annual Medicare Part B premium (monthly × 12)
        """
        if annual_income <= 0 or not self.brackets:
            return 0.0

        for threshold, premium in self.brackets:
            if annual_income <= threshold:
                return premium * 12

        # Unreachable if last threshold is inf, but kept for safety.
        return self.brackets[-1][1] * 12


# 2024 Medicare Part B IRMAA Brackets (Single Filer)
# Format: (income_threshold, monthly_total_premium)
IRMAA_BRACKETS_2024_PART_B: List[Tuple[float, float]] = [
    (103_000, 174.70),      # <= $103k
    (129_000, 244.60),      # $103k - $129k
    (161_000, 349.40),      # $129k - $161k
    (193_000, 454.20),      # $161k - $193k
    (500_000, 559.00),      # $193k - $500k
    (float("inf"), 594.00), # > $500k
]

# Create default IRMAA configuration
DEFAULT_IRMAA_CONFIG = IRMAAConfig(brackets=IRMAA_BRACKETS_2024_PART_B)


# ============================================================================
# SIMULATION PARAMETERS
# ============================================================================

NUM_SIMULATIONS = 100_000
RANDOM_SEED = 42  # set to None for true randomness


# ============================================================================
# ACCOUNT PARAMETERS
# ============================================================================

STARTING_BALANCE = 1_000_000

CONVERSION_AGE = 72
START_AGE = 72
END_AGE = 82

RMD_START_AGE = 73


# ============================================================================
# MARKET ASSUMPTIONS (Toggle parameters)
# ============================================================================

EXPECTED_RETURN = 0.06
VOLATILITY = 0.10

RETURN_DISTRIBUTION = "normal"  # currently only "normal" is implemented


# ============================================================================
# RMD PARAMETERS
# ============================================================================
# Strategy 1 uses a simplified fixed RMD rate of 3.5%
# Strategy 3 does NOT model RMDs because $100k/year conversion exceeds RMDs
# (per professor guidance).
# ============================================================================

RMD_RATE = 0.035


# ============================================================================
# STRATEGY PARAMETERS
# ============================================================================

GRADUAL_CONVERSION_YEARS = 10
GRADUAL_CONVERSION_AMOUNT = 100_000


# ============================================================================
# STRATEGY DEFINITIONS
# ============================================================================

STRATEGIES = {
    "traditional_only": {
        "name": "Traditional IRA Only",
        "description": (
            "No conversion. RMDs start at 73, taxed at the flat marginal rate. "
            "After-tax proceeds go to a taxable brokerage account, taxed at capital gains on liquidation."
        ),
        "code": 1,
    },
    "one_time_conversion": {
        "name": "One-Time Roth Conversion at Age 72",
        "description": (
            "Full conversion at age 72. Taxes are withheld from the conversion itself, "
            "so the net amount goes into the Roth. Roth grows tax-free. No RMDs apply. "
            "Note: May trigger higher IRMAA later due to IRMAA lookback (see IRMAA_LAG_YEARS)."
        ),
        "code": 2,
    },
    "gradual_conversion": {
        "name": "Gradual Roth Conversion (10 Years)",
        "description": (
            "Convert $100k/year for 10 years with taxes withheld each year. "
            "No separate RMDs are modeled because $100k exceeds RMDs. "
            "At age 82, liquidate any remaining Traditional balance and pay income tax."
        ),
        "code": 3,
    },
}


# ============================================================================
# DISCLAIMERS
# ============================================================================

DISCLAIMERS = [
    "This model is for illustration only and does not constitute tax or investment advice.",
    "Each person's tax situation is unique. Consult a fee-only CFP or tax advisor before making decisions.",
    "Model scope: single individual, age 72 to 82, starting with a $1,000,000 Traditional IRA at age 72.",
]

if IRMAA_ENABLED:
    DISCLAIMERS.append(
        "IRMAA modeling: ENABLED - Medicare Part B premiums applied based on income. "
        f"IRMAA lookback lag is set to {IRMAA_LAG_YEARS} year(s) (see IRMAA_LAG_YEARS)."
    )
else:
    DISCLAIMERS.append("IRMAA modeling: DISABLED")


# ============================================================================
# OUTPUT SETTINGS
# ============================================================================

RESULTS_DIR = "results"
PERCENTILES = [10, 25, 50, 75, 90]


# ============================================================================
# VALIDATION
# ============================================================================

def validate_config() -> None:
    if NUM_SIMULATIONS < 1_000:
        raise ValueError("NUM_SIMULATIONS should be at least 1,000 for meaningful results")

    if STARTING_BALANCE <= 0:
        raise ValueError("STARTING_BALANCE must be positive")

    if not (-0.50 <= EXPECTED_RETURN <= 0.50):
        raise ValueError("EXPECTED_RETURN seems unrealistic (should be between -50% and 50%)")

    if not (0.0 <= VOLATILITY <= 1.0):
        raise ValueError("VOLATILITY must be between 0 and 1")

    if RETURN_DISTRIBUTION not in {"normal"}:
        raise ValueError("RETURN_DISTRIBUTION must be 'normal' (only supported option)")

    for rate in MARGINAL_TAX_RATES:
        if not (0.0 <= rate <= 1.0):
            raise ValueError(f"MARGINAL_TAX_RATES contains invalid rate: {rate}")

    if DEFAULT_MARGINAL_TAX_RATE not in MARGINAL_TAX_RATES:
        raise ValueError(
            "DEFAULT_MARGINAL_TAX_RATE should be included in MARGINAL_TAX_RATES "
            "to keep single-scenario and multi-scenario runs consistent."
        )

    if not (0.0 <= CAPITAL_GAINS_TAX_RATE <= 1.0):
        raise ValueError("CAPITAL_GAINS_TAX_RATE must be between 0 and 1")

    if not (0.0 < RMD_RATE <= 1.0):
        raise ValueError("RMD_RATE must be between 0 and 1")

    if RMD_START_AGE <= START_AGE:
        raise ValueError("RMD_START_AGE should be after START_AGE")

    if END_AGE <= START_AGE:
        raise ValueError("END_AGE must be after START_AGE")

    if GRADUAL_CONVERSION_YEARS <= 0:
        raise ValueError("GRADUAL_CONVERSION_YEARS must be positive")

    if GRADUAL_CONVERSION_AMOUNT <= 0:
        raise ValueError("GRADUAL_CONVERSION_AMOUNT must be positive")

    if IRMAA_ENABLED:
        if IRMAA_LAG_YEARS < 0:
            raise ValueError("IRMAA_LAG_YEARS must be >= 0")
        if not DEFAULT_IRMAA_CONFIG.brackets:
            raise ValueError("IRMAA_ENABLED is True but DEFAULT_IRMAA_CONFIG.brackets is empty")


# Run validation when imported (fail fast)
if __name__ != "__main__":
    validate_config()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_simulation_years() -> int:
    """Number of years in the simulation horizon (inclusive of endpoints)."""
    return END_AGE - START_AGE + 1


def get_age_range() -> List[int]:
    """List of ages included in the simulation horizon."""
    return list(range(START_AGE, END_AGE + 1))


def print_config_summary() -> None:
    print("\n" + "=" * 80)
    print("ROTH IRA CONVERSION SIMULATION - CONFIGURATION SUMMARY")
    print("=" * 80)

    print("\nScope:")
    print(f"  Analysis Period: Age {START_AGE} to {END_AGE} ({get_simulation_years()} years)")
    print("  Single individual")

    print("\nSimulation Parameters:")
    print(f"  Monte Carlo Simulations: {NUM_SIMULATIONS:,}")
    print(f"  Random Seed: {RANDOM_SEED}")

    print("\nAccount Parameters:")
    print(f"  Starting Balance: ${STARTING_BALANCE:,}")
    print(f"  Conversion Age: {CONVERSION_AGE}")
    print(f"  RMD Start Age: {RMD_START_AGE}")

    print("\nMarket Assumptions (toggleable):")
    print(f"  Expected Return: {EXPECTED_RETURN * 100:.1f}%")
    print(f"  Volatility: {VOLATILITY * 100:.1f}%")
    print(f"  Distribution: {RETURN_DISTRIBUTION}")

    print("\nTax Assumptions (flat rates for comparability):")
    print(f"  Default marginal tax rate: {DEFAULT_MARGINAL_TAX_RATE * 100:.0f}%")
    print(f"  Tested marginal tax rates: {[f'{r * 100:.0f}%' for r in MARGINAL_TAX_RATES]}")
    print(f"  Capital gains rate: {CAPITAL_GAINS_TAX_RATE * 100:.0f}%")
    print(f"  RMD rate (Strategy 1): {RMD_RATE * 100:.1f}%")

    print("\nMedicare Part B IRMAA Configuration:")
    print(f"  IRMAA Modeling: {'ENABLED' if IRMAA_ENABLED else 'DISABLED'}")
    if IRMAA_ENABLED:
        print(f"  IRMAA Lookback Lag (years): {IRMAA_LAG_YEARS}")
        print("  2024 Medicare Part B Monthly TOTAL Premiums (Single Filer):")
        for i, (threshold, premium) in enumerate(IRMAA_BRACKETS_2024_PART_B):
            annual_cost = premium * 12
            if i == 0:
                print(f"    Income ≤ ${threshold:,}: ${premium:.2f}/month (${annual_cost:,.0f}/year)")
            elif threshold == float("inf"):
                prev_threshold = IRMAA_BRACKETS_2024_PART_B[i - 1][0]
                print(f"    Income > ${prev_threshold:,}: ${premium:.2f}/month (${annual_cost:,.0f}/year)")
            else:
                prev_threshold = IRMAA_BRACKETS_2024_PART_B[i - 1][0]
                print(f"    ${prev_threshold:,} - ${threshold:,}: ${premium:.2f}/month (${annual_cost:,.0f}/year)")

    print("\nStrategies to Compare:")
    for _, strategy in STRATEGIES.items():
        print(f"  {strategy['code']}. {strategy['name']}")
        print(f"     {strategy['description']}")

    print("\nDisclaimers:")
    for d in DISCLAIMERS:
        print(f"  • {d}")

    print("=" * 80 + "\n")


if __name__ == "__main__":
    print_config_summary()
