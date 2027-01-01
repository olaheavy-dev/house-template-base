"""The folders the stack layers go in: backend_dir and frontend_dir (default backend and frontend).

A project with more than one backend puts them elsewhere, for example apps/orders and apps/web.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from conftest import ROOT

CUSTOM = {"backend_dir": "apps/orders", "frontend_dir": "apps/web"}


def text_files(project: Path) -> dict[str, str]:
    return {str(path.relative_to(project)): path.read_text("utf-8")
            for path in sorted(project.rglob("*")) if path.is_file()}


def package_json_file(project: Path) -> str:
    ci = yaml.safe_load((project / ".github/workflows/ci.yml").read_text())
    steps = [step for job in ci["jobs"].values() for step in job["steps"]]
    return next(step["with"]["package_json_file"] for step in steps if step["name"] == "Install pnpm")


def stack_folders(project: Path) -> dict[str, str]:
    updates = yaml.safe_load((project / ".github/dependabot.yml").read_text())["updates"]
    return {u["package-ecosystem"]: u["directory"] for u in updates
            if u["package-ecosystem"] in {"uv", "npm"}}


def test_every_file_points_at_the_chosen_folders(render):
    project = render(**CUSTOM)

    compose = yaml.safe_load((project / "compose.yaml").read_text())
    assert compose["include"] == ["apps/orders/compose.yaml", "apps/web/compose.yaml"]
    assert stack_folders(project) == {"uv": "/apps/orders", "npm": "/apps/web"}
    assert package_json_file(project) == "apps/web/package.json"


def test_no_file_names_the_default_folders_when_others_are_chosen(render):
    left = [name for name, text in text_files(render(**CUSTOM)).items()
            if re.search(r"(?<![\w./-])/?(backend|frontend)/", text)]
    assert left == []


def test_the_answers_are_recorded_for_the_layers_to_read(render):
    answers = yaml.safe_load((render(**CUSTOM) / ".copier-answers.base.yml").read_text())
    assert {key: answers[key] for key in CUSTOM} == CUSTOM


@pytest.mark.parametrize("stacks", [["fastapi"], ["nextjs"], []])
def test_a_folder_is_asked_only_for_a_stack_the_project_has(render, stacks):
    answers = yaml.safe_load((render(stacks=stacks) / ".copier-answers.base.yml").read_text())
    assert ("backend_dir" in answers) == ("fastapi" in stacks)
    assert ("frontend_dir" in answers) == ("nextjs" in stacks)


BAD_NAMES = [
    "", "/apps/x", "apps/x/", "apps//x", "..", "../x", "apps/../x", "./x", "Apps/x", "apps/my app",
    ".github", "apps/.x", "docs", "docs/x", "tools", "mk", "mk/x", "backend/x", "frontend/x",
    "apps/x\n", "license", "makefile", "node_modules", "apps/node_modules/x",
]


def ignored_folders() -> list[str]:
    """Every folder the generated .gitignore ignores and the naming rule would otherwise accept."""
    lines = (ROOT / "template/.gitignore").read_text().splitlines()
    return [line.strip("/") for line in lines if re.fullmatch(r"/?[a-z0-9][a-z0-9_-]*/", line)]


@pytest.mark.parametrize("question", ["backend_dir", "frontend_dir"])
def test_a_folder_git_would_ignore_is_refused(render, question):
    assert ignored_folders()
    for folder in ignored_folders():
        for name in (folder, f"apps/{folder}", f"{folder}/x"):
            with pytest.raises(ValueError, match=question):
                render(**{question: name})


@pytest.mark.parametrize("question", ["backend_dir", "frontend_dir"])
@pytest.mark.parametrize("name", BAD_NAMES)
def test_an_unusable_folder_is_refused(render, question, name):
    with pytest.raises(ValueError, match=question):
        render(**{question: name})


@pytest.mark.parametrize(("backend", "frontend"), [
    ("apps/web", "apps/web"),  # the same folder
    ("apps", "apps/web"),  # one inside the other
    ("apps/web/api", "apps/web"),
    ("frontend", "web"),  # the other layer's default name
    ("api", "backend"),
])
def test_folders_that_overlap_or_swap_names_are_refused(render, backend, frontend):
    with pytest.raises(ValueError, match="_dir"):
        render(backend_dir=backend, frontend_dir=frontend)


@pytest.mark.parametrize(("backend", "frontend"), [
    ("apps/api", "apps/api-web"),  # a shared start is not a shared folder
    ("services/orders_v2", "web"),
])
def test_separate_folders_are_accepted(render, backend, frontend):
    compose = yaml.safe_load((render(backend_dir=backend, frontend_dir=frontend)
                              / "compose.yaml").read_text())
    assert compose["include"] == [f"{backend}/compose.yaml", f"{frontend}/compose.yaml"]
