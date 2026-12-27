"""The rendered project: files, settings and answers the base layer promises."""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml
from copier.errors import CopierAnswersInterrupt, UserMessageError


def settings(project: Path) -> dict:
    return json.loads((project / ".claude" / "settings.json").read_text())


def test_claude_md_imports_agents_md_rather_than_being_a_symlink(render):
    project = render()
    claude = project / "CLAUDE.md"
    assert not claude.is_symlink()
    assert claude.read_text() == "@AGENTS.md\n"
    assert "# AGENTS.md" in (project / "AGENTS.md").read_text()


def test_agents_md_carries_the_project_and_the_owner(render):
    text = (render() / "AGENTS.md").read_text()
    assert "Turns a course into something" in text
    # The whole line, not a substring: CodeQL rightly reads `"https://…" in text` as URL sanitisation.
    assert text.splitlines().count("Live: https://courselens.example.dev") == 1
    assert "@sunkanmi-olawuwo" in text
    assert "TODO" not in text


def test_settings_turn_off_agent_attribution_and_bypass_mode(render):
    data = settings(render())
    assert data["attribution"] == {"commit": "", "pr": "", "sessionUrl": False}
    assert data["permissions"]["disableBypassPermissionsMode"] == "disable"
    deny = data["permissions"]["deny"]
    assert "Read(./**/.env)" in deny and "Read(./**/.env.production)" in deny
    # .env.example is what AGENTS.md tells agents to read, and an allow rule can't override a deny.
    assert not any(rule.startswith("Read(./.env.*)") for rule in deny)


def hook_entries(data: dict) -> list[tuple[str, dict]]:
    return [(event, h) for event, groups in data["hooks"].items() for g in groups for h in g["hooks"]]


def test_every_hook_runs_in_exec_form_and_its_script_exists(render):
    # Exec form passes the path as one argument, so a project path with spaces still works
    # (https://code.claude.com/docs/en/hooks.md, "Exec form and shell form").
    project = render()
    entries = hook_entries(settings(project))
    assert len(entries) == 3
    for _, hook in entries:
        assert hook["command"] == "python3"
        (script,) = hook["args"]
        path = project / script.replace("${CLAUDE_PROJECT_DIR}/", "")
        assert path.is_file(), script
        assert os.access(path, os.X_OK), f"{script} is not executable"


def test_guard_hooks_fail_closed_and_the_stop_hook_fails_open(render):
    entries = hook_entries(settings(render()))
    on_failure = {hook["args"][0].rsplit("/", 1)[-1]: hook.get("onFailure") for _, hook in entries}
    assert on_failure == {"guard-bash.py": "block", "guard-files.py": "block", "stop-checks.py": None}


def test_the_retired_agent_kit_is_neither_offered_nor_emitted(render):
    # The agent_kit option was retired (#46): its plugin repository no longer exists, and agent-workflows
    # (Superpowers) provides the agents. No question, no plugin entry, no mention anywhere in the project.
    questions = yaml.safe_load((Path(__file__).resolve().parents[1] / "copier.yml").read_text())
    assert "agent_kit" not in questions
    project = render(github_org="acme")
    data = settings(project)
    assert "enabledPlugins" not in data and "extraKnownMarketplaces" not in data
    for path in project.rglob("*"):
        if path.is_file() and ".git" not in path.parts:
            text = path.read_text(errors="ignore")
            assert not re.search(r"agent[-_]kit|deep-reviewer", text, re.IGNORECASE), path


def test_an_old_agent_kit_answer_is_ignored(render):
    # Existing projects still carry `agent_kit` in .copier-answers.base.yml; passing it must not break a render.
    project = render(agent_kit=True)
    assert "enabledPlugins" not in settings(project)
    assert "agent_kit" not in yaml.safe_load((project / ".copier-answers.base.yml").read_text())


def test_path_scoped_rules_have_paths_frontmatter(render):
    rules = sorted((render() / ".claude" / "rules").glob("*.md"))
    assert {r.name for r in rules} >= {"github-workflows.md", "decisions.md", "claude-config.md"}
    for rule in rules:
        front = rule.read_text().split("---")[1]
        assert yaml.safe_load(front)["paths"], rule.name


def test_answers_file_records_the_template_version_for_updates(render):
    answers = yaml.safe_load((render() / ".copier-answers.base.yml").read_text())
    assert answers["_commit"]
    assert answers["project_slug"] == "course-lens"
    assert answers["stacks"] == ["fastapi", "nextjs"]


def test_makefile_exposes_the_documented_targets(render):
    makefile = (render() / "Makefile").read_text()
    for target in ("help", "install", "check", "check-quick", "check-fast", "template-status"):
        assert f"\n{target}:" in makefile, target
    assert "-include mk/*.mk" in makefile


def test_gitignore_keeps_secrets_and_local_settings_out(render):
    ignored = (render() / ".gitignore").read_text().splitlines()
    for entry in (".env", "!.env.example", ".claude/settings.local.json", "*.rej"):
        assert entry in ignored


@pytest.mark.parametrize("slug", ["Course Lens", "1course", "course_lens"])
def test_invalid_slugs_are_refused(render, slug):
    with pytest.raises((ValueError, UserMessageError, CopierAnswersInterrupt)):
        render(project_slug=slug)


def test_file_guard_also_covers_reads(render):
    matchers = [g["matcher"] for g in settings(render())["hooks"]["PreToolUse"]]
    assert "Edit|Write|NotebookEdit|Read|Grep" in matchers


def test_make_check_skips_the_commit_to_main_guard(render):
    # Fallback review on PR 1: no-commit-to-branch fails on main, so make check failed in CI on main.
    makefile = (render() / "Makefile").read_text()
    assert "SKIP=no-commit-to-branch pre-commit run --all-files" in makefile


# Layers that ship a compose file, in the order the root file includes them. Compose has no
# optional include, so listing a file no layer creates breaks every `docker compose` command.
LAYER_COMPOSE_FILES = {"fastapi": "backend/compose.yaml", "nextjs": "frontend/compose.yaml"}


@pytest.mark.parametrize("stacks", [["fastapi", "nextjs"], ["fastapi"], ["nextjs"]])
def test_root_compose_includes_only_files_a_layer_ships(render, stacks):
    project = render(stacks=stacks)
    compose = yaml.safe_load((project / "compose.yaml").read_text())
    expected = [file for stack, file in LAYER_COMPOSE_FILES.items() if stack in stacks]
    assert compose == {"name": "course-lens", "include": expected}
    assert "compose.yaml" in (project / ".github/template-owned/base.txt").read_text()


def test_no_root_compose_without_a_stack(render):
    project = render(stacks=[])
    assert not (project / "compose.yaml").exists()
    assert "compose.yaml" not in (project / ".github/template-owned/base.txt").read_text()


def test_the_removed_dotnet_stack_is_not_offered(render):
    # Owner decision, 12 Nov 2026: the .NET layers were deleted; FastAPI is the only backend for now.
    copier_yml = yaml.safe_load((Path(__file__).resolve().parents[1] / "copier.yml").read_text())
    assert "dotnet" not in copier_yml["stacks"]["choices"].values()
    with pytest.raises((ValueError, UserMessageError, CopierAnswersInterrupt)):
        render(stacks=["dotnet"])


@pytest.mark.parametrize("stacks", [["fastapi", "nextjs"], ["fastapi"], ["nextjs"], []])
def test_no_rendered_file_mentions_the_removed_dotnet_stack(render, stacks):
    project = render(stacks=stacks)
    stale = re.compile(r"house-template-dotnet|dotnet|csharp|nuget|global\.json|microsoft-learn", re.IGNORECASE)
    hits = [str(p.relative_to(project)) for p in project.rglob("*")
            if p.is_file() and ".git" not in p.parts and stale.search(p.read_text(errors="ignore"))]
    assert not hits, hits


def mcp_servers(project):
    return json.loads((project / ".mcp.json").read_text())["mcpServers"]


def test_nextjs_projects_get_the_devtools_mcp_server_pinned_and_quiet(render):
    project = render(stacks=["fastapi", "nextjs"])
    assert set(mcp_servers(project)) == {"next-devtools", "context7"}
    devtools = mcp_servers(project)["next-devtools"]
    assert devtools["command"] == "npx"
    package = devtools["args"][-1]
    assert re.fullmatch(r"next-devtools-mcp@\d+\.\d+\.\d+", package), "pin an exact version"
    assert devtools["env"] == {"NEXT_TELEMETRY_DISABLED": "1"}
    assert ".mcp.json" in (project / ".github/template-owned/base.txt").read_text()


@pytest.mark.parametrize("stacks", [["fastapi"], [], ["nextjs"], ["fastapi", "nextjs"]])
def test_every_project_gets_the_context7_mcp_server(render, stacks):
    # Context7's remote server (https://github.com/upstash/context7): an API key is optional, so none is committed.
    project = render(stacks=stacks)
    assert mcp_servers(project)["context7"] == {"type": "http", "url": "https://mcp.context7.com/mcp"}
    if "nextjs" not in stacks:
        assert set(mcp_servers(project)) == {"context7"}
    assert ".mcp.json" in (project / ".github/template-owned/base.txt").read_text().split()



def test_agents_md_points_to_agent_workflows_and_carries_the_code_review_rules(render):
    # The process lives in agent-workflows; hosted @codex review reads "## Code Review Rules".
    text = (render() / "AGENTS.md").read_text()
    assert "(https://github.com/olaheavy-dev/agent-workflows)" in text
    headings = [line for line in text.splitlines() if line.startswith("## ")]
    assert headings.count("## Code Review Rules") == 1
    assert "## When reviewing" not in headings and "## Planning" not in headings
    assert "docs/planning/status.md" in text and "docs/superpowers/plans/" in text


def test_status_file_is_rendered_and_left_to_the_project_on_update(render):
    project = render()
    assert (project / "docs/planning/status.md").read_text().startswith("# Status\n")
    copier_yml = yaml.safe_load((Path(__file__).resolve().parents[1] / "copier.yml").read_text())
    assert "docs/planning/status.md" in copier_yml["_skip_if_exists"]
    assert "docs/planning/status.md" not in (project / ".github/template-owned/base.txt").read_text()


def test_gitignore_keeps_superpowers_ledgers_out(render):
    assert ".superpowers/" in (render() / ".gitignore").read_text().splitlines()


def uv_groups(project: Path) -> dict:
    updates = yaml.safe_load((project / ".github" / "dependabot.yml").read_text())["updates"]
    [uv] = [entry for entry in updates if entry["package-ecosystem"] == "uv"]
    return uv["groups"]


def test_agent_framework_updates_get_their_own_dependabot_group(render):
    # Dependabot puts a dependency in the first group it matches, so this group must come first
    # (olaheavy-dev/layover#76).
    groups = uv_groups(render(stacks=["fastapi"]))
    assert list(groups)[0] == "maf-packages"
    assert groups["maf-packages"] == {"patterns": ["agent-framework*", "msgspec"]}


def test_gitignore_keeps_a_pnpm_store_in_the_repository_out(render):
    # In a sandbox pnpm can put its package store in the repository root (olaheavy-dev/layover#143).
    assert ".pnpm-store/" in (render() / ".gitignore").read_text().splitlines()


# A stand-in for a stack layer: one quick check and one test, each printing its name.
FAKE_LAYER = """
FAST_CHECKS += fake-lint
FAST_TESTS += fake-test
fake-lint:
\t@echo ran-lint
fake-test:
\t@echo ran-test
"""


NO_TESTS = "check-fast: no tests ran (no layer lists any in FAST_TESTS)"


def make_with_layer(project: Path, target: str, *flags: str, layer: str = FAKE_LAYER) -> list[str]:
    (project / "mk").mkdir(exist_ok=True)
    (project / "mk" / "fake.mk").write_text(layer)
    result = subprocess.run(["make", "--no-print-directory", *flags, target], cwd=project,
                            capture_output=True, text=True, check=True)
    return result.stdout.split("\n")[:-1]


def test_check_quick_runs_the_quick_checks_and_no_tests(render):
    assert make_with_layer(render(), "check-quick") == ["ran-lint", "check-quick: ok"]


@pytest.mark.parametrize("flags", [(), ("-j4",)], ids=["serial", "parallel"])
def test_check_fast_runs_the_quick_checks_and_then_the_tests(render, flags):
    assert make_with_layer(render(), "check-fast", *flags) == [
        "ran-lint", "check-quick: ok", "ran-test", "check-fast: ok"]


def test_a_base_only_project_still_passes_check_fast(render):
    result = subprocess.run(["make", "--no-print-directory", "check-fast"], cwd=render(stacks=[]),
                            capture_output=True, text=True, check=True)
    assert result.stdout.split("\n")[:-1] == ["check-quick: ok", NO_TESTS, "check-fast: ok"]


def test_the_stop_hook_message_names_the_target_it_runs(render):
    [group] = settings(render())["hooks"]["Stop"]
    assert group["hooks"][0]["statusMessage"] == "Running make check-quick on the changes"


def test_the_documented_commands_say_a_fresh_worktree_needs_make_install(render):
    # A new clone or git worktree has none of the dependencies (olaheavy-dev/layover#345).
    project = render()
    commands = (project / "AGENTS.md").read_text().split("## Commands", 1)[1]
    assert "A fresh clone or git worktree needs `make install` first" in commands
    assert "new clone or git worktree needs `make install` first" in (project / "README.md").read_text()


def test_check_fast_says_when_a_layer_lists_no_tests(render):
    # A layer published before FAST_TESTS existed: a pass must not read as "the tests passed".
    lint_only = FAKE_LAYER.replace("FAST_TESTS += fake-test\n", "")
    assert make_with_layer(render(), "check-fast", layer=lint_only) == [
        "ran-lint", "check-quick: ok", NO_TESTS, "check-fast: ok"]


def test_the_docs_say_check_fast_runs_the_tests_layers_list(render):
    project = render()
    agents = (project / "AGENTS.md").read_text()
    assert agents.count("the tests each stack layer lists in `FAST_TESTS`") == 2
    hooks = (project / ".pre-commit-config.yaml").read_text()
    assert hooks.count("the tests each stack layer lists in FAST_TESTS") == 2
    help_text = subprocess.run(["make", "help"], cwd=project, capture_output=True, text=True, check=True).stdout
    assert "the tests each stack layer lists in FAST_TESTS" in help_text


def test_the_makefile_says_what_notparallel_does_on_older_make(render):
    assert "Before GNU Make 4.4, .NOTPARALLEL with a target turns -j off for every target." in (
        render() / "Makefile").read_text()
