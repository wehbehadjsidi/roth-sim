from .config import UserInputs, MarketConfig, TaxConfig, SimulationConfig
from .market import generate_return_paths
from .longevity import sample_death_ages
from .strategies import (
    simulate_traditional_rmd,
    simulate_one_time_roth,
    simulate_equal_installment_roth,
)


def run_all_strategies(
    user: UserInputs,
    mkt_cfg: MarketConfig,
    tax_cfg: TaxConfig,
    sim_cfg: SimulationConfig,
):
    """
    Run Monte Carlo for all strategies and return raw outcome arrays.
    """
    total_years = user.horizon_years_after_retirement

    returns = generate_return_paths(total_years, sim_cfg, mkt_cfg)
    death_ages = sample_death_ages(user.current_age, sim_cfg)

    trad_final = simulate_traditional_rmd(returns, user, tax_cfg, death_ages)
    roth_one_time_final = simulate_one_time_roth(returns, user, tax_cfg, death_ages)
    roth_equal_final = simulate_equal_installment_roth(
        returns, user, tax_cfg, death_ages, n_years_convert=10
    )

    results = {
        "traditional_rmd": trad_final,
        "one_time_roth": roth_one_time_final,
        "equal_installment_roth": roth_equal_final,
    }
    return results
