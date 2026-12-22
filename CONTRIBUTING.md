# Contributing to TrendFollowingSystems

*Author: [Artur Sepp](https://github.com/ArturSepp) / First recorded: [2026-08-22](https://github.com/ArturSepp/TrendFollowingSystems/commit/f484c4924276814fe4219574976fca8c0a9e6299)*

Implemented in [trendfollowing](https://github.com/ArturSepp/TrendFollowingSystems).
Software citation: [CITATION.cff](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/CITATION.cff).

Thanks for your interest in `trendfollowing`. The package is the replication library for
*The Science and Practice of Trend-Following Systems*, so published results and the distinction
between reusable package workflows and paper replication constrain what can change.

## Scope

In scope:

- Bug fixes in closed-form analytics, process models, system implementations, or backtests
- Numerical robustness improvements with an independently computed regression test
- Compatibility work for supported Python, `numba`, and `qis` releases
- Documentation, deterministic examples, packaging, and terminal-free tests

Open an issue before writing code that changes analytical formulas, public signatures, dependency
floors, the external data interface, or replication orchestration. Performance analytics and
reporting belong in `qis`; do not reimplement them here. Do not submit proprietary data, generated
figures, backtest output, or changes to published paper values.

## Reporting a bug

Use the bug-report template and include the `trendfollowing` version, Python version, operating
system, a minimal reproducer, and the full traceback or incorrect output. Prefer generated data.
If the problem concerns a paper result, name the exhibit and the replication command used.

## Starter tasks

These are bounded proposals, not assigned issues or confirmed defects. Recheck source and open
work before agreeing one task. Use the existing [feature form](https://github.com/ArturSepp/TrendFollowingSystems/issues/new?template=feature_request.yml),
Area **Documentation or deterministic example**. Include the task ID, owner, exact paths, reproduction, acceptance and focused
check under Proposed behavior; retain required boundary checkboxes. Use the bug form only for
observed incorrect behaviour. Keep numerical code, public signatures, dependencies, fixtures and
canonical examples unchanged for these documentation tasks.

### TF-1: clarify closed-form output

Owner: TrendFollowingSystems. Edit only `docs/quickstart.md` to resolve one observed output-reading ambiguity. Acceptance: identify both model Sharpe numbers and the 260-day/zero-drift convention without calling them realised investment results.

```console
python examples/quickstart.py
python -m pytest tests/test_examples.py -k quickstart -q
```

### TF-2: explain the offline data boundary

Owner: TrendFollowingSystems. Edit only `docs/workflows.md` to clarify which workflow uses generated inputs and which uses licensed historical inputs. Acceptance: a reader can choose a data-free task without changing resource paths or frozen data.

```console
python -m pytest tests/test_packaged_resources.py -q
```

### TF-3: check release navigation

Owner: TrendFollowingSystems. Edit only `docs/quickstart.md` to clarify one released-versus-main boundary. Acceptance: keep the pinned canonical script and distinguish stable/main without changing paper values or packaging.

```console
python -m pytest tests/test_docs_foundation.py -q
```

Run the package's existing strict HTML command after a documentation edit and inspect the
changed passage. On the maintainer's OneDrive checkout, dot-source the shared
`Enter-AgentRepo.ps1` first and use `C:\Python\TrendFollowingSystems312\Scripts\python.exe`.
Keep exports, caches, builds and run output on C. The `uv` setup below is for ordinary contributor
checkouts outside OneDrive; never create `.venv` in the synchronized checkout.

Follow the [shared documentation verification guidance](https://github.com/ArturSepp/ArturSepp/blob/main/docs/documentation_standard.md#user-content-verification-and-adoption).
Record the revision, actual versions, exact checks and skips, rendered review and material
automation assistance. Preserve MIT licensing and retained third-party attribution. Automated checks do not
establish independent reader success. Review time and acceptance are not promised.

## Development setup

```bash
git clone https://github.com/ArturSepp/TrendFollowingSystems.git
cd TrendFollowingSystems
uv sync --locked --group test
uv run --no-sync pytest
uv run --locked --only-group lint ruff check src/trendfollowing/
```

The default pytest configuration runs the top-level terminal-free suite and exposes the repository
root only for imports from the paper replication package. Development runners under `run_local/`
are excluded from distributions and must not become test modules or public imports.

Build the documentation with the same warning gates used in CI:

```bash
uv sync --python 3.13 --locked --extra docs
uv run --no-sync python -m sphinx -E -W --keep-going -b html docs docs/_build/html
uv run --no-sync python -m sphinx -E -W -b linkcheck docs docs/_build/linkcheck
```

`--locked` intentionally fails when `pyproject.toml` and `uv.lock` disagree. Dependency groups are
contributor environments, not package extras: use `test` for pytest, `lint` for Ruff, and retain
the `docs` extra for Read the Docs.

## Release documentation channels

Read the Docs `latest` builds `main`. The `stable` channel builds the maintained `stable`
branch, which contains the current released package code and reviewed documentation corrections.
The current baseline is TFS 2.0.1 on Python 3.11.5 or newer, with Pillow 13.0.0 or newer.
Read the Docs supports this explicit branch through its
[custom stable version convention](https://docs.readthedocs.com/platform/stable/versions.html).

When correcting instructions for an existing release, commit the fix to `main` and backport the
applicable documentation changes to `stable`. Keep package code, dependencies and version
metadata on `stable` aligned with the released tag. Advance that baseline only after a new
package release has passed verification. Published release tags and PyPI artifacts remain
immutable.

After pushing, verify both Read the Docs builds and inspect each published quickstart's package
pin, Python version, Pillow requirement and canonical example link. A successful build can
still serve stale instructions when its source branch or tag predates the correction.

The **External documentation health** workflow checks both published quickstarts daily, on
relevant pushes to `main`, and on manual dispatch. Push runs retry for up to ten minutes to
give Read the Docs time to publish both channels. Run the check locally with:

```console
python tools/check_deployed_docs.py --quickstarts
```

The check rejects stale package pins, Python setup claims, Pillow minimums and example URLs,
including conflicting install commands. Failed requests, missing content and channel redirects
also fail it. Each request has a timeout and bounded retries. The expected released workflow is
recorded in the `QUICKSTART_*` constants in `tools/check_deployed_docs.py`; advance those values
with a verified released quickstart and align both published channels before accepting the check.

The same workflow also audits the published `latest` site daily and on manual dispatch. The audit
covers the priority pages' titles, descriptions, canonical URLs, main content, robots directives
and navigation landmark, plus `robots.txt` and the sitemap. It cannot wait for a deployment, so
push runs skip it. Run it locally with:

```console
python tools/check_deployed_docs.py
```

The **Documentation PDF** workflow builds the handbook PDF with TeX Live, xelatex, latexmk and
xindy on pull requests and pushes that change the documentation or the package. It uploads the
PDF and the LaTeX log as an artifact. Add `formats: [pdf]` to `.readthedocs.yaml` only after
this workflow passes on `main`.

## Pull requests

- Keep one focused topic per pull request.
- Add a regression test that fails before a behavioral fix and passes afterwards.
- Preserve look-ahead, return, annualisation, signal, and volatility-targeting conventions.
- Verify numerical changes independently; do not update expected values to fit changed output.
- Keep licensed data outside the checkout. Preserve `papers/`, `TF_RESOURCE_PATH` and the universe definitions.
- Do not commit generated output, private data, local paths, or development environments.
- Run the relevant test, lint, documentation, and wheel checks before submitting.
- Do not bump package or citation versions; releases are handled separately.

## Replication

Changes to analytics, processes, or system implementations require the relevant independent
closed-form/Monte Carlo cross-check and replication verification. Report any mismatch rather than
changing the paper or its expected values.

## Conduct and licence

Be civil and assume good faith. By contributing, you agree that your contribution is licensed
under this project's MIT licence, preserving applicable third-party notices.
