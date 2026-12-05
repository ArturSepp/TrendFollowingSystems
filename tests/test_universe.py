"""Exercise the external CSV interface using only synthetic files."""

import pandas as pd
import pytest
import qis

from trendfollowing.universe import generate_synthetic_data, load_data


@pytest.fixture(autouse=True)
def require_boolean_csv_dayfirst(monkeypatch):
    """Keep the pandas 3.1 CSV contract covered even with older locked pandas."""
    read_csv = pd.read_csv

    def strict_read_csv(*args, **kwargs):
        if not isinstance(kwargs.get('dayfirst', False), bool):
            raise ValueError('dayfirst must be bool, not None')
        return read_csv(*args, **kwargs)

    monkeypatch.setattr(pd, 'read_csv', strict_read_csv)


def test_synthetic_panel_and_external_csv_round_trip(tmp_path, monkeypatch):
    monkeypatch.setenv("TF_RESOURCE_PATH", str(tmp_path))
    prices, costs, benchmark, metadata, groups = generate_synthetic_data()
    assert list(benchmark.columns) == ["Synthetic 60/40"]
    assert prices.columns.equals(metadata.index)
    assert costs.index.equals(prices.index)
    assert costs.columns.equals(prices.columns)
    assert set(metadata.group_data) <= set(groups)
    # Exercise a ragged start and dates that would be ambiguous with dayfirst=True.
    prices.iloc[:2, 0] = float("nan")
    fields = dict(prices=prices, volume_costs=costs, benchmark_prices=benchmark,
                  descriptive_df=metadata)
    for key, frame in fields.items():
        frame.to_csv(tmp_path / f"tf_system_data_{key}.csv")
    loaded = load_data()
    for actual, expected in zip(loaded[:4], fields.values()):
        pd.testing.assert_frame_equal(actual, expected, check_freq=False,
                                      check_names=False, check_dtype=False)
    assert loaded[4] == groups

    tickers = ["SIM_MT", "SIM_EQ"]
    window = qis.TimePeriod("2005-01-03", "2005-01-12")
    subset = load_data(time_period=window, tickers=tickers)
    for frame in subset[:2]:
        assert list(frame.columns) == tickers
        assert frame.index.equals(pd.bdate_range("2005-01-03", "2005-01-12"))
    assert list(subset[3].index) == tickers
    assert list(subset[2].columns) == ["Synthetic 60/40"]

    monkeypatch.setenv("TF_RESOURCE_PATH", str(tmp_path / "absent"))
    with pytest.raises(FileNotFoundError, match="TF_RESOURCE_PATH"):
        load_data()


def test_ticker_labels_are_not_parsed_as_dates(tmp_path, monkeypatch):
    tickers = ["2005-01-03", "2005-01-04"]
    frame = pd.DataFrame([[1.0, 2.0]], index=["2020-06-01"], columns=tickers)
    for key in ("prices", "volume_costs", "benchmark_prices"):
        frame.to_csv(tmp_path / f"tf_system_data_{key}.csv")
    metadata = pd.DataFrame({"group_data": "Bonds", "names": tickers}, index=tickers)
    metadata.to_csv(tmp_path / "tf_system_data_descriptive_df.csv")
    monkeypatch.setenv("TF_RESOURCE_PATH", str(tmp_path))
    prices, _, _, description, _ = load_data(tickers=tickers)
    assert prices.columns.equals(description.index)


def test_ohlc_reads_current_path_and_never_fetches_missing_data(tmp_path, monkeypatch):
    from papers.tf_systems.replication.atr_vs_vol import get_ohlc_data

    monkeypatch.setenv("TF_RESOURCE_PATH", str(tmp_path))
    expected = pd.DataFrame(
        {"PX_OPEN": [100], "PX_HIGH": [102], "PX_LOW": [98], "PX_LAST": [99]},
        index=pd.DatetimeIndex(["2005-01-03"]),
    )
    expected.to_csv(tmp_path / "tf_system_data_ohlc_es1.csv")
    pd.testing.assert_frame_equal(get_ohlc_data(), expected, check_names=False, check_dtype=False)
    monkeypatch.setenv("TF_RESOURCE_PATH", str(tmp_path / "other"))
    with pytest.raises(FileNotFoundError, match="tf_system_data_ohlc_es1.csv"):
        get_ohlc_data()
