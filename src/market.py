import numpy as np
from .config import MarketConfig, SimulationConfig


def generate_return_paths(
    n_years: int,
    sim_cfg: SimulationConfig,
    mkt_cfg: MarketConfig,
) -> np.ndarray:
    """
    Generate Monte Carlo annual return paths.
    Returns shape (n_paths, n_years).
    """
    rng = np.random.default_rng(sim_cfg.seed)
    n_paths = sim_cfg.n_paths

    if mkt_cfg.distribution == "normal":
        rets = rng.normal(
            loc=mkt_cfg.mean_return,
            scale=mkt_cfg.volatility,
            size=(n_paths, n_years),
        )
    elif mkt_cfg.distribution == "t":
        # t-distribution scaled to desired volatility
        t_samples = rng.standard_t(df=mkt_cfg.df_t, size=(n_paths, n_years))
        t_samples = (t_samples - t_samples.mean()) / t_samples.std()
        rets = mkt_cfg.mean_return + mkt_cfg.volatility * t_samples
    elif mkt_cfg.distribution == "lognormal":
        mu = np.log(1 + mkt_cfg.mean_return) - 0.5 * (mkt_cfg.volatility ** 2)
        sigma = mkt_cfg.volatility
        gross = rng.lognormal(mean=mu, sigma=sigma, size=(n_paths, n_years))
        rets = gross - 1.0
    else:
        raise ValueError(f"Unknown distribution {mkt_cfg.distribution}")

    return rets
