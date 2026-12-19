"""Guard the Read the Docs build commands against failures that CI's docs job cannot see.

Read the Docs builds from ``.readthedocs.yaml``, while ``docs.yml`` builds in its own
environment, so a command that fails only on Read the Docs leaves every CI check green. The
lockfile recipe comes from OptimalPortfolios, where three such failures shipped in turn:

1. A bare ``uv`` was not on the build PATH ("uv: not found").
2. A single quote inside a command ended the ``/bin/sh -c '<command>'`` wrapper that Read the
   Docs puts, unescaped, around each ``build.jobs`` command.
3. ``python -m uv`` resolved to the project virtualenv's interpreter, which Read the Docs puts
   first on PATH once it exists, and that interpreter has no uv ("No module named uv").

The configuration therefore installs uv into its own directory and calls that binary by path,
and it installs the same locked documentation environment as ``docs.yml``.
"""

from pathlib import Path
import shlex
from typing import Optional

import pytest
import yaml


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CI_DOCS_SYNC = "uv sync --locked --extra docs"


def load_config() -> dict:
    """Return the parsed Read the Docs configuration of the checkout."""
    return yaml.safe_load((REPOSITORY_ROOT / ".readthedocs.yaml").read_text(encoding="utf-8"))


def job_commands(config: dict) -> list[tuple[str, str]]:
    """Return ``(job, command)`` for every custom build-job command."""
    return [
        (job, command)
        for job, commands in config["build"]["jobs"].items()
        for command in commands
    ]


def has_single_quote(command: str) -> bool:
    """Whether the command would end Read the Docs' single-quoted shell wrapper early."""
    return "'" in command


def uv_calls(command: str) -> list[str]:
    """Classify each uv call in a command as ``bare``, ``module`` or ``path``.

    ``bare`` is a ``uv`` looked up on PATH, ``module`` is ``<python> -m uv``, whose interpreter
    is looked up on PATH, and ``path`` is a uv executable called by an explicit path.
    """
    tokens = shlex.split(command)
    calls = []
    for index, token in enumerate(tokens):
        if token == "uv":
            calls.append("module" if index and tokens[index - 1] == "-m" else "bare")
        elif token.endswith("/bin/uv"):
            calls.append("path")
    return calls


def uv_target(command: str) -> Optional[str]:
    """Return the ``--target`` directory of a ``pip install`` of uv, if the command is one."""
    tokens = shlex.split(command)
    installs_uv = "pip" in tokens and "install" in tokens and any(
        token.startswith("uv==") for token in tokens
    )
    if installs_uv and "--target" in tokens:
        return tokens[tokens.index("--target") + 1]
    return None


@pytest.fixture
def commands() -> list[tuple[str, str]]:
    """The custom build-job commands; an empty list would make the guards pass vacuously."""
    found = job_commands(load_config())
    assert found, "no build.jobs commands in .readthedocs.yaml"
    return found


def test_no_command_contains_a_single_quote(commands) -> None:
    """Every build-job command survives Read the Docs' unescaped ``sh -c '...'`` wrapper."""
    assert [pair for pair in commands if has_single_quote(pair[1])] == []


def test_uv_is_called_only_by_its_installed_path(commands) -> None:
    """No uv call depends on PATH, and every call uses the directory pip installed uv into."""
    targets = {target for _, command in commands if (target := uv_target(command))}
    assert len(targets) == 1, f"expected one pip --target install of uv, found {targets}"
    binary = f"{targets.pop()}/bin/uv"
    calls = [(job, command) for job, command in commands if uv_calls(command)]
    assert calls, "no uv call found; the guard would pass vacuously"
    for job, command in calls:
        assert set(uv_calls(command)) == {"path"}, (job, command)
        assert binary in shlex.split(command), (job, command)


def test_read_the_docs_installs_the_locked_ci_docs_environment(commands) -> None:
    """Read the Docs syncs the same lockfile and extra as docs.yml, on the declared Python."""
    config = load_config()
    assert "python" not in config, "a python.install block would bypass the lockfile"
    assert config["sphinx"]["fail_on_warning"] is True
    assert CI_DOCS_SYNC in (REPOSITORY_ROOT / ".github/workflows/docs.yml").read_text(
        encoding="utf-8"
    )
    sync_args = CI_DOCS_SYNC.split()[1:]
    installs = [shlex.split(command) for job, command in commands if job == "install"]
    assert len(installs) == 1
    position = installs[0].index("sync")
    assert installs[0][position:position + len(sync_args)] == sync_args
    assert any(token.startswith("UV_PROJECT_ENVIRONMENT=") for token in installs[0])
    python = config["build"]["tools"]["python"]
    venvs = [shlex.split(command) for _, command in commands if "venv" in shlex.split(command)]
    assert len(venvs) == 1
    assert venvs[0][venvs[0].index("--python") + 1] == python


def test_pdf_workflow_builds_the_handbook_strictly_from_the_locked_environment() -> None:
    """The TeX Live job proves the PDF that Read the Docs would build, before it is offered.

    Sphinx's xelatex output loads the FreeSerif font and runs latexmk with xindy, so those
    packages must be installed beside TeX Live's xelatex.
    """
    workflow = yaml.safe_load(
        (REPOSITORY_ROOT / ".github/workflows/docs-pdf.yml").read_text(encoding="utf-8")
    )
    runs = [step.get("run", "") for step in workflow["jobs"]["pdf"]["steps"]]
    script = "\n".join(runs)
    assert CI_DOCS_SYNC in runs
    for package in ("texlive-xetex", "latexmk", "xindy", "fonts-freefont-otf"):
        assert package in shlex.split(script.replace("&&", " ")), package
    builds = [shlex.split(run) for run in runs if "latexpdf" in run]
    assert len(builds) == 1
    build = builds[0]
    assert build[build.index("-M") + 1:build.index("-M") + 3] == ["latexpdf", "docs"]
    assert {"-E", "-W", "--keep-going"} <= set(build)


@pytest.mark.parametrize(
    "command, quoted, calls",
    [
        # Failed with "uv: not found".
        ('uv venv "$READTHEDOCS_VIRTUALENV_PATH"', False, ["bare"]),
        # Failed with a shell syntax error.
        ("python -m uv venv --python \"$(python -c 'import sys; print(sys.executable)')\" "
         '"$READTHEDOCS_VIRTUALENV_PATH"', True, ["module"]),
        # Failed with "No module named uv".
        ('UV_PROJECT_ENVIRONMENT="$READTHEDOCS_VIRTUALENV_PATH" python -m uv sync --locked',
         False, ["module"]),
        # The corrected forms.
        ('"$READTHEDOCS_VIRTUALENV_PATH.uv/bin/uv" venv --python 3.12 '
         '"$READTHEDOCS_VIRTUALENV_PATH"', False, ["path"]),
        ('UV_PROJECT_ENVIRONMENT="$READTHEDOCS_VIRTUALENV_PATH" '
         '"$READTHEDOCS_VIRTUALENV_PATH.uv/bin/uv" sync --locked --extra docs', False, ["path"]),
    ],
)
def test_guards_reject_the_commands_that_failed(command, quoted, calls) -> None:
    """The guards flag the three historical failures and pass their corrected forms."""
    assert has_single_quote(command) is quoted
    assert uv_calls(command) == calls


def test_uv_target_reads_the_install_directory() -> None:
    """The pip install of uv names the directory whose ``bin/uv`` every call must use."""
    command = 'python -m pip install --target "$READTHEDOCS_VIRTUALENV_PATH.uv" uv==0.12.13'
    assert uv_target(command) == "$READTHEDOCS_VIRTUALENV_PATH.uv"
    assert uv_target("python -m pip install uv==0.12.13") is None
