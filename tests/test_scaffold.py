from __future__ import annotations

import datetime as dt
from pathlib import Path

import pytest

from conjecture_lab import cli, records, scaffold

TODAY = dt.date(2026, 12, 3)


def test_new_problem_renders_templates(repo: Path) -> None:
    created = scaffold.new_problem(repo, "erdos_demo", "Erdős demo", field="math", today=TODAY)
    folder = repo / "problems" / "erdos_demo"
    assert sorted(p.name for p in created) == [
        "RESULT.md",
        "STATEMENT.md",
        "search.py",
        "test_problem.py",
        "verify.py",
    ]
    statement = (folder / "STATEMENT.md").read_text()
    assert statement.startswith("# Erdős demo\n")
    assert "**Added:** 2026-12-03" in statement
    for path in created:
        assert "{{" not in path.read_text(), path.name
    assert "from problems.erdos_demo import search, verify" in (folder / "test_problem.py").read_text()


def test_new_problem_is_a_valid_open_record(repo: Path) -> None:
    scaffold.new_problem(repo, "fresh", "Fresh", with_lean=True, today=TODAY)
    problem = records.load_problem(repo / "problems" / "fresh")
    assert problem.status == "open"
    assert problem.lean_module == "ConjectureLab.Problems.Fresh"
    assert records.check_problem(repo, problem) == []


def test_new_problem_with_lean_creates_module(repo: Path) -> None:
    created = scaffold.new_problem(repo, "two_part_name", "T", with_lean=True, today=TODAY)
    lean_file = repo / "ConjectureLab" / "Problems" / "TwoPartName.lean"
    assert lean_file in created
    text = lean_file.read_text()
    assert "namespace ConjectureLab.Problems.TwoPartName" in text
    assert "Problem record: `problems/two_part_name/`." in text


def test_new_problem_without_lean_leaves_module_empty(repo: Path) -> None:
    scaffold.new_problem(repo, "plain", "Plain", today=TODAY)
    assert records.load_problem(repo / "problems" / "plain").lean_module == ""
    assert not (repo / "ConjectureLab").exists()


@pytest.mark.parametrize("slug", ["Bad", "has-dash", "1st", ""])
def test_new_problem_rejects_bad_slugs(repo: Path, slug: str) -> None:
    with pytest.raises(scaffold.ScaffoldError, match="slug must match"):
        scaffold.new_problem(repo, slug, "T")


def test_new_problem_refuses_to_overwrite(repo: Path) -> None:
    scaffold.new_problem(repo, "taken", "T", today=TODAY)
    with pytest.raises(scaffold.ScaffoldError, match="already exists"):
        scaffold.new_problem(repo, "taken", "T")


def test_cli_new_then_check(repo: Path, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.chdir(repo)
    assert cli.main(["new", "cli_demo", "--title", "CLI demo"]) == 0
    assert "problems/cli_demo/RESULT.md" in capsys.readouterr().out
    assert cli.main(["check"]) == 0
    assert "checked 1 problem(s), 0 settled: ok" in capsys.readouterr().out
    assert cli.main(["new", "cli_demo", "--title", "again"]) == 1


def test_cli_check_fails_on_unreviewed_claim(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    scaffold.new_problem(repo, "claim", "Claim", today=TODAY)
    result = repo / "problems" / "claim" / "RESULT.md"
    result.write_text(result.read_text().replace('status = "open"', 'status = "proved"'))
    monkeypatch.chdir(repo)
    assert cli.main(["check"]) == 1
    assert "needs reviewed_by" in capsys.readouterr().err
