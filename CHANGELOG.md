# Changelog

All notable changes to trendfollowing are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

- Require QIS 6.4.1 or later for skewness and kurtosis calculations with single-precision prices.

- Require Docutils 0.23.1 or later to address CVE-2026-144963 and CVE-2026-144966.
  Documentation builds use Python 3.13. Runtime Python support is unchanged.

## [2.0.1.post1] - 2026-12-21

### Fixed

- Link directly to the [documentation](https://trendfollowingsystems.readthedocs.io/en/latest/) from PyPI.
  This post-release leaves the public API, calculations and dependencies unchanged.

## [2.0.1] - 2026-12-19

### Added

- A Documentation PDF workflow builds the handbook with TeX Live and XeLaTeX and uploads
  the PDF as a GitHub Actions artifact.

### Changed

- Require Python 3.11.5 or newer so dependency updates can resolve QIS 6.1 and later.
- Build the Read the Docs `latest` site from `uv.lock` with the `docs` extra, the same
  environment as the CI documentation job, instead of resolving the newest dependency versions
  at build time. `tests/test_readthedocs_config.py` guards the build commands.

### Fixed

- Documented `trendfollowing.universe.generate_synthetic_data` and
  `trendfollowing.local_path.get_paths` in the API reference, and labelled `generate_data` as a
  maintainer utility that needs private packages. The documentation tests now require every
  public function or class of the package modules, not only the top-level exports.
- Updated the PyPI installation instructions and the quickstart checks to enforce the
  Python 3.11.5 minimum, including the patch version.
- Corrected the skewness master-curve ceiling in the `analytics.skewness` module docstring to
  2.4104 and removed the handbook caveat about the old value. No computed value changes.
- Rendered the documentation sidebar as a navigation landmark, so screen readers can reach it
  and `tools/check_deployed_docs.py` no longer reports missing navigation. The External
  documentation health workflow now runs that full audit daily and on dispatch.
- Include negative annualised drift in AR(1), MA(1) and ARFIMA expected returns.
  Equal positive and negative drifts now contribute equally.
- Use 2,000 positive lags of the normalised autocorrelation for ARFIMA expected returns,
  as in Section 5.1 of the paper. At zero fractional order, use the exact AR(1) formula.
  The archived figure inputs retain the original analytic values.

## [2.0.0] - 2026-12-05

### Breaking data change

- The source tree, wheel and source distribution exclude the eight historical futures,
  benchmark, OHLC, cost and metadata CSVs. Set `TF_RESOURCE_PATH` to an external folder
  of licensed CSVs before calling `load_data()`. Missing files now raise
  `FileNotFoundError`. The paper’s ATR comparison reads local OHLC files without an
  automatic Terminal request. See the [data guide](docs/futures_universe_and_costs.md).
- Use `trendfollowing.universe.generate_synthetic_data()` for offline examples.
  Its four simulated contracts and synthetic 60/40 benchmark are teaching inputs.
  Empirical replication requires the study’s licensed historical inputs.

### Changed

- Delegate the paired HAC Sharpe-difference test to QIS when its new public API is
  available, preserving the TFS signature and NamedTuple fields. Retain the existing
  implementation for older supported QIS versions; no dependency floor changes.

### Fixed

- Pass an explicit boolean date-order option to the external futures and OHLC CSV loaders,
  fixing pandas 3.1 compatibility when QIS defaults to `dayfirst=None`. Preserve every
  input ISO date and keep the pandas 3.1 validation covered with older locked dependencies.
- Start portfolio EWMA covariance from zero in all three systems, including with older
  supported QIS versions whose portfolio-variance API has no seed argument. Use an explicit
  zero seed with newer QIS and a compatibility kernel with the same update and missing-data
  decay for older QIS. Preserve current-weight risk estimation, next-period P&L, zero-variance
  leverage handling and warmup rules. Regression tests cover targeted future-price invariance
  for all three systems and both covariance paths against an independent reference.
- Seed per-market EWMA volatility with each instrument's first finite squared return instead
  of its full-sample variance, removing future-data dependence from initialization. Preserve
  the existing volatility lag, position/P&L timing and warmup rules. Startup estimates and
  first tradable dates can change, including for instruments with an initially zero return.
  Regression tests cover independent estimator references, future-data invariance, and the
  existing lag and warmup rules, including portfolio-targeted European and TSMOM runs.

## [1.4.0] - 2026-10-22

### Changed

- Dropped Python 3.10 support; the minimum supported Python version is now 3.11.
- Required patched Pillow >= 13.0.0 for every supported interpreter and removed the
  Python 3.10 lockfile fallback to Pillow 12.3.0.
- Updated the CI matrix, minimum-dependency job and installation documentation for
  Python 3.11+, and removed the obsolete test/docs TOML parser compatibility dependency.

### Fixed

- Updated the locked certifi dependency to 2026.10.19 to address its reported vulnerability.

## [1.3.1.post1] - 2026-10-19

### Changed

- Licensed the first-party software under MIT, retaining Artur Sepp and Vladimir Lucic's
  copyright and authorship. Earlier published versions and tags retain their original terms.
- Included full ARFIMA Unlicense and QIS MIT attributions in both distribution archives,
  and aligned package metadata, citation and current installation/licensing guidance.
- This is a licensing-only post-release: numerical implementations, public APIs, dependency
  requirements and the eight packaged futures-data files are unchanged. Market-data,
  vendor-service and manuscript permissions remain separate from the software licence.

## [1.3.1] - 2026-10-07

### Fixed

- `run_american_system` and `run_tsmom_system` with `portfolio_covar_span` now give zero
  leverage on days with non-positive portfolio variance, matching `run_european_tf_system`.
  `np.reciprocal` was called with `where=` but no `out=`, which leaves the masked cells
  uninitialised, so those days took arbitrary leverage. On the packaged futures data this turned
  the zero American weights of the warmup period into NaN, which dropped the cost of opening the
  first positions. Days with positive portfolio variance are unchanged.
  `tests/test_portfolio_vol_target.py` covers all three runners. This entry was previously listed
  under 1.3.0, but the change merged after that release.
- Titled documentation pages other than the homepage `<page title> - trendfollowing`, instead
  of ending every title with the full site title, which search results cut off.
- Removed the site-wide meta description, which every page carried beside its own; each page
  now has one description, from its front matter.
- Left the noindex search page and the general index out of the sitemap.
- Pages built for the `stable` version name their `latest` address as canonical, so search engines
  no longer see each page twice. Numbered versions keep their own canonical address. No signature
  or computed value changes.

## [1.3.0] - 2026-10-01

### Added

- Added the trendfollowing handbook to the documentation, in the style of the qis and
  optimalportfolios handbooks: fourteen methodology chapters and a case study in four parts
  (foundations, the European system in closed form, reference systems, evidence and inference),
  each with an eight-row convention card, results with concise proofs, Insight and Pitfall
  callouts and a worked example executed by `tests/test_documentation_examples.py`; a notation
  chapter, a single bibliography with Crossref-checked DOIs, an installation page, a
  documentation standard, and an API reference generated with autodoc and grouped by chapter.
  `tests/test_documentation_handbook.py` enforces the page structure, references, API coverage
  and GitHub-portable mathematics.

## [1.2.0] - 2026-09-08

### Added

- Added explicit stack dependency and optional-import boundary checks, including
  isolated maintainer adapters, plus a fresh Python 3.10 lowest-direct dependency CI lane.

- Added tag-driven PyPI Trusted Publishing with release-identity and distribution
  validation; creating a GitHub Release remains optional.

### Changed

- Migrated project licence metadata to the PEP 639 SPDX expression
  `GPL-3.0-or-later` and declared the repository's `LICENSE` file.
- Raised the pandas runtime floor from 2.0 to 2.2.0.

- Separated development runners from automated pytest modules: source-adjacent workflows now
  live in no-init `run_local/*_run.py` folders with `Locals` / `run_local(local=...)`, while
  root examples use the same dispatcher names and published paper replication scripts retain
  their existing orchestration contract. Development runners are excluded from distributions.

- Aligned package summaries, software citations, README navigation, and documentation
  landing pages with the canonical package identity and Read the Docs documentation.

- Replaced the legacy GitHub Pages documentation build with redirects to Read the Docs.

### Removed

- Retired the development-only `dev` extra. Repository tests now use the PEP 735 `test`
  dependency group, lint uses `lint`, and the user-facing `docs` extra is unchanged.

### Fixed

- Raised the statsmodels runtime floor to 0.14.2 to exclude the 0.14.0 wheel's reproduced
  binary incompatibility with the required NumPy 2.0.

## [1.1.0] - 2026-08-17

### Changed
- Pointed package metadata and the README documentation badge to the deployed
  canonical GitHub Pages site after Maintainer Gate A passed.
- Established the minimal Sphinx/MyST documentation site and a warning-as-error
  GitHub Pages workflow. The server-rendered landing page routes readers to the
  quickstart, example workflows, API map, paper replication, project history,
  source, issue tracker, citation metadata, PyPI, and the `qis` dependency.
- Moved the installable package from `trendfollowing/` to `src/trendfollowing/`.
  Distribution and import names, public call signatures, examples, tests, paper
  replication modules, resources, and numerical results are unchanged. CI now
  tests a normal install and verifies a built wheel from outside the checkout.
- Moved the immutable futures CSVs into `src/trendfollowing/resources/futures/`
  and included them in wheels and source distributions. The default data path is
  resolved with `importlib.resources`; `TF_RESOURCE_PATH` remains an external
  override and is evaluated whenever a loader is called.
- Writable paper caches and outputs now default under `~/.trendfollowing` after
  installation while retaining repository-root defaults in a source checkout.
  Installed package files are never treated as writable configuration or data.
- Aligned the README, package summary, citation metadata, and repository guidance
  on one public role and boundary. Installation now leads with
  `pip install trendfollowing`, and the documented `qis >= 5.0.9` floor matches
  package metadata.
- Brought `src/trendfollowing`, tests, and root examples under the declared Ruff
  E/F/W line-length gate. Intentional public re-export modules retain narrowly
  scoped F401 exceptions; the formatting cleanup does not alter numerical results.

### Added
- Added a dated, neutral package-choice guide comparing `trendfollowing` with pysystemtrade,
  vectorbt, and Backtesting.py across analytical scope, reference systems, data, scientific
  replication, general backtesting, production integration, audience, and license implications.
  Competitor claims link to audited official sources, and undocumented capabilities remain
  explicitly unknown.
- Added a focused European, American, and TSMOM comparison and backtest guide covering inputs,
  outputs, units, costs, volatility targeting, warmup and no-look-ahead timing, packaged-universe
  overrides, `qis` delegation, the authoritative empirical example, and verification routes.
- Added a focused Sharpe-prediction and attribution guide covering point-in-time versus in-sample
  use, volatility normalization, lag and drift estimation, packaged-data coverage, missing
  observations, paper-replication conventions, output interpretation, and estimation risk.
- Added a task-oriented closed-form analytics and span-selection guide covering white-noise,
  AR(1), ARFIMA, and empirical-ACF inputs; output and cost units; arithmetic excess-return
  Sharpe; exact versus leading-order results; the authoritative root example; and failure modes.
- Added `examples/quickstart.py` as the single offline, deterministic first-success source for
  AR(1) and ARFIMA closed forms. The documentation includes that root file mechanically, and
  tests execute it from an installed package without allowing output files or GUI access.
- Added headless temporary-directory smoke tests for every claimed root example and documented
  their environment, data boundary, runtime, output files, and compact expected results.
- Added a dependency-free deployed-documentation audit that checks bounded HTTP fetches,
  redirects, canonical URLs, crawler directives, server-rendered content and navigation,
  internal task routes, required project links, `robots.txt`, and the generated sitemap.
- Added persistent Search Console HTML verification, generated sitemap support,
  and a crawler-visible `robots.txt` declaration for the canonical Pages site.
- `tests/test_docs_foundation.py` guards the canonical documentation URL,
  required navigation, package-choice source contract, docs dependency extra,
  ignored build output, and Pages workflow contract.
- `tests/test_src_layout.py` guards the src layout, prevents the root `papers.*`
  path exception from masking a legacy package, and keeps public examples at the
  repository root.
- `tests/test_packaged_resources.py` guards bundled-resource completeness,
  call-time environment overrides, and the explicit external regeneration path.
- Expanded `tests/test_version_metadata.py` to require installed runtime,
  project, citation, and README version metadata to agree and to guard the
  canonical public identity.

### Fixed
- Replaced the stale literal `trendfollowing.__version__ == "1.0.0"` with the
  installed distribution version from `importlib.metadata`. An uninstalled
  direct source import reports `0+unknown` instead of inventing a release value.
- Removed an undefined `credit_df` entry from maintainer-only data regeneration
  and made screener figure output honor `TF_FIGURE_PATH`.

## [1.0.5] - 2026-08-01

### Fixed
- Every `axis=1` `pd.concat` in `trendfollowing` and in `papers/` states `sort=` explicitly - 62
  call sites, 43 `sort=True` where the joined index is dates and 19 `sort=False` where it is a
  lag, a span, a Monte-Carlo path or a fund label. pandas 2.2 sorted the union of two
  DatetimeIndexes whatever the argument said; pandas 3.0 honours an explicit `sort=False` and
  pandas 4 drops the implicit sort too. The exposure is the same in both trees: a backtest nav
  joined to a benchmark on a different calendar (`backtests.py`, `backtest_figs.py`,
  `paper_figures.py`) would be built on an out-of-order time axis, with no exception - a
  different number in a published exhibit. Test suite unchanged.

### Added
- `tests/test_concat_sort_convention.py`: an `axis=1` `pd.concat` under `trendfollowing/` or
  `papers/` without an explicit `sort=` fails the suite. Static, reads the source with `ast`.

## [1.0.4] - 2026-07-28

**Portfolio-level volatility targeting in the European system produced undefined
leverage on days of non-positive portfolio variance, and this release is the first
to carry the fix.** `np.reciprocal(..., where=portfolio_var > 0.0)` was called
without `out=`, so the cells the mask skips were left holding whatever the freshly
allocated buffer contained rather than zero. `run_european_tf_system` with
`portfolio_covar_span` set could therefore apply arbitrary leverage on those days,
and the value was not reproducible between runs. The fix (`4b6e39a`, 2026-07-22)
allocates a zero array and passes it as `out=`, so a non-positive-variance day
gets zero leverage. Any European-system result produced with `portfolio_covar_span`
set on a version at or below 1.0.3 should be regenerated.

`trendfollowing/systems/american.py` and `trendfollowing/systems/tsmom.py` still
call `np.reciprocal` the same way. Those two lines are unchanged in this release
and are the open item behind it.

1.0.3 was published without a changelog entry; it was a version bump in
`pyproject.toml` and nothing else (`ff28a8a`).

### Added

- `tests/test_version_metadata.py`: `pyproject.toml`, `CITATION.cff` and the
  `@software` BibTeX entry in `README.md` must carry the same version, and
  `date-released` must be an ISO date. The three had drifted — see below.
- A version-carrying `@software` BibTeX entry in `README.md`. The README cited the
  paper and nothing else, so a replication had no way to record which version of
  the code it ran; for a replication package that is the citation that matters.

### Fixed

- `CITATION.cff` said 1.0.0 against a published 1.0.3, so anyone citing the package
  from that file named a release three patches behind the code that produced the
  paper's tables. It now says 1.0.4 with a current `date-released`, and the new test
  fails if it drifts again.

### Changed

- `numpy` floor raised to `>=2.0`, matching the rest of the stack. No resolution
  changes: `qis` already requires it, so every install has resolved numpy 2.x
  regardless of what this file declared.
- ruff no longer selects `I`. Import order here groups the scientific stack before
  the project packages, which isort's ordering contradicts; the rule was selected in
  this repository and in no other of the stack.
- `AGENTS.md` records the top-level `tests/` layout as a deliberate
  replication-package deviation rather than a drift from the in-package convention
  the siblings use.

### Removed

- `.coverage` and `example_ar1_knife_edge.png` are no longer tracked. Both are
  generated: the PNG is written into the working directory by
  `examples/analytic_sharpe_vs_span.py`, and nothing in the README or the papers
  tree references it. `.gitignore` now covers `.coverage*` and `example_*.png`.

## [1.0.2] - 2026-07-22

### Added

- `trendfollowing.local_path` and `trendfollowing/settings.yaml`: qis-style path
  resolution for all resource and output folders. Relative settings entries
  resolve against the repository root, and the environment overrides
  `TF_RESOURCE_PATH`, `TF_PAPERS_PATH` and `TF_OUTPUT_PATH` take precedence, so
  a source checkout runs with no configuration and a pip install points the
  settings at local data.
- `RESOURCE_RELOCATION_ROADMAP.md` mapping the old data locations to the new
  `resources/` layout.

### Changed

- Static resources moved out of the package to the repository root: futures
  prices and costs under `resources/futures/` (the minimal dataset for running
  the package), paper replication caches under `resources/papers/<paper>/`
  (not shipped with pip). The wheel ships code plus `settings.yaml` only, and
  `[tool.setuptools.package-data]` no longer packages CSV files.
- qis dependency raised to `qis >= 5.0.9`. Regime-conditional figures run
  through the native `qis.plot_regime_data` with
  `PerfParams(sharpe_convention=SharpeConvention.ARITHMETIC)`, the exactly
  additive decomposition that `trendfollowing.conventions` fixes, and the
  replication figures use the qis plot interfaces throughout
  (`plot_time_series` with regime shadows, `plot_bars`, `plot_scatter`,
  `plot_line`, `plot_stack`).

### Fixed

- A figure-output path in the replication tree pointed to a shadow folder
  instead of the folder the paper source includes, so regenerated figures did
  not reach the compiled manuscript.
- `PerfParams.copy()` in qis dropped `sharpe_convention` and silently reverted
  regime decompositions to the per-annum convention. Fixed upstream in
  qis 5.0.9, which this release requires.

## [1.0.1] - 2026-07-21

### Added
- `trendfollowing.conventions` — the single source for the return conventions
  both papers fix. Exports `AF_DAILY = 260` (the papers' trading-day
  annualisation, passed explicitly in place of the 252 that `qis` infers from
  the calendar density of the futures panel), `PPY_QUARTERLY = 4`,
  `PPY_MONTHLY = 12` and `compute_daily_annualised_vol`. Sharpe ratios are
  arithmetic throughout — `sqrt(a) * mean / std` of periodic simple excess
  returns — because the JOIM paper's regime decomposition (Proposition 1) is
  exact only under arithmetic means, and the SIFIN paper's analytic Sharpe
  ratios use the same convention. All four symbols are re-exported from the
  package top level.

### Changed
- Replication scripts (`aggregated_skewness_fig.py`, `sg_sharpe_test.py`,
  `verify_skewness_directions.py`) take their annualisation and Sharpe
  convention from `trendfollowing.conventions` instead of restating it locally.
- Daily futures data are stored as prices built from log returns; returns are
  extracted with `qis.to_returns` with the `is_log_returns` flag stated at the
  call, and periodic returns for regime sampling are arithmetic simple returns
  at calendar anchors.

### Fixed
- Typos in the SIFIN paper source.

### Removed
- A stray `sg.log` and a generated `.thm` file tracked in the repository.

## [1.0.0] - 2026-07-20

Initial public release: the replication package for *The Science and Practice
of Trend-Following Systems*.

### Added
- `trendfollowing` package (`backtests`, `universe`, `systems.tsmom`) and the
  `papers/tf_systems` replication tree with paper source and figures.
- CI workflow running the test suite, with the repository root on `sys.path` so
  tests can import the `papers.*` modules.
- Contribution guidelines, an issue template, and `AGENTS.md`.
- README with PyPI badges, paper figures, an ecosystem overview, and a pointer
  to the SSRN working paper.

### Fixed
- Canonical GPL-3.0 licence text, so GitHub detects the licence.
- README math rendering.

---

The documentation and infrastructure entries above landed after 1.0.0 was
published to PyPI and are not separately versioned; they ship in 1.0.1.
