from dataclasses import dataclass
from typing import List, Tuple, Optional


@dataclass
class UserInputs:
    current_age: int
    retirement_age: int
    initial_traditional_balance: float
    horizon_years_after_retirement: int
    annual_spending: float
    filing_status: str  # e.g. "single" or "married"


@dataclass
class MarketConfig:
    mean_return: float = 0.06
    volatility: float = 0.15
    distribution: str = "t"  # "normal", "lognormal", "t"
    df_t: int = 5            # degrees of freedom for t-distribution


@dataclass
class TaxConfig:
    # List of (threshold, rate) for ordinary income
    brackets: Optional[List[Tuple[float, float]]] = None
    cap_gains_rate: float = 0.20
    ss_taxation: bool = False
    medicare_irmaa: bool = False

    def __post_init__(self):
        if self.brackets is None:
            # Placeholder brackets (single filer style)
            self.brackets = [
                (11000, 0.10),
                (44725, 0.12),
                (95375, 0.22),
                (182100, 0.24),
                (231250, 0.32),
                (578125, 0.35),
                (float("inf"), 0.37),
            ]


@dataclass
class SimulationConfig:
    n_paths: int = 50_000
    max_age: int = 100
    seed: int = 42
