---
myst:
  html_meta:
    description: >-
      Install trendfollowing from PyPI or source, with supported Python versions, runtime
      dependencies including qis, external futures data, the documentation extra, a development
      checkout with the test and lint groups, and a one-line check of the installation.
---

# Installation

*Author: [Artur Sepp](https://github.com/ArturSepp) / First recorded: [2026-10-01](https://github.com/ArturSepp/TrendFollowingSystems/commit/0bb930e9aba0b2c7d7a1dccbb26b05e3b77358c3)*

Implemented in [trendfollowing](https://github.com/ArturSepp/TrendFollowingSystems).
Software citation: [CITATION.cff](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/CITATION.cff).

The 2.0.1 examples run offline on synthetic inputs. Historical backtests require
data licensed for your intended use. The analytical layer and Monte Carlo
verification run without market data.

## Install from PyPI or source

The released version on PyPI is 2.0.1. It requires Python 3.11.5 or newer.
Install Pillow 13.1.0 or newer alongside it for the ImageMath security fix.

```console
python -m pip install trendfollowing==2.0.1 "Pillow>=13.1.0"
```

The source on `main` can be ahead of the latest release. Its `pyproject.toml` currently
requires Python 3.11.5 or newer. To install the source, run the following command in the
repository root:

```console
python -m pip install .
```

The distribution and import names are both `trendfollowing`. Earlier releases retain the
requirements in their package metadata. Continuous integration runs Linux on Python 3.11 to 3.14
and Windows and macOS on 3.12; Read the Docs builds with Python 3.12.

The current source declares these runtime dependency floors:

| Dependency | Minimum version | Used for |
|---|---|---|
| numpy | 2.0 | arrays and closed forms |
| pandas | 2.2.0 | time series and the dataset |
| scipy | 1.11 | special functions, filters and the test statistics |
| numba | 0.59 | compiled path simulation and system state machines |
| matplotlib | 3.8 | figures of the examples and the replication |
| Pillow | 13.1.0 | image processing used by matplotlib and qis |
| statsmodels | 0.14.2 | statistical utilities |
| [qis](https://github.com/ArturSepp/QuantInvestStrats) | 6.4.1 | EWMA recursions, returns, portfolio analytics and reporting |

`trendfollowing` delegates performance statistics, factsheets and plotting to qis and does not
reimplement them; cite [qis](https://github.com/ArturSepp/QuantInvestStrats/blob/main/CITATION.cff)
as well when a result uses its analytics.

## Check the installation

```console
python -c "import trendfollowing as tf; print(tf.__version__, tf.sharpe_ar1(phi=0.05, long_span=63))"
```

The command prints the installed version and the closed-form Sharpe ratio of a 63-day filter on
an AR(1) with $\phi=0.05$, approximately 0.200195. The [quickstart](quickstart.md) runs the same
calculation with explicit conventions.

## Data for backtests

Use `trendfollowing.universe.generate_synthetic_data()` for the offline examples.
To run historical backtests, set `TF_RESOURCE_PATH` to a directory of licensed CSVs
and call `trendfollowing.universe.load_data()`. See the
[external file schema](futures_universe_and_costs.md#implementation-in-trendfollowing).

## Documentation toolchain

The `docs` extra installs Sphinx, Furo, MyST and the sitemap extension used to build this site:

```console
python -m pip install ".[docs]"
```

## Development checkout

The root examples, the tests and the paper replication live in the source repository and are not
installed with the wheel:

```console
git clone https://github.com/ArturSepp/TrendFollowingSystems.git
cd TrendFollowingSystems
uv sync --locked --group test --group lint
uv run --no-sync pytest
```

The repository's [AGENTS.md](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/AGENTS.md)
and [CONTRIBUTING.md](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/CONTRIBUTING.md)
state the build, lint and documentation commands and the constraints on numerical changes. The
first-party software uses MIT from version 1.3.1.post1. Earlier releases retain their original
GPL-3.0-or-later terms. Preserve the full [licence](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/LICENSE)
and [upstream notices](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/NOTICE).
Market-data, vendor-service and manuscript permissions are separate; the software licence
does not grant those rights. Dependencies retain their own licences.

## See also

- [Quickstart](quickstart.md)
- [Example workflows](workflows.md)
- [Notation and conventions](notation_and_conventions.md)
- [API reference](api.md)
