from .config import TaxConfig


def compute_ordinary_tax(taxable_income: float, tax_cfg: TaxConfig) -> float:
    """
    Compute tax owed on ordinary income using progressive brackets.
    """
    if taxable_income <= 0:
        return 0.0

    tax = 0.0
    prev_threshold = 0.0
    remaining = taxable_income

    for threshold, rate in tax_cfg.brackets:
        span = threshold - prev_threshold
        income_in_bracket = min(remaining, span)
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
    Compute tax on long-term capital gains.
    """
    if gain <= 0:
        return 0.0
    return gain * tax_cfg.cap_gains_rate
