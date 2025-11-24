import numpy as np
from .config import UserInputs, TaxConfig
from .taxes import compute_ordinary_tax, compute_capital_gains_tax


def _approx_rmd_percentage(year_index: int) -> float:
    """
    Very rough RMD percentage approximation.
    year_index = 0 is the first RMD year.
    """
    return 0.037 + 0.002 * year_index


def simulate_traditional_rmd(
    returns: np.ndarray,
    user: UserInputs,
    tax_cfg: TaxConfig,
    death_ages: np.ndarray,
) -> np.ndarray:
    """
    Strategy 1: Stay in Traditional IRA, take RMDs,
    reinvest after-tax RMD into taxable account.
    """
    n_paths, n_years = returns.shape
    trad_bal = np.full(n_paths, user.initial_traditional_balance, dtype=float)
    taxable_bal = np.zeros(n_paths, dtype=float)
    basis = np.zeros(n_paths, dtype=float)

    for year in range(n_years):
        # grow both accounts
        trad_bal *= (1 + returns[:, year])
        taxable_bal *= (1 + returns[:, year])

        # RMD as a percentage of trad balance
        rmd_pct = _approx_rmd_percentage(year)
        rmd = rmd_pct * trad_bal
        trad_bal -= rmd

        # tax on RMD
        taxes = np.array([compute_ordinary_tax(income, tax_cfg) for income in rmd])
        after_tax_rmd = rmd - taxes

        # invest after-tax RMD in taxable account
        taxable_bal += after_tax_rmd
        basis += after_tax_rmd

    # At the end: liquidate taxable and traditional
    gains = np.maximum(taxable_bal - basis, 0.0)
    cap_tax = np.array([compute_capital_gains_tax(g, tax_cfg) for g in gains])
    after_tax_taxable = taxable_bal - cap_tax

    trad_tax = np.array([compute_ordinary_tax(bal, tax_cfg) for bal in trad_bal])
    after_tax_trad = trad_bal - trad_tax

    final_wealth = after_tax_trad + after_tax_taxable
    return final_wealth


def simulate_one_time_roth(
    returns: np.ndarray,
    user: UserInputs,
    tax_cfg: TaxConfig,
    death_ages: np.ndarray,
) -> np.ndarray:
    """
    Strategy 2: Convert entire Traditional IRA to Roth in year 0.
    Pay tax up front, then let Roth grow tax-free.
    """
    n_paths, n_years = returns.shape
    initial = user.initial_traditional_balance

    total_tax = compute_ordinary_tax(initial, tax_cfg)
    eff_rate = total_tax / initial if initial > 0 else 0.0

    roth_bal = np.full(n_paths, initial * (1 - eff_rate), dtype=float)

    for year in range(n_years):
        roth_bal *= (1 + returns[:, year])

    return roth_bal


def simulate_equal_installment_roth(
    returns: np.ndarray,
    user: UserInputs,
    tax_cfg: TaxConfig,
    death_ages: np.ndarray,
    n_years_convert: int = 10,
) -> np.ndarray:
    """
    Strategy 3: Convert in equal installments over n_years_convert.
    Each year, convert 1/n_years_convert of the ORIGINAL balance.
    """
    n_paths, n_years = returns.shape
    trad_bal = np.full(n_paths, user.initial_traditional_balance, dtype=float)
    roth_bal = np.zeros(n_paths, dtype=float)

    installment = user.initial_traditional_balance / n_years_convert

    for year in range(n_years):
        # grow existing balances first
        trad_bal *= (1 + returns[:, year])
        roth_bal *= (1 + returns[:, year])

        if year < n_years_convert:
            # convert "installment" but not more than trad balance
            convert_amt = np.minimum(installment, trad_bal)
            trad_bal -= convert_amt

            taxes = np.array([
                compute_ordinary_tax(income, tax_cfg) for income in convert_amt
            ])
            net_to_roth = convert_amt - taxes
            roth_bal += net_to_roth

    # At the end:
    trad_tax = np.array([compute_ordinary_tax(bal, tax_cfg) for bal in trad_bal])
    after_tax_trad = trad_bal - trad_tax

    final_wealth = after_tax_trad + roth_bal
    return final_wealth
