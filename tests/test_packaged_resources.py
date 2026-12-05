"""Historical data must be explicitly supplied and never silently simulated."""

import pytest

from trendfollowing import universe


@pytest.mark.parametrize("path", [None, "", "   "])
def test_empirical_load_requires_explicit_path(monkeypatch, path):
    if path is None:
        monkeypatch.delenv("TF_RESOURCE_PATH", raising=False)
    else:
        monkeypatch.setenv("TF_RESOURCE_PATH", path)
    with pytest.raises(FileNotFoundError, match="TF_RESOURCE_PATH.*licensed"):
        universe.load_data()


def test_incomplete_external_panel_fails_without_fallback(monkeypatch, tmp_path):
    monkeypatch.setenv("TF_RESOURCE_PATH", str(tmp_path))
    (tmp_path / "tf_system_data_prices.csv").touch()
    with pytest.raises(FileNotFoundError, match="tf_system_data_benchmark_prices.csv"):
        universe.load_data()


def test_generate_data_requires_explicit_external_destination(monkeypatch):
    monkeypatch.delenv("TF_RESOURCE_PATH", raising=False)

    with pytest.raises(RuntimeError, match="TF_RESOURCE_PATH"):
        universe.generate_data()
