from .config import UserInputs, MarketConfig, TaxConfig, SimulationConfig
from .simulation import run_all_strategies
from .analysis import summarize_all, compute_win_probabilities


def _ask_int(prompt: str, default: int) -> int:
    raw = input(f"{prompt} [{default}]: ").strip()
    if raw == "":
        return default
    try:
        return int(raw)
    except ValueError:
        print("Invalid input, using default.")
        return default


def _ask_float(prompt: str, default: float) -> float:
    raw = input(f"{prompt} [{default}]: ").strip()
    if raw == "":
        return default
    try:
        return float(raw)
    except ValueError:
        print("Invalid input, using default.")
        return default


def run_traditional_vs_roth_cli():
    """
    Traditional v Roth IRA (realistic model with progressive tax brackets).
    This is YOUR advanced simulation.
    """
    print("=== Traditional v Roth IRA (Realistic Progressive-Tax Monte Carlo) ===")

    # --- User-controlled inputs ---
    current_age = _ask_int("Current age", 55)
    retirement_age = _ask_int("Retirement age", 65)
    initial_balance = _ask_float("Initial Traditional IRA balance ($)", 1_000_000.0)
    horizon_years = _ask_int(
        "Years to simulate AFTER retirement (e.g. 10–30)", 20
    )
    annual_spending = _ask_float(
        "Annual spending need from portfolio (not fully modeled yet)", 0.0
    )
    filing_status = input("Filing status [single/married] [single]: ").strip() or "single"

    user = UserInputs(
        current_age=current_age,
        retirement_age=retirement_age,
        initial_traditional_balance=initial_balance,
        horizon_years_after_retirement=horizon_years,
        annual_spending=annual_spending,
        filing_status=filing_status,
    )

    # Realistic market & tax configs
    mkt_cfg = MarketConfig(
        mean_return=0.06,
        volatility=0.15,
        distribution="t",
        df_t=5,
    )
    tax_cfg = TaxConfig()  # progressive brackets by default
    sim_cfg = SimulationConfig(
        n_paths=50_000,
        max_age=100,
        seed=42,
    )

    results = run_all_strategies(user, mkt_cfg, tax_cfg, sim_cfg)

    from .analysis import summarize_all, compute_win_probabilities

    summary_df = summarize_all(results)
    print("\n=== Summary statistics (final AFTER-TAX wealth) ===")
    print(summary_df)

    win_probs = compute_win_probabilities(results)
    print("\n=== Win probabilities (which strategy has highest wealth) ===")
    print(win_probs)


def run_derek_ws_baseline_cli():
    """
    WSJ Baseline (Derek Horstmeyer-style) model.
    Uses a flat marginal tax rate instead of progressive brackets.
    """
    print("=== WSJ Baseline Model (Flat Tax, Horstmeyer-style) ===")

    # Inputs for Derek-style test
    initial_balance = _ask_float("Initial Traditional IRA balance ($)", 1_000_000.0)
    horizon_years = _ask_int("Years after retirement to simulate", 10)

    print("Choose flat marginal tax rate (Horstmeyer used regimes like 10%, 20%, 30%).")
    flat_rate_percent = _ask_float("Flat tax rate (%)", 30.0)
    flat_rate = flat_rate_percent / 100.0

    # We still use a UserInputs object for compatibility
    user = UserInputs(
        current_age=73,  # approximate starting RMD age in the article
        retirement_age=73,
        initial_traditional_balance=initial_balance,
        horizon_years_after_retirement=horizon_years,
        annual_spending=0.0,
        filing_status="single",
    )

    # Same market config as article (6% mean, 15% vol),
    # still using Monte Carlo to reflect "hundreds of thousands of simulations".
    mkt_cfg = MarketConfig(
        mean_return=0.06,
        volatility=0.15,
        distribution="t",
        df_t=5,
    )

    # *** FLAT TAX CONFIG ***
    tax_cfg = TaxConfig(
        brackets=[(float("inf"), flat_rate)],
        cap_gains_rate=0.20,
        ss_taxation=False,
        medicare_irmaa=False,
    )

    sim_cfg = SimulationConfig(
        n_paths=50_000,
        max_age=100,
        seed=123,  # different seed just to separate from realistic mode
    )

    results = run_all_strategies(user, mkt_cfg, tax_cfg, sim_cfg)

    from .analysis import summarize_all, compute_win_probabilities

    summary_df = summarize_all(results)
    print("\n=== Summary statistics (final AFTER-TAX wealth) ===")
    print(summary_df)

    win_probs = compute_win_probabilities(results)
    print("\n=== Win probabilities (which strategy has highest wealth) ===")
    print(win_probs)


def main():
    print("=======================================")
    print("   Roth Conversion Strategy Simulator  ")
    print("=======================================")
    print("Choose model type:")
    print("  1) Traditional v Roth IRA (Realistic Progressive-Tax Model)")
    print("  2) WSJ Baseline (Derek Horstmeyer Flat Tax Model)")
    choice = input("Enter 1 or 2 [1]: ").strip() or "1"

    if choice == "1":
        run_traditional_vs_roth_cli()
    elif choice == "2":
        run_derek_ws_baseline_cli()
    else:
        print("Invalid choice, defaulting to 1.")
        run_traditional_vs_roth_cli()


if __name__ == "__main__":
    main()
