"""Load licensed futures data or generate a synthetic panel for offline examples.

The empirical loader requires TF_RESOURCE_PATH. Costs follow Exhibit B1 of
Hurst et al. (2017). See Sepp and Lucic, https://ssrn.com/abstract=3167787.
"""

import os
import pandas as pd
import numpy as np
import qis as qis
from typing import List, Tuple
from qis import TimePeriod


# Kept for compatibility with older research scripts. Public loaders resolve the
# path at call time so a TF_RESOURCE_PATH override never depends on import order.
from trendfollowing.local_path import get_universe_data_path

LOCAL_PATH = get_universe_data_path() if os.environ.get('TF_RESOURCE_PATH', '').strip() else None
_GROUP_ORDER = ['Equities', 'Bonds', 'STIR', 'FX', 'Energy', 'Metals', 'Agriculture']


# One-way volume-based transaction costs by asset group and period, following
# exhibit B1 in Hurst et al. (2017).
COST_STRUCTURE = {
    TimePeriod(end='31Dec1992'): {
        'Equities': 0.0034,
        'Bonds': 0.0006,
        'STIR': 0.0006,
        'FX': 0.0018,
        'Energy': 0.0058,
        'Metals': 0.0058,
        'Agriculture': 0.0058,
    },
    TimePeriod(end='31Dec2002'): {
        'Equities': 0.0011,
        'Bonds': 0.0002,
        'STIR': 0.0002,
        'FX': 0.0006,
        'Energy': 0.0019,
        'Metals': 0.0019,
        'Agriculture': 0.0019,
    },
    TimePeriod(end='31Dec2029'): {
        'Equities': 0.0006,
        'Bonds': 0.0001,
        'STIR': 0.0001,
        'FX': 0.0003,
        'Energy': 0.0010,
        'Metals': 0.0010,
        'Agriculture': 0.0010,
    },
}


def get_costs(prices: pd.DataFrame, group_data: pd.Series) -> pd.DataFrame:
    """
    one-way volume-based costs per instrument and date from the period and asset-class schedule
    """
    cost_structure = COST_STRUCTURE

    costs = pd.DataFrame(data=0.0, index=prices.index, columns=prices.columns)
    start_date = prices.index[0]
    for date, ac_cost in cost_structure.items():
        end_date = date.end
        instrument_costs = group_data.map(ac_cost)
        n_index = len(costs.loc[start_date:end_date, :].index)
        costs.loc[start_date:end_date, :] = qis.np_array_to_df_index(
            a=instrument_costs.to_numpy(), n_index=n_index
        )
        start_date = end_date
    return costs


def generate_data() -> None:
    """
    regenerate licensed external data from Bloomberg via the private data layer
    (maintainers only): prices, usd returns, volume costs, the 60/40 and sg trend
    benchmarks, and the instrument metadata
    """
    resource_override = os.environ.get('TF_RESOURCE_PATH')
    if not resource_override or not resource_override.strip():
        raise RuntimeError(
            'set TF_RESOURCE_PATH to an external writable folder before regenerating data'
        )
    local_path = os.path.abspath(os.path.expanduser(resource_override)) + os.sep

    from futures_strats.data.universes.futures.bbg_futures import Universes
    from bbg_fetch import fetch_field_timeseries_per_tickers

    strategy_universe = Universes.BBG_FUTURES_INVESTABLE.load_universe_data(local_path=local_path)
    prices = strategy_universe.get_prices()
    usd_returns = strategy_universe.get_usd_returns()

    group_data = strategy_universe.get_ac_data(to_value=True)
    names = strategy_universe.get_instrument_names()
    descriptive_df = pd.concat(
        [group_data.rename('group_data'), names.rename('names')], axis=1, sort=False
    )
    volume_costs = get_costs(prices=prices, group_data=group_data)

    es_ty = (
        qis.backtest_model_portfolio(
            prices=prices[['ES1 Index', 'TY1 Comdty']],
            weights=np.array([0.6, 0.4]),
            rebalancing_freq='QE',
        )
        .get_portfolio_nav()
        .to_frame('60/40 Equity/Bond')
    )

    benchmark_prices = fetch_field_timeseries_per_tickers(
        tickers={'NEIXCTAT Index': 'SG Trend'}, freq='B', field='PX_LAST'
    ).ffill()
    benchmark_prices = pd.concat([es_ty, benchmark_prices], axis=1, sort=True)

    qis.save_df_dict_to_csv(
        datasets=dict(
            prices=prices,
            usd_returns=usd_returns,
            volume_costs=volume_costs,
            benchmark_prices=benchmark_prices,
            descriptive_df=descriptive_df,
        ),
        file_name='tf_system_data',
        local_path=local_path,
    )


def generate_synthetic_data() -> Tuple[
    pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, List[str]
]:
    """Return a deterministic teaching panel in the same order as load_data().

    Four fictitious contracts have daily Gaussian log returns with drifts
    redrawn every 63 business days. The benchmark is a 60/40 mix of the
    synthetic equity and bond, rebalanced quarterly. No external files are read.
    """
    groups = ['Equities', 'Bonds', 'Metals', 'Agriculture']
    tickers = ['SIM_EQ', 'SIM_BD', 'SIM_MT', 'SIM_AG']
    dates = pd.bdate_range('2004-12-31', '2014-12-31')
    rng = np.random.default_rng(42)
    block = np.arange(len(dates)) // 63
    drift = rng.normal(0.0, 0.10, size=(block[-1] + 1, len(groups)))
    shocks = rng.standard_normal((len(dates), len(groups)))
    log_returns = (drift[block] + shocks) * np.array([0.01, 0.004, 0.012, 0.015])
    log_returns[0] = 0.0
    prices = pd.DataFrame(100.0 * np.exp(log_returns.cumsum(axis=0)),
                          index=dates, columns=tickers)
    description = pd.DataFrame({'group_data': groups,
                                'names': [f'Synthetic {group}' for group in groups]},
                               index=tickers)
    costs = get_costs(prices=prices, group_data=description['group_data'])
    benchmark = qis.backtest_model_portfolio(
        prices=prices[['SIM_EQ', 'SIM_BD']], weights=np.array([0.6, 0.4]),
        rebalancing_freq='QE',
    ).get_portfolio_nav().to_frame('Synthetic 60/40')
    return prices, costs, benchmark, description, _GROUP_ORDER.copy()


def load_data(
    time_period: TimePeriod = None, tickers: List[str] = None
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, List[str]]:
    """Load licensed historical CSVs from TF_RESOURCE_PATH.

    Args:
        time_period: Optional date window for prices, costs and benchmarks.
        tickers: Optional ordered subset for prices, costs and metadata.

    Returns:
        Prices, one-way volume costs, benchmarks, instrument metadata and asset-group order.

    Raises:
        FileNotFoundError: TF_RESOURCE_PATH is unset or required files are missing.
    """
    local_path = get_universe_data_path()
    keys = ['prices', 'volume_costs', 'benchmark_prices']
    metadata_file = 'tf_system_data_descriptive_df.csv'
    filenames = [f'tf_system_data_{key}.csv' for key in keys] + [metadata_file]
    missing = [name for name in filenames if not os.path.isfile(os.path.join(local_path, name))]
    if missing:
        raise FileNotFoundError(f"Missing licensed CSVs in TF_RESOURCE_PATH: {', '.join(missing)}")
    dfs = qis.load_df_dict_from_csv(
        dataset_keys=keys,
        file_name='tf_system_data',
        local_path=local_path,
        dayfirst=False,  # ISO dates; pandas 3.1 rejects QIS's historical None default.
    )
    prices = dfs['prices']
    volume_costs = dfs['volume_costs']
    benchmark_prices = dfs['benchmark_prices']
    # Tickers can look like dates or have leading zeros. Preserve their spelling.
    descriptive_df = pd.read_csv(os.path.join(local_path, metadata_file),
                                 index_col=0, dtype=str, keep_default_na=False)
    group_order = _GROUP_ORDER.copy()

    if time_period is not None:
        prices = time_period.locate(prices)
        volume_costs = time_period.locate(volume_costs)
        benchmark_prices = time_period.locate(benchmark_prices)
    if tickers is not None:
        prices = prices[tickers]
        volume_costs = volume_costs[tickers]
        descriptive_df = descriptive_df.loc[tickers]
    return prices, volume_costs, benchmark_prices, descriptive_df, group_order


# generate_data()
# print(load_data())
