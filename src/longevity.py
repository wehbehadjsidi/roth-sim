import numpy as np
from .config import SimulationConfig


def sample_death_ages(current_age: int, sim_cfg: SimulationConfig) -> np.ndarray:
    """
    Very simple placeholder: remaining life ~ Normal(20, 10), clipped.
    Returns an array of death ages for each path.
    """
    rng = np.random.default_rng(sim_cfg.seed + 1)
    n_paths = sim_cfg.n_paths

    rem_life = rng.normal(loc=20, scale=10, size=n_paths)
    rem_life = np.clip(rem_life, 0, sim_cfg.max_age - current_age)
    death_ages = current_age + rem_life.astype(int)
    return death_ages
