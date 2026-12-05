---
myst:
  html_meta:
    description: >-
      The empirical futures universe of Sepp and Lucic (2026) covers 84 liquid contracts in seven asset
      classes from July 1959 to July 2026, the continuous-series and USD conventions, the 60/40
      and SG Trend benchmarks, the volume-based cost schedule by asset class and period, and the
      external CSV schema for licensed data.
---

# The futures universe and cost schedule

*Author: [Artur Sepp](https://github.com/ArturSepp) / First recorded: [2026-10-01](https://github.com/ArturSepp/TrendFollowingSystems/commit/0bb930e9aba0b2c7d7a1dccbb26b05e3b77358c3)*

Implemented in [trendfollowing](https://github.com/ArturSepp/TrendFollowingSystems).
Software citation: [CITATION.cff](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/CITATION.cff).

The empirical evidence of the handbook uses daily
prices of 84 liquid futures contracts across equity, bond, short-rate, currency and commodity
markets from July 1959 to July 2026, two benchmarks, a volume-based transaction-cost schedule and
instrument metadata. This chapter documents what the dataset contains, the conventions under which
its series were built, the cost model the backtests apply, and the interface that loads it.

## Overview

TFS 2.0.0 excludes the historical files. Empirical replication requires a licensed
copy of the study inputs in an external folder. Set `TF_RESOURCE_PATH` to that folder.
For offline examples, `generate_synthetic_data()` creates four fictitious contracts and
a synthetic 60/40 benchmark entirely in memory.

## Inputs, notation, and assumptions

| Convention | This article |
|---|---|
| Return basis | Daily prices of continuous futures whose relative returns are USD excess returns of the held contract |
| Normalisation | Not applicable; the systems normalise downstream |
| Signal filter | Not applicable |
| Moment basis | Not applicable: data and cost inputs |
| Annualisation | Not applicable; costs are per trade, one way |
| Timing | Daily closes on a business-day index; ragged instrument starts, common end on 10 July 2026 |
| Costs | One-way volume cost per unit of notional turnover, by asset class and period |
| trendfollowing default | `load_data(time_period=None, tickers=None)` returns prices, costs, benchmarks, metadata and the group order |

| Symbol or input | Meaning | Units and convention |
|---|---|---|
| $k_{i,t}$ | Volume cost of instrument $i$ on day $t$ | Decimal per unit of notional turnover |
| `group_data` | Asset class of each instrument | One of the seven classes |
| `names` | Short instrument name | Text |

## Methodology

### The universe

| Asset class | Contracts | Earliest contract |
|---|---:|---|
| Equities | 21 | January 1962 |
| Bonds | 16 | January 1962 |
| STIR | 4 | June 1989 |
| FX | 10 | September 1971 |
| Energy | 7 | July 1986 |
| Metals | 6 | January 1975 |
| Agriculture | 20 | July 1959 |
| Total | 84 | July 1959 |

The table is Table 7.1 of Sepp and Lucic (2026). STIR stands for short-term interest rates. The
panel has 17,487 business days from 2 July 1959 to 10 July 2026; each contract enters when its
history starts, and every contract is observed on the last day.

### Continuous series, excess returns and currency

Futures expire, so a continuous series stitches the front and second contracts at roll dates
before first notice. The stitching adjusts the price level at each roll, so the **relative returns
of the continuous series carry no roll-related jumps and equal the excess returns of the held
contract** (Carver, 2023). Futures returns are excess returns because margins are small and funding
is embedded in the futures price. Returns of non-USD contracts are converted to USD by scaling the
local return with the exchange-rate ratio, $r_t=(s_t^{\ast}/s_{t-1}^{\ast}-1)(x_t/x_{t-1})$ (Sepp and
Lucic, 2026, Section 2). Price levels of a continuous series are an accounting device: compare
their returns, not their levels, across contracts.

### Benchmarks

- **60/40 Equity/Bond**: a portfolio of 60% S&P 500 futures (`ES1 Index`) and 40% 10-year US
  Treasury futures (`TY1 Comdty`), rebalanced quarterly with `qis.backtest_model_portfolio`. The
  paper uses its quarterly returns to define bear, normal and bull regimes at the one-sigma 16% and
  84% quantiles.
- **SG Trend**: the SG Trend Index (Bloomberg `NEIXCTAT Index`), which tracks the ten largest
  trend-following CTAs, from 31 December 1999. It reports funded programmes including interest
  income, while the study contracts and the 60/40 benchmark are excess returns; comparisons
  therefore modestly favour the index.

### The cost schedule

**Definition (volume costs; Hurst, Ooi and Pedersen, 2017, Exhibit B1).** The one-way cost of
instrument $i$ on day $t$ is a function of its asset class and the period:

| Asset class | Until Dec 1992 | Jan 1993 to Dec 2002 | From Jan 2003 |
|---|---:|---:|---:|
| Equities | 34bp | 11bp | 6bp |
| Bonds | 6bp | 2bp | 1bp |
| STIR | 6bp | 2bp | 1bp |
| FX | 18bp | 6bp | 3bp |
| Energy, Metals, Agriculture | 58bp | 19bp | 10bp |

The table is Table 7.2 of Sepp and Lucic (2026). The costs cover rebalancing and rolling, and are
representative of a medium-to-slow trend-following system; they exclude market impact. A backtest
charges $k_{i,t}\lvert w_{i,t}-w_{i,t-1}\rvert$. Dividing by the annualised volatility of the contract
gives the cost per unit of volatility-normalised turnover of the
[turnover chapter](turnover_and_net_sharpe.md): from 2003, 6bp on an equity future with 16%
volatility is 37.5bp, and 10bp on a commodity with 25% volatility is 40bp, the range in which the
short-memory break-even costs lie.

> **Insight.** Costs fell by an order of magnitude between the 1980s and the 2000s. A backtest
> that applies today's costs to the 1970s overstates early net performance, and one that applies
> a single historical average understates recent net performance.

## Worked example

This example checks the simulated panel and applies the paper’s cost schedule on
three dates. It uses no historical observations.

```python
import numpy as np
import pandas as pd
from trendfollowing.universe import generate_synthetic_data, get_costs

prices, costs, benchmarks, metadata, groups = generate_synthetic_data()
assert prices.columns.equals(metadata.index)
assert costs.shape == prices.shape
assert list(benchmarks.columns) == ['Synthetic 60/40']
assert set(metadata.group_data) <= set(groups)

dates = pd.to_datetime(['1985-06-28', '1997-06-30', '2015-06-30'])
panel = pd.DataFrame(100.0, index=dates, columns=metadata.index)
schedule = get_costs(panel, metadata.group_data)
np.testing.assert_allclose(schedule[['SIM_EQ', 'SIM_BD', 'SIM_MT']], [
    [0.0034, 0.0006, 0.0058],
    [0.0011, 0.0002, 0.0019],
    [0.0006, 0.0001, 0.0010],
])
```

## Implementation in trendfollowing

| Quantity | Formula | trendfollowing entry point |
|---|---|---|
| Load the dataset | prices, volume costs, benchmarks, metadata, group order | `trendfollowing.universe.load_data(time_period=None, tickers=None)` |
| Cost schedule | three periods by seven asset classes | `trendfollowing.universe.COST_STRUCTURE` |
| Cost panel | the schedule mapped onto a price panel | `trendfollowing.universe.get_costs(prices, group_data)` |
| Data folder | `TF_RESOURCE_PATH` | `trendfollowing.local_path.get_universe_data_path()` |
| Regenerate the dataset | Bloomberg and a private data layer; maintainers only | `trendfollowing.universe.generate_data()` |

The data layer lives in
[universe.py](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/src/trendfollowing/universe.py)
and reads three dated panels via QIS and one ticker-indexed metadata file. Save them with a
header and an index in the first column, as produced by `DataFrame.to_csv`.

| Required filename | Row index | Remaining columns |
|---|---|---|
| `tf_system_data_prices.csv` | ISO dates (`YYYY-MM-DD`) | Continuous positive price levels, one column per ticker. Preserve missing prices before inception. |
| `tf_system_data_volume_costs.csv` | Same dates as prices | Same tickers in the same order, one-way cost fractions per unit of turnover. |
| `tf_system_data_benchmark_prices.csv` | ISO dates | Benchmark levels. Paper scripts expect `60/40 Equity/Bond` and `SG Trend`. |
| `tf_system_data_descriptive_df.csv` | Tickers in price-column order | `group_data` (asset class) and `names` (display name). |

The ATR comparison additionally reads `tf_system_data_ohlc_es1.csv`,
`tf_system_data_ohlc_ty1.csv` and `tf_system_data_ohlc_gc1.csv`, indexed by ISO date
with `PX_OPEN`, `PX_HIGH`, `PX_LOW` and `PX_LAST` columns.
`load_data()` does not require OHLC or a separate `tf_system_data_usd_returns.csv`.

Set the path in the shell that runs the replication.

```powershell
$env:TF_RESOURCE_PATH = 'C:\licensed-data\futures'
```

```bash
export TF_RESOURCE_PATH="/path/to/licensed/futures"
```

With the external inputs in place, select the dates and tickers you need.

<!-- docs-test: skip -->
```python
import qis
from trendfollowing.universe import load_data

prices, costs, benchmarks, metadata, groups = load_data(
    time_period=qis.TimePeriod("2005-01-01", "2026-06-30"),
    tickers=["ES1 Index", "TY1 Comdty"],
)
```

API reference: {py:func}`trendfollowing.universe.load_data`,
{py:func}`trendfollowing.universe.get_costs` and
{py:func}`trendfollowing.local_path.get_universe_data_path`.

Contract details:

- `load_data` returns the tuple `(prices, volume_costs, benchmark_prices, descriptive_df,
  group_order)`. `time_period` restricts the three time series; `tickers` restricts the prices,
  the costs and the metadata, not the benchmarks.
- `TF_RESOURCE_PATH` is read when `load_data` is called, so changing it needs no new process. The
  loader raises `FileNotFoundError` for an unset path or a missing required file.
- `get_costs` assigns each period up to and including its end date and then starts the next
  period on that same date, so a period's last day takes the following period's rate: 31 December
  1992 carries the 1993–2002 costs.
- `generate_data` requires `TF_RESOURCE_PATH`, Bloomberg access and a private package; it is not
  part of the public workflow.

> **Pitfall.** The synthetic example cannot reproduce the paper’s empirical figures.
> For replication, match the historical panel, benchmark histories, roll convention and costs.

## Interpretation and limitations

- The universe is screened for liquidity and history, which tilts it towards heavily traded
  markets; contracts that died or were delisted are not in it.
- The early decades contain fewer contracts, mostly agriculture, so a full-history portfolio
  changes composition over time.
- The cost model is proportional and ignores market impact, roll timing and slippage beyond the
  schedule; it is representative of medium-to-slow systems, not of fast or large programmes.
- A fixed end date does not freeze the vendor history from which the files were built; record the
  source, vintage and checksums of the licensed files used for replication.

## See also

- [The European system](european_system.md)
- [Turnover, trading costs and the net Sharpe ratio](turnover_and_net_sharpe.md)
- [The futures evidence of Sepp and Lucic (2026)](case_study_futures_evidence.md)
- [Compare and backtest the three systems](system_comparison_and_backtest.md)
- [Bibliography](bibliography.md)

## References

1. Sepp, A., and Lucic, V. (2026). The Science and Practice of Trend-Following Systems. Working paper. [arXiv:2607.19497](https://arxiv.org/abs/2607.19497); [SSRN 3167787](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3167787). Section 7 and Tables 7.1 and 7.2 describe the universe and the costs.
2. Hurst, B., Ooi, Y. H., and Pedersen, L. H. (2017). A Century of Evidence on Trend-Following Investing. *The Journal of Portfolio Management*, 44(1), 15–29. [DOI: 10.3905/jpm.2017.44.1.015](https://doi.org/10.3905/jpm.2017.44.1.015). The volume-based cost schedule of Exhibit B1.
3. Carver, R. (2023). *Advanced Futures Trading Strategies*. Harriman House. Continuous futures series and roll adjustment.
4. Sepp, A., and Lucic, V. trendfollowing: Closed-form trend-following analytics, reference system implementations, and reproducible futures evidence in Python. [Software citation metadata](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/CITATION.cff).
5. Sepp, A. qis: Performance analytics, portfolio backtesting, risk analysis, and factsheet reporting in Python. [Software citation metadata](https://github.com/ArturSepp/QuantInvestStrats/blob/main/CITATION.cff).
