"""Repository-level guards for the U3a documentation foundation."""

from html.parser import HTMLParser
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tomllib
from types import SimpleNamespace

import pytest
import yaml
from packaging.requirements import Requirement

from tools.check_deployed_docs import parse_html


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
DOCS_ROOT = REPOSITORY_ROOT / "docs"
CANONICAL_DOCS_URL = "https://trendfollowingsystems.readthedocs.io/en/latest/"


def test_sphinx_configuration_uses_canonical_url_and_myst(monkeypatch) -> None:
    monkeypatch.delenv("READTHEDOCS_CANONICAL_URL", raising=False)
    config = runpy.run_path(str(DOCS_ROOT / "conf.py"))

    assert config["root_doc"] == "index"
    assert config["source_suffix"] == {".md": "markdown"}
    assert config["extensions"] == [
        "myst_parser",
        "sphinx_sitemap",
        "sphinx.ext.autodoc",
        "trendfollowing_callouts",
    ]
    assert config["myst_enable_extensions"] == ["dollarmath"]
    assert config["nitpicky"] is True
    assert config["html_baseurl"] == CANONICAL_DOCS_URL
    assert config["html_extra_path"] == ["robots.txt"]
    assert config["sitemap_url_scheme"] == "{link}"
    assert config["myst_html_meta"]["google-site-verification"]


@pytest.mark.parametrize(
    ("service_url", "canonical_url"),
    [
        # Stable and main may differ; preserve each channel canonical URL.
        (
            "https://trendfollowingsystems.readthedocs.io/en/stable/",
            "https://trendfollowingsystems.readthedocs.io/en/stable/",
        ),
        (
            "https://trendfollowingsystems.readthedocs.io/en/1.3.0/",
            "https://trendfollowingsystems.readthedocs.io/en/1.3.0/",
        ),
    ],
)
def test_sphinx_configuration_uses_readthedocs_canonical_override(
    monkeypatch, service_url, canonical_url
) -> None:
    monkeypatch.setenv("READTHEDOCS_CANONICAL_URL", service_url)
    config = runpy.run_path(str(DOCS_ROOT / "conf.py"))
    context = {"pageurl": f"{canonical_url}index.html"}

    config["_use_root_canonical"](
        SimpleNamespace(config=SimpleNamespace(html_baseurl=config["html_baseurl"])),
        "index",
        "page.html",
        context,
        None,
    )

    assert config["html_baseurl"] == canonical_url
    assert context["pageurl"] == canonical_url


def test_built_pages_carry_short_titles_one_description_and_a_page_sitemap(
    monkeypatch, tmp_path
) -> None:
    """Build two pages with the site's templates, metadata and sitemap settings.

    Furo would otherwise end every title with the full ``html_title``, a site-wide description
    would sit beside each page's own, the sitemap would list the noindex search page, and the
    sidebar would have no navigation landmark for the deployed audit or for screen readers.
    """
    for module in ("sphinx", "furo", "myst_parser", "sphinx_sitemap"):
        pytest.importorskip(module)
    monkeypatch.delenv("READTHEDOCS_CANONICAL_URL", raising=False)
    config = runpy.run_path(str(DOCS_ROOT / "conf.py"))
    settings = {
        key: config[key]
        for key in (
            "project",
            "html_title",
            "html_baseurl",
            "myst_html_meta",
            "sitemap_url_scheme",
            "sitemap_excludes",
        )
        if key in config
    }
    source = tmp_path / "source"
    source.mkdir()
    (source / "conf.py").write_text(
        "extensions = ['myst_parser', 'sphinx_sitemap']\n"
        "html_theme = 'furo'\n"
        f"templates_path = [{str(DOCS_ROOT / '_templates')!r}]\n"
        + "".join(f"{key} = {value!r}\n" for key, value in settings.items()),
        encoding="utf-8",
    )
    descriptions = {"index": "The landing page.", "method": "The European system page."}
    (source / "index.md").write_text(
        f"---\nmyst:\n  html_meta:\n    description: {descriptions['index']}\n---\n\n"
        "# Home\n\n```{toctree}\nmethod\n```\n",
        encoding="utf-8",
    )
    (source / "method.md").write_text(
        f"---\nmyst:\n  html_meta:\n    description: {descriptions['method']}\n---\n\n"
        "# The European system\n\nA method.\n",
        encoding="utf-8",
    )
    output = tmp_path / "html"
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-q", "-b", "html", str(source), str(output)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stdout + result.stderr

    class Head(HTMLParser):
        """Collect the description tags of a page head."""

        def __init__(self) -> None:
            super().__init__()
            self.descriptions = []

        def handle_starttag(self, tag, attrs) -> None:
            attrs = dict(attrs)
            if tag == "meta" and attrs.get("name") == "description":
                self.descriptions.append(attrs["content"])

    for name, title in (
        ("index", settings["html_title"]),
        ("method", f"The European system - {settings['project']}"),
    ):
        page = (output / f"{name}.html").read_text(encoding="utf-8")
        head = page.split("</head>")[0]
        assert re.findall(r"<title>(.*?)</title>", head) == [title]
        parser = Head()
        parser.feed(head)
        assert parser.descriptions == [descriptions[name]]
        # The same parser that audits the published site must find the sidebar landmark.
        assert parse_html(page).has_navigation, name
        assert '<nav class="sidebar-tree" aria-label="Main navigation">' in page, name
    sitemap = (output / "sitemap.xml").read_text(encoding="utf-8")
    assert sorted(re.findall(r"<loc>(.*?)</loc>", sitemap)) == [
        f"{CANONICAL_DOCS_URL}index.html",
        f"{CANONICAL_DOCS_URL}method.html",
    ]


def test_landing_page_routes_every_required_destination() -> None:
    landing_page = (DOCS_ROOT / "index.md").read_text(encoding="utf-8")
    required_routes = (
        "quickstart",
        "choosing_a_backtesting_tool",
        "workflows",
        "api",
        "paper",
        "CHANGELOG.md",
        "github.com/ArturSepp/TrendFollowingSystems",
        "github.com/ArturSepp/TrendFollowingSystems/issues",
        "CITATION.cff",
        "pypi.org/project/trendfollowing/",
        "github.com/ArturSepp/QuantInvestStrats",
    )

    for route in required_routes:
        assert route in landing_page


def test_package_choice_guide_has_dated_neutral_source_contract() -> None:
    guide = (DOCS_ROOT / "choosing_a_backtesting_tool.md").read_text(encoding="utf-8")

    required_content = (
        "2026-08-17",
        "## Overlap and different design goals",
        "## Capability matrix",
        "## Workflow-based decision guide",
        "## Where `trendfollowing` is specialized",
        "## Where broader tools are a better fit",
        "## Methodology, versions, sources, and limitations",
        "pysystemtrade 1.8.2",
        "vectorbt 1.1.0",
        "Backtesting.py 0.6.6",
        "Not identified",
        "No universal winner",
        "https://github.com/pst-group/pysystemtrade",
        "https://github.com/polakowo/vectorbt",
        "https://github.com/kernc/backtesting.py",
        "Apache 2.0 with Commons Clause",
        "AGPL-3.0",
    )

    for entry in required_content:
        assert entry in guide


def test_docs_extra_and_ignored_build_output_are_declared() -> None:
    pyproject = (REPOSITORY_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    gitignore = (REPOSITORY_ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()

    docs = tomllib.loads(pyproject)["project"]["optional-dependencies"]["docs"]
    tools = {req.name: req for req in map(Requirement, docs)}
    assert {"docutils", "sphinx", "myst-parser", "sphinx-sitemap", "furo"} <= tools.keys()
    assert "0.22.4" not in tools["docutils"].specifier
    for req in tools.values():
        assert req.marker is not None
        assert not req.marker.evaluate({"python_version": "3.12"})
        assert req.marker.evaluate({"python_version": "3.13"})
    assert "docs/_build/" in gitignore


def test_public_entry_points_use_the_canonical_docs_url() -> None:
    pyproject = (REPOSITORY_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    readme = (REPOSITORY_ROOT / "README.md").read_text(encoding="utf-8")

    assert f'Documentation = "{CANONICAL_DOCS_URL}"' in pyproject
    assert f"]({CANONICAL_DOCS_URL})" in readme


def test_robots_file_allows_crawling_and_names_the_canonical_sitemap() -> None:
    robots = (DOCS_ROOT / "robots.txt").read_text(encoding="utf-8")

    assert "User-agent: *" in robots
    assert "Allow: /" in robots
    assert f"Sitemap: {CANONICAL_DOCS_URL}sitemap.xml" in robots


def test_pages_workflow_builds_checks_and_deploys_documentation() -> None:
    workflow = (REPOSITORY_ROOT / ".github" / "workflows" / "docs.yml").read_text(encoding="utf-8")

    profile = json.loads((REPOSITORY_ROOT / ".github/oss-checks.json").read_text())
    assert [
        "-m",
        "sphinx",
        "-E",
        "-W",
        "--keep-going",
        "-b",
        "html",
        "docs",
        "{output}/html",
    ] in profile["docs"]
    required_contract = (
        "uv sync --locked --extra docs",
        "python .github/oss_checks.py docs --working-tree",
        "python -m sphinx -E -W -b linkcheck docs docs/_build/linkcheck",
        "pages: read",
        "pages: write",
        "id-token: write",
        "name: github-pages",
    )

    for entry in required_contract:
        assert entry in workflow


@pytest.mark.parametrize(
    ("job", "action"),
    [
        ("docs", "actions/configure-pages"),
        ("docs", "actions/upload-pages-artifact"),
        ("deploy", "actions/deploy-pages"),
    ],
)
def test_pages_action_pinned_to_full_commit(job: str, action: str) -> None:
    """Dependabot can change the commit while the action and job stay fixed."""
    path = REPOSITORY_ROOT / ".github" / "workflows" / "docs.yml"
    steps = yaml.safe_load(path.read_text(encoding="utf-8"))["jobs"][job]["steps"]
    uses = [step["uses"] for step in steps if "uses" in step]
    matches = [ref for ref in uses if ref.partition("@")[0] == action]
    assert matches, f"Missing {action} in {job}"
    for ref in matches:
        assert re.fullmatch(r"[0-9a-fA-F]{40}", ref.partition("@")[2]), ref
