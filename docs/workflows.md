---
myst:
  html_meta:
    description: >-
      The three maintained root examples of trendfollowing: closed-form Sharpe ratios across
      spans, Sharpe prediction from an autocorrelation function, and a European backtest on the
      synthetic futures, with run times, outputs and files.
---

# Example workflows

*Author: [Artur Sepp](https://github.com/ArturSepp) / First recorded: [2026-08-16](https://github.com/ArturSepp/TrendFollowingSystems/commit/1bceb64e2e10fa0014d10f4fbb69c84ece61f667)*

Implemented in [trendfollowing](https://github.com/ArturSepp/TrendFollowingSystems).
Software citation: [CITATION.cff](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/CITATION.cff).

The public examples remain at the repository root so a new reader can find and run them
without learning the package internals first.

## Compare Sharpe across filter spans

[`examples/analytic_sharpe_vs_span.py`](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/examples/analytic_sharpe_vs_span.py)
compares the analytical Sharpe ratio across spans and process assumptions. It uses no data or
network, takes about 3 seconds on the reference Python 3.12 environment, prints the gross/net
span table, and writes `example_arfima_interior_optimum.png` to the current directory. The fixed
case has its maximum net Sharpe of about `0.197` at the 42-day span.

## Predict Sharpe from an autocorrelation function

[`examples/predict_sharpe_from_acf.py`](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/examples/predict_sharpe_from_acf.py)
shows how an estimated autocorrelation function enters the generic closed-form calculation. It
generates four synthetic contracts offline and writes no files. For `SIM_EQ`,
the predicted Sharpe is 0.18 and the realized Sharpe is 0.18.

## Backtest the European system

[`examples/backtest_european_system.py`](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/examples/backtest_european_system.py)
runs European LS(250,20) with a portfolio volatility target on synthetic data.
It prints the performance summary and saves `example_european_backtest.png`.
For this simulation, the Sharpe ratio after costs is 0.03.

Run the examples from a checkout of this version.

```console
python -m pip install .
python examples/analytic_sharpe_vs_span.py
```

CI executes all three scripts with the non-interactive `Agg` backend from a temporary current
directory. Generated `example_*.png` figures therefore remain isolated and are ignored in a
development checkout. For the full research workflow and its data boundary, use the
{doc}`paper and replication map <paper>`.
