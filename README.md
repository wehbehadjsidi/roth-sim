[README.md](https://github.com/user-attachments/files/31087527/README.md)
# Roth IRA Conversion Simulator

A Monte Carlo simulation tool for comparing Traditional IRA, one-time Roth conversion, and gradual Roth conversion strategies under market risk, progressive taxation, and IRMAA (Medicare Part B) surcharges.

This model was built as part of a research collaboration exploring optimal Roth vs. Traditional retirement account allocation, published in *The Wall Street Journal*.

## Overview

The simulator projects after-tax retirement wealth outcomes for a single filer starting at age 72 with a $1,000,000 Traditional IRA balance, running the account forward through age 82 under 100,000 simulated market paths. It compares three withdrawal/conversion strategies head-to-head using identical simulated return sequences, so differences in outcomes are attributable to strategy alone rather than market luck.

## Strategies Modeled

**1. Traditional IRA Only**
- Required Minimum Distributions (RMDs) begin at age 73, modeled at a simplified flat 3.5% annual rate
- After-tax RMD proceeds are swept into a taxable brokerage account
- Both the Traditional IRA and brokerage account continue to grow
- Final liquidation: Traditional balance taxed as ordinary income; brokerage balance taxed on capital gains only

**2. One-Time Roth Conversion at Age 72**
- The entire Traditional IRA balance is converted to a Roth IRA in a single year
- Ordinary income tax is withheld from the conversion amount
- The net proceeds grow tax-free in the Roth account
- No further RMDs are required
- IRMAA surcharges are driven by the conversion-year income (with lag)

**3. Gradual Roth Conversion (10 Years)**
- Up to $100,000 per year is converted from ages 72–81
- Ordinary income tax is withheld each year on the converted amount
- Converted funds grow tax-free in the Roth account
- Any remaining Traditional balance is liquidated at age 82
- Separate RMDs are not modeled during the conversion window, since the conversion amount exceeds the RMD

## Core Assumptions

| Parameter | Value |
|---|---|
| Filing status | Single |
| Starting age | 72 |
| Ending age | 82 |
| Simulation length | 11 years |
| Starting Traditional IRA balance | $1,000,000 |
| Expected annual return | 6% |
| Annual volatility | 10% |
| Return distribution | Normal (Gaussian) |
| Monte Carlo paths | 100,000 |
| Random seed | 42 (reproducible) |

All strategies are evaluated against the **same simulated return matrix**, generated once per run, to ensure an apples-to-apples comparison.

## Tax Modeling

- **Ordinary income tax:** calculated using progressive brackets, with income taxed incrementally as it moves through each bracket
- **Capital gains tax:** a flat long-term rate applied only to realized gains, not principal
- **State taxes, deductions, credits, and filing-status changes are not modeled** (federal only, current-law brackets held constant)

## IRMAA (Medicare Part B) Modeling

- IRMAA is enabled by default and uses a **2-year income lookback**, consistent with real Medicare rules (premiums in year *t* are based on income from year *t − 2*)
- Premiums are based on 2024 Medicare Part B total premium schedules (base + surcharge tiers)
- Premiums are deducted annually from brokerage or Roth balances; balances are never allowed to go negative
- The income proxy used to determine IRMAA tier is strategy-dependent (e.g., driven by RMD income, conversion income, etc.)

## Output Metrics

For each strategy, the model reports:
- Mean and median final after-tax wealth
- Standard deviation of outcomes
- Min / max outcomes
- 10th, 25th, 75th, and 90th percentiles
- Pairwise strategy comparisons and win rates
- Probability that each strategy produces the highest final wealth across simulations

## Project Structure

```
backend/
├── config.py       # All assumptions and constants
├── market.py       # Return generation and balance updates
├── simulation.py   # Monte Carlo orchestration
├── strategies.py   # Strategy-specific cash flow logic
├── taxes.py        # Ordinary income, capital gains, and IRMAA calculations
├── analysis.py     # Summary statistics and strategy comparisons
└── server.py        # API layer (not part of the financial logic)
```

## Running a Simulation

```python
from backend.simulation import run_simulation

results = run_simulation()
```

A lightweight validation run (1,000 simulations instead of the full 100,000) can be used to quickly sanity-check changes to the model before running the full simulation.

### Example Validation Run (1,000 simulations)

| Strategy | Average Final Wealth | Median Final Wealth | Average IRMAA Paid |
|---|---|---|---|
| Traditional IRA Only | $1,317,025 | $1,270,616 | $23,060 |
| One-Time Roth Conversion at Age 72 | $1,221,584 | $1,174,262 | $28,092 |
| Gradual Roth Conversion (10 Years) | $1,477,294 | $1,432,363 | $23,060 |

## Key Simplifications and Limitations

- Returns are modeled as i.i.d. normal draws (no fat tails, autocorrelation, or regime changes)
- RMDs use a fixed 3.5% rate rather than the IRS's actual age-based Uniform Lifetime Table
- IRMAA uses simplified income proxies rather than full Modified Adjusted Gross Income (MAGI)
- Federal taxes only — no state tax modeling
- No deductions, credits, or changes in filing status over time
- Tax brackets are held constant at today's rates for the full projection horizon, since projecting future legislative changes isn't feasible; this is a necessary simplifying assumption, not a prediction

## Purpose

This model is designed for **comparative analysis, not individualized tax advice**. Its goal is to isolate how conversion timing, taxation, market risk, and IRMAA interact under a consistent, controlled set of assumptions — not to recommend a specific strategy for any individual's financial situation.

## Related Research

This simulator's methodology extends a broader research project on optimal Roth/Traditional allocation, conducted with research assistants Nichola Bennett, Dahlia Trippel, Gopika Patel, and Wehbe El Hadj Sidi, and covered in *The Wall Street Journal*. That companion study ran tens of thousands of simulations testing 50/50, 60/40 traditional-favored, and 60/40 Roth-favored allocation splits across a full career (starting at age 20), finding that:

- Investors who plan to **retire early but delay withdrawals** (e.g., retire at 65, withdraw starting at 75+) benefit from tilting toward Roth accounts, since those balances grow tax-free for longer.
- Investors who plan to **both retire and withdraw later in life** are generally best served by a balanced 50/50 split.
- Across nearly all modeled scenarios, a balanced approach outperformed over-weighting traditional accounts — no scenario favored tilting toward traditional over Roth.
