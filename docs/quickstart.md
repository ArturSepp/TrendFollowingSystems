---
myst:
  html_meta:
    description: >-
      Install trendfollowing from source and compute two closed-form Sharpe ratios offline,
      AR(1) and ARFIMA, with the 260-day, zero-drift, single-filter conventions stated.
---

# Quickstart

*Author: [Artur Sepp](https://github.com/ArturSepp) / First recorded: [2026-08-16](https://github.com/ArturSepp/TrendFollowingSystems/commit/1bceb64e2e10fa0014d10f4fbb69c84ece61f667)*

Implemented in [trendfollowing](https://github.com/ArturSepp/TrendFollowingSystems).
Software citation: [CITATION.cff](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/CITATION.cff).

## Run from the 2.0.0 checkout

For the version without historical market files, run these commands from the checkout.

```console
python -m pip install .
python examples/quickstart.py
```

The examples in this checkout use closed forms or synthetic data.
[Historical replication](futures_universe_and_costs.md) requires licensed inputs.

## Install after publication

Once 2.0.0 has been published, you can install **trendfollowing 2.0.0** on
**Python 3.11** or newer and download just the standalone quickstart script.
These PowerShell commands pin the package version and the script revision.

```powershell
python --version
python -m pip install "trendfollowing==2.0.0"
python -c "from importlib.metadata import version; import trendfollowing as p; print(version('trendfollowing')); print('Pillow', version('Pillow')); print(p.__file__)"
Invoke-WebRequest -Uri 'https://raw.githubusercontent.com/ArturSepp/TrendFollowingSystems/2248d9bf866c3b2067c2e4ad1ef9cf7121d80fc5/examples/quickstart.py' -OutFile quickstart.py
python quickstart.py
```

The checks should report trendfollowing 2.0.0 and Pillow 13.0.0 or newer.
Installation and the script download need internet access. The calculation
runs offline and may compile Numba kernels the first time.

[Stable documentation](https://trendfollowingsystems.readthedocs.io/en/stable/)
tracks the released version. The
[latest channel](https://trendfollowingsystems.readthedocs.io/en/latest/)
follows `main` and may include unreleased changes.

## Quickstart source

The documentation includes that root script directly, so the runnable source and this page
cannot silently drift:

```{literalinclude} ../examples/quickstart.py
:language: python
:caption: examples/quickstart.py
```

The first line reports the installed package version. With the script's fixed parameters, the
AR(1) annualized Sharpe is `0.200195` and the ARFIMA(0,d,0) annualized Sharpe is `0.288820`.
Both are deterministic closed forms: they require no network or dataset, write no files, and
open no GUI. The stated convention is 260 trading days per year, zero underlying drift, and a
single 63-day EWMA filter. Change `PHI`, `D`, or `LONG_SPAN` first when exploring assumptions.

The package depends on `qis` for portfolio analytics and reporting. Continue with the
{doc}`maintained example workflows <workflows>` for
span selection, ACF prediction, and the synthetic backtest.

The two numbers are the closed-form Sharpe ratio of the
[closed-form Sharpe ratio chapter](sharpe_ratio_closed_form.md), evaluated under the AR(1) and
ARFIMA processes of [Sharpe ratios under white noise, AR(1) and ARFIMA](sharpe_under_processes.md);
[Notation and conventions](notation_and_conventions.md) defines the 260-day annualisation and the
Sharpe convention they use.
