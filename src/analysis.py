import numpy as np
import pandas as pd


def summarize_strategy(name: str, outcomes: np.ndarray) -> dict:
    return {
        "strategy": name,
        "mean": float(np.mean(outcomes)),
        "median": float(np.median(outcomes)),
        "std": float(np.std(outcomes)),
        "p5": float(np.percentile(outcomes, 5)),
        "p95": float(np.percentile(outcomes, 95)),
    }


def summarize_all(results: dict) -> pd.DataFrame:
    rows = []
    for name, outcomes in results.items():
        rows.append(summarize_strategy(name, outcomes))
    df = pd.DataFrame(rows)
    return df


def compute_win_probabilities(results: dict) -> pd.Series:
    """
    For each path, find which strategy has the highest final wealth.
    Then compute the fraction of paths each strategy "wins".
    """
    names = list(results.keys())
    # Stack: shape (n_strategies, n_paths)
    stacked = np.vstack([results[name] for name in names])
    # argmax over strategies
    winners = np.argmax(stacked, axis=0)
    win_counts = {names[i]: float((winners == i).mean()) for i in range(len(names))}
    return pd.Series(win_counts, name="win_probability")
