---
myst:
  html_meta:
    description: >-
      Install trendfollowing 2.0.0 from PyPI and compute two closed-form Sharpe ratios offline,
      AR(1) and ARFIMA, with the 260-day, zero-drift, single-filter conventions stated.
---

# Quickstart

*Author: [Artur Sepp](https://github.com/ArturSepp) / First recorded: [2026-08-16](https://github.com/ArturSepp/TrendFollowingSystems/commit/9bd68c2852327d77e79883a15cec6532792f0489)*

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

## Install from PyPI

You can install **trendfollowing 2.0.0** on
**Python 3.11** or newer and download just the standalone quickstart script.
Use a fresh Python environment and run these PowerShell commands from a working
directory outside the source checkout. The commands pin the package and script.

```powershell
python --version
python -m pip install "trendfollowing==2.0.0"
python -c "from importlib.metadata import version; import trendfollowing as p; print(version('trendfollowing')); print('Pillow', version('Pillow')); print(p.__file__)"
Invoke-WebRequest -Uri 'https://raw.githubusercontent.com/ArturSepp/TrendFollowingSystems/e5b5318fae456cf11b12eff068fff72e9f76f0a9/examples/quickstart.py' -OutFile quickstart.py
python quickstart.py
```

The checks should report trendfollowing 2.0.0 and Pillow 13.0.0 or newer.
The import path should point to the environment's `site-packages`.
Installation and the script download need internet access. The calculation
runs offline and may compile Numba kernels the first time.

### Verified on Windows

On 5 December 2026, a clean PyPI install on **CPython 3.11.16** installed
**trendfollowing 2.0.0** and **Pillow 13.0.0**, meeting the patched Pillow minimum.
`pip check` reported no broken requirements. The published script ran outside the
source checkout and produced these annualized Sharpe ratios:

| Model | Annualized Sharpe |
| --- | ---: |
| AR(1) | `0.200195` |
| ARFIMA(0,d,0) | `0.288820` |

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

The first line reports the installed package version. Both results are deterministic closed
forms and require no network or dataset. The script writes no files and opens no GUI. It uses
260 trading days per year, zero underlying drift, and a single 63-day EWMA filter. Change `PHI`,
`D`, or `LONG_SPAN` first when exploring assumptions.

The package depends on `qis` for portfolio analytics and reporting. Continue with the
{doc}`maintained example workflows <workflows>` for
span selection, ACF prediction, and the synthetic backtest.

The two numbers are the closed-form Sharpe ratio of the
[closed-form Sharpe ratio chapter](sharpe_ratio_closed_form.md), evaluated under the AR(1) and
ARFIMA processes of [Sharpe ratios under white noise, AR(1) and ARFIMA](sharpe_under_processes.md);
[Notation and conventions](notation_and_conventions.md) defines the 260-day annualisation and the
Sharpe convention they use.
