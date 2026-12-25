"""Exercise the paper OHLC reader with a synthetic CSV file."""

import pandas as pd
import pytest


@pytest.fixture(autouse=True)
def require_boolean_csv_dayfirst(monkeypatch):
    """Keep the pandas 3.1 CSV contract covered even with older locked pandas."""
    read_csv = pd.read_csv

    def strict_read_csv(*args, **kwargs):
        if not isinstance(kwargs.get('dayfirst', False), bool):
            raise ValueError('dayfirst must be bool, not None')
        return read_csv(*args, **kwargs)

    monkeypatch.setattr(pd, 'read_csv', strict_read_csv)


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
