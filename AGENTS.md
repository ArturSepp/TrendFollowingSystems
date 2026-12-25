## Python environment (mandatory)

- On this Windows workspace, always use **uv-managed Python 3.12** to create or repair
  environments, including build and test environments. Never use a Codex runtime, system
  Python, the `py` launcher or a bare `python` command as the base interpreter.
- In PowerShell set
  `$base = Join-Path $env:APPDATA 'uv\python\cpython-3.12-windows-x86_64-none\python.exe'`.
  If missing, run `uv python install 3.12` and recheck. If uv is off PATH, use
  `C:\Python\ArturSepp312\Scripts\uv.exe`. Stop if the managed runtime is unavailable.
- Keep environments under `C:\Python`. Never create, use or install into an environment in
  OneDrive. Report any existing OneDrive environment for removal.
- If the environment is missing, run `& $base -m venv C:\Python\TrendFollowingSystems312` before
  invoking any setup helper that requires the environment to exist.
- For repairs, back up `pyvenv.cfg` and the launchers. Preserve installed packages. For a
  standard Python 3.12 venv run `& $base -m venv --upgrade --without-pip C:\Python\TrendFollowingSystems312`.
  For a uv-created 3.12 environment (`uv =` in `pyvenv.cfg`), update only `home` to the
  directory returned by `Split-Path -Parent $base`. Preserve uv's launchers and settings.
- After creation or repair, run the environment's `Scripts\python.exe` with
  `-I -B -c "import encodings, sys; print(sys.version, sys.prefix, sys.base_prefix)"`.
  Verify Python 3.12, the intended environment and the managed base directory before proceeding.
- Use `C:\Python\TrendFollowingSystems312\Scripts\python.exe` for Python, tests, lint and package installation.
  Before any uv project command, set `$env:UV_PROJECT_ENVIRONMENT = 'C:\Python\TrendFollowingSystems312'`
  in the same shell. Never let uv create a checkout-local `.venv`. For `uv pip`, pass
  `--python C:\Python\TrendFollowingSystems312\Scripts\python.exe`.
- Run standard portfolio tasks through
  `& "$env:USERPROFILE\OneDrive\analytics\my_github\ArturSepp\scripts\repo_governance\Invoke-Repo.ps1" -Task verify`.
  Use `-Task check` or `-Task test` for a narrower run. The launcher selects this repository's
  external interpreter and routes generated state to C:.

<!-- BEGIN PRIVATE CI -->
## Local verification and private CI

- Run focused checks locally while editing. Before an authorised push, run the repository's
  local verification (use `Invoke-Repo.ps1 -Task verify` where registered). Batch related,
  verified commits into one push per milestone. Keep unrelated changes separate.
- The $12 monthly GitHub Free compute allowance is shared across each billing owner's
  private repositories. Keep paid usage at $0 with the spending limit enabled.
  Keep standard public CI intact. It does not consume this allowance.
- Before triggering private CI, check the owner's remaining allowance against the estimated
  cost of all jobs, using recent runtimes and accounting for runs in flight.
  Reserve room for required checks. Defer optional runs if usage is unknown. When the
  remaining allowance cannot cover a run, continue locally and report CI as pending
  until the allowance resets.
- Check the exact commit for queued, running or successful checks before dispatching.
  Avoid duplicate runs and empty trigger commits. Diagnose failures locally and retry
  only affected jobs when possible. Retry a billing failure only after the block clears.
- Preserve required PR, packaging and release checks. Report local results separately
  from hosted CI. Never bypass checks, enable paid usage or change repository visibility
  to work around a limit.
<!-- END PRIVATE CI -->

<!-- BEGIN ENVIRONMENT REUSE -->
## Environment reuse and cleanup on Windows

- Reuse `C:\Python\TrendFollowingSystems312` across branches, worktrees, tests, examples,
  documentation and retries. Check `sys.prefix` and the imported source path. Never
  repoint a shared editable install to another checkout. Use a fresh process or output
  directory for repeat runs. Do not create persistent environments per stage or task.
- Preserve explicitly required paper, production, candidate and rollback environments.
  Historical run instructions do not authorise recreating them. Never replace a missing
  production environment with a different version. Follow its qualification procedure.
- For a required clean install, use approved inputs locally or in an existing CI job.
  Locally use at most one temporary `C:\Python\TrendFollowingSystemsCheck312`. Run independent profiles
  sequentially from empty installs. Keep all existing test and isolation requirements.
  Never nest environments or accumulate package copies inside an existing environment.
- If the temporary path is occupied, report it and stop that check. Never choose another
  name or clear a pre-existing path. Set `UV_PROJECT_ENVIRONMENT` to the exact target
  and use its explicit interpreter. Save versions, artifact hashes and results before cleanup.
- In `finally` restore prior settings and remove only the temporary installation created by
  this run, including on failure. First verify ownership, the resolved absolute path, absence
  of links or junctions that could redirect deletion, and that no process is using it.
  Preserve shared caches. Removing any pre-existing environment needs explicit approval.
- Compare `C:\Python` before and after installation or release work. Report any residue.
  A completed check leaves no new temporary environment, package tree or build directory.
<!-- END ENVIRONMENT REUSE -->

<!-- BEGIN LOCAL RUNNERS -->
## Local Python runners (mandatory)

- Every local runner, including research scripts, backtests, diagnostics, examples and
  paper replication scripts, must define `class Locals(Enum)` and `run_local(local: Locals)`.
  This applies in every directory, even for a single case. Keep any additional parameters.
- The `if __name__ == '__main__':` guard must contain only a direct call to
  `run_local(local=Locals.<CASE>)` with an explicit enum member. Preserve the user's selected
  case and settings when editing. Put any run-all logic inside the dispatcher.
- Never replace `Locals` or `run_local` with `main()`, wrap the local entry point in `main()`,
  or route it through a command-line parser. If a CLI is needed, keep it separate and
  have it call `run_local(local=...)`.
<!-- END LOCAL RUNNERS -->

# AGENTS.md

Guidance for AI coding agents working in the **TrendFollowingSystems** repository.

## OSS documentation standard

- Before creating or substantively revising reader-facing documentation, read the
  [shared OSS documentation standard](https://github.com/ArturSepp/ArturSepp/blob/main/docs/documentation_standard.md).
  It owns the common layout, author/date attribution, portable Markdown mathematics,
  references, reproducible figures, and review requirements.
- Apply this repository's API, docstring, data, build, and validation conventions alongside
  that guide. Keep package-specific procedures here or in the local documentation supplement;
  update common rules in the shared guide instead of maintaining another copy.
- Linking the standard does not mark legacy pages migrated or reviewed. Preserve explicit
  pending work and record checks actually performed.

## Project overview

`trendfollowing` provides closed-form trend-following analytics, reference system
implementations, and reproducible futures evidence in Python for quantitative researchers
and practitioners. It is a research and replication library, not a broker integration or
general-purpose execution engine; portfolio analytics and reporting are delegated to `qis`.

It is the replication package for *The Science and Practice of Trend-Following Systems*
(Sepp and Lucic, 2026). Distribution and import name `trendfollowing`. Licensed
**MIT** from 1.3.1.post1 (`LICENSE`, retained upstream terms in `NOTICE`). Depends on `qis` for
analytics and reporting.

## Ecosystem position

This package is one of ten public Python libraries maintained at
[github.com/ArturSepp](https://github.com/ArturSepp). Check the owning package before
adding a capability or copying code between repositories.

| Package | Repository | Purpose |
|---|---|---|
| `qis` | QuantInvestStrats | performance analytics, backtesting, and factsheet reporting |
| `optimalportfolios` | OptimalPortfolios | portfolio construction and rolling backtesting |
| `factorlasso` | FactorLasso | sparse factor-model estimation |
| `bbg-fetch` | BloombergFetch | Bloomberg data in pandas DataFrames |
| `stochvolmodels` | StochVolModels | stochastic-volatility pricing and calibration |
| `trendfollowing` | TrendFollowingSystems | closed-form trend-following analytics |
| `privateassets` | PrivateAssets | multi-factor PME for private assets |
| `goal-based-allocation` | GoalBasedAllocation | goal-based allocation under regime-switching jump-diffusions |
| `vanilla-option-pricers` | VanillaOptionPricers | Numba-vectorised BSM and Bachelier pricing |
| `option-chain-analytics` | OptionChainAnalytics | point-in-time option-chain data and queries |

Core dependency edges: `optimalportfolios` consumes `qis` and `factorlasso`;
`trendfollowing` and `privateassets` consume `qis`; `stochvolmodels` consumes
`vanilla-option-pricers`; `option-chain-analytics` consumes `qis` and
`vanilla-option-pricers`. The remaining packages have no core stack dependencies.

Optional edges: PrivateAssets' `factors` extra adds `factorlasso`; StochVolModels'
`research` extra adds `qis` and `option-chain-analytics`; OCA's `bloomberg` and `all`
extras add `bbg-fetch`. Core imports must work without optional dependencies.
OCA never imports StochVolModels or the private SigmaStrats consumer. Exact
maintainer-tool exceptions are recorded in `.github/stack-policy.json`; they do
not authorise adding those dependencies to core or importing them at package root.

## Paper workspace policy (TFS override)

Follow `$oss-quant-stack` A7 for the distinction between manuscripts with a venue
and work in `projects/`, and for the boundary between repository and workspace tests.

- Follow `papers/AGENTS.md` for the six-section layout and publication rules.
  Only existing `tf_systems` source/figure/class exceptions remain approved;
  the reading PDF and SSRN source remain local. Companion workspaces stay ignored.
- Paper-specific working records belong in ignored `papers/<paper_id>/agents/`.
  This overrides the generated shared core's root-only record location for paper
  work; repository-wide records remain in root `agents/`.
- Frozen paper inputs live in `replication/data/reference/`. Preserve their
  bytes. Historical futures and benchmark files are external inputs via `TF_RESOURCE_PATH`.
- Paper-specific tests live in `replication/tests/test_*.py`; existing top-level
  package tests and standalone verification scripts keep their established paths.
- New output, caches and LaTeX builds belong outside the checkout and OneDrive.
  Before Python or checks, configure the runtime using `Enter-AgentRepo.ps1` from
  the shared `ArturSepp/scripts/repo_governance/` directory with this repository's
  `-RepoPath` and the stack `-RepositoriesRoot`. Use the external interpreter above.
- Check the actual index with `.github/scripts/check_paper_policy.py` before
  committing; `--worktree` previews unstaged work. Check both built archives too.

## Repository layout

```
src/trendfollowing/
  analytics/   closed-form formulas for system moments
  processes/   price process models (white noise, AR(1), ARFIMA); local runners beside owners
  systems/     European, American and TSMOM system implementations
  run_local/   source-adjacent development runners; excluded from distributions
  backtests.py, universe.py
resources/     ignored legacy local caches and compatibility documentation; not installed
projects/      untracked working papers and research projects; never staged
papers/        replication code for the paper (importable: papers.*)
tests/         top-level test modules (test_*.py)
examples/      runnable examples; kept at repository root
docs/          Sphinx/MyST documentation source; generated output stays untracked
```

## Commands

```bash
uv sync --locked --group test
uv run --no-sync pytest                                  # as CI runs it
uv run --no-sync pytest tests/test_sharpe.py -v          # one module
uv run --locked --only-group lint ruff check src/trendfollowing/
uv sync --locked --extra docs                            # documentation toolchain
uv run --no-sync python -m sphinx -E -W --keep-going -b html docs docs/_build/html
uv run --no-sync python -m sphinx -E -W -b linkcheck docs docs/_build/linkcheck
```

`[tool.pytest.ini_options] pythonpath = ["."]` puts the repository root on `sys.path`
only so tests can import the non-installed `papers.*` replication modules under a bare
`pytest` invocation. `tests/test_src_layout.py` prevents that exception from masking a
legacy root `trendfollowing/` package. Supported Python is >= 3.11; CI runs Linux 3.11–3.14
plus Windows and macOS 3.12, separate verification, and built-artifact jobs.

## Conventions

- Test files are named `test_*.py` and live in the top-level `tests/` directory. This is a
  deliberate deviation from the in-package `<subpackage>/tests/` layout the rest of the
  stack uses: this is a replication package, and a reviewer who downloads it should find
  the tests without first learning the package structure. Do not "fix" it to match a
  sibling.
- Development runners live in the nearest `run_local/<subject>_run.py` directory, define
  `Locals` and `run_local(local=...)`, and have no `__init__.py`. Never import `run_local`
  from production code or a public `__init__.py`; setuptools and `MANIFEST.in` exclude the
  runners from built distributions. Root `examples/` and development entry points under
  `papers/tf_systems/replication/` use the same dispatcher names; `reproduce_all_figures.py`
  orchestrates the paper cases through `run_local(local=...)`.
- Line length 100 (`ruff`, rules `E`, `F`, `W`). `I` is not selected anywhere in this
  stack: the import convention groups the scientific stack before the project packages,
  which isort reorders.
- Hot numerical paths are `numba`-compiled; keep them array-based and avoid Python-level
  loops or pandas operations inside compiled functions.
- Closed-form analytics and Monte Carlo estimates are cross-checked against each other:
  a new analytical result should come with the Monte Carlo test that verifies it.
- Enums carry system and process type selection.
- Reporting and plotting go through `qis`, which is a declared dependency.

## Constraints — do not do these

- Do not change analytical formulas without the corresponding Monte Carlo verification
  passing. The tests exist precisely to catch algebra errors.
- Keep licensed futures and benchmark inputs outside the repository and distributions.
  Preserve the historical universe definitions. Use synthetic data for examples and tests.
- Do not reimplement performance statistics or plotting — use `qis`.
- Do not commit new backtest output or log files. Existing approved manuscript
  figures and frozen reference inputs are exact exceptions in the paper policy;
  new publication assets need an explicit decision and exact allowlist entry.

<!-- ===== SHARED AGENT CORE (consumer variant) — begin =====
     Generated from SHARED_AGENT_CORE.md in the maintainer's project knowledge. Do not hand-edit
     between these markers — propose the change to the maintainer instead. Variants: builder
     (qis) / consumer / standalone. Last synced 2026-09-13, agent core v1.6 -->

## Domain invariants

Not inferable from any single file, and the source of numerically wrong code that runs clean:

- **No look-ahead, anywhere in a backtest path.** A weight decided at *t* is applied over
  *[t, t+1]*. Estimation is point-in-time: `MeanAdjType.INSAMPLE` subtracts a full-sample mean
  and is therefore forward-looking — correct for a descriptive exhibit, wrong inside a backtest.
- **Return convention is stated, never implied** — `qis.to_returns(..., is_log_returns=...)`.
  Annualisation follows from the frequency; never silently switch convention, frequency, or
  annualisation factor.
- **Sharpe has three explicitly labelled conventions** in `qis`; excess variants need
  `PerfParams.rates_data`. State which one a number uses.
- **`qis.BootstrapType.STATIONARY` wraps circularly from qis 5.1.0.** Any result resampled under
  an earlier version does not reproduce.
- One convention per concept across the stack. If two packages disagree, that is a bug to
  report, not a difference to accommodate.

## Use the stack before you write it

This package consumes `qis` (analytics, backtesting, reporting). Reimplementing a capability it
exports is a defect, not a convenience. Triggers — stop and check the export list before
writing: backtest, rebalance, turnover, drawdown, Sharpe, volatility target, bootstrap,
resample, unsmooth, covariance, correlation, regime, factsheet, tracking error, realised
tracking error, information ratio, benchmark beta, marginal contribution, risk contribution.

- **The hard stop:** a `for` loop over dates accumulating a position, a weight or a P&L is
  `qis.backtest_model_portfolio`. The hand-rolled version gets drift adjustment wrong — `qis`
  holds *units* between rebalancings, not weights.
- **Never hand-roll `d' Σ d`, a beta ratio, or a TE decomposition.** Ex-ante tracking error,
  factor exposures, benchmark beta and marginal TE come from `qis.RiskModel` (a plain
  `{date: covar}` dict constructs a covariance-only model); realised ex-post TE is
  `qis.compute_ewma_realised_tracking_error` (EWMA series), and whole-sample TE/IR scalars are
  `qis.compute_te_ir_errors`.
- **Never invent a symbol.** If a function, class, or keyword argument is not in the export
  list, it does not exist. Check in one line —
  `python -c "import qis; print([n for n in dir(qis) if 'unsmooth' in n.lower()])"`;
  `qis.api.CORE_API` is the documented core and `help(qis.<symbol>)` gives the arguments. Say a
  symbol is missing rather than producing code that calls it.
- **If you genuinely must reimplement**, name the rejected stack symbol and why, in a comment on
  the line above the definition — that turns a silent divergence into a reviewable decision.
- Never introduce `quantstats`, `pyfolio`, `empyrical`, `ffn`, `bt`, or an ad-hoc statistics
  layer.

## Verification loop

- Plan → patch → verify. Name the verification command and its result when proposing a patch.
- A second pass is mandatory where a plausible patch can be numerically wrong and still run
  clean: estimation windows, signal construction, volatility targeting, annualisation, anything
  resampled. Verify against a reference computed a different way — here the closed-form
  analytics and the Monte Carlo tests cross-check each other — and say which.
- Prove a new test fails before trusting that it passes: reintroduce the defect, watch it fail,
  restore.

## Escalation and scope

- Stop and propose before proceeding when a change would exceed roughly five files, alter a
  public signature, or touch a numerical path.
- Never change numerical results, random seeds, or computed values unless the change is the
  request.
- A public-signature change carries a `CHANGELOG.md` entry and a version bump in the same
  change. Removing a keyword argument from a function taking `**kwargs` is a silent break — the
  caller's keyword is swallowed and nothing raises. Treat it as breaking.
- Do not refactor beyond the requested scope. Propose the wider change; do not perform it.

## Concurrent sessions

More than one agent or session may work on this checkout at the same time, so a file can change
between your read of it and your write.

- Re-read a file from disk immediately before editing it. Never write a file from an earlier
  read: a whole-file write from a stale copy silently reverts another session's work.
- Prefer minimal anchored edits over whole-file replacement. If the on-disk content is not what
  you expected, stop and reconcile your change onto the current content rather than overwrite.

## Agent-generated artifacts

All agent-generated roadmaps, execution plans, audits, reports, handoffs, and other working
outputs live under the repository-root `agents/` directory, which is local and ignored by Git.
Never create `ROADMAP_*.md`, `Claude outputs/`, `Codex outputs/`, or similar agent-output
artifacts at the repository root. Name feature roadmaps `agents/ROADMAP_<feature>.md`. An
execution request names the file and stage. A stage is complete when its stated verification
command passes; its out-of-scope list is binding.

<!-- ===== SHARED AGENT CORE — end ===== -->

## Replication contract

`papers/` reproduces the tables and figures of Sepp and Lucic (2026). CI additionally
runs `verify_arfima_variance_scale.py` as a standalone verification job. Any change to
analytics, processes, or system implementations requires re-running the replication
scripts and confirming the published values are unchanged. Report a mismatch; do not
update the paper values to match new output.

## Release checklist

A release touches three version locations. All three must agree, and
`tests/test_version_metadata.py` fails when they do not:

1. `version` in `pyproject.toml`
2. `version` and `date-released` in `CITATION.cff`
3. the `@software` BibTeX entry in `README.md`

For an authorized publication: commit, tag that exact main-reachable commit as
`v<version>`, then build, verify and publish its artifacts. Frequent PyPI updates are
supported. A GitHub Release page is optional and created only when requested; it is not
required for a local build, pip installation or routine package publication. Development
versions on main may be ahead of PyPI. Do not publish or bump a version for unrelated work.

For release-documentation corrections, follow the
[channel maintenance procedure](CONTRIBUTING.md#release-documentation-channels): backport the
applicable documentation changes to `stable` and verify both published quickstarts. Keep the
`stable` branch's package code, dependency and version metadata aligned with its released tag.
