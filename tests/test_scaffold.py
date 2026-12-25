from __future__ import annotations

import datetime as dt
from pathlib import Path

import pytest

from conjecture_lab import cli, manifest, records, scaffold

TODAY = dt.date(2026, 12, 3)


def test_new_problem_renders_templates(repo: Path) -> None:
    created = scaffold.new_problem(repo, "erdos_demo", "Erdős demo", field="math", today=TODAY)
    folder = repo / "problems" / "erdos_demo"
    assert sorted(p.name for p in created) == [
        "RESULT.md",
        "STATEMENT.md",
        "search.py",
        "status.toml",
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
    [problem] = manifest.load(repo)
    assert (problem.slug, problem.title, problem.status) == ("fresh", "Fresh", "open")
    assert problem.lean_module == "ConjectureLab.Problems.Fresh"
    assert problem.challenge == "ConjectureLab/Challenges/Fresh.lean"
    assert problem.challenge_sha256 == ""
    assert records.check_problem(repo, problem) == []
    assert records.check_layout(repo, [problem]) == []


def test_new_problem_with_lean_creates_challenge_and_module(repo: Path) -> None:
    created = scaffold.new_problem(repo, "two_part_name", "T", with_lean=True, today=TODAY)
    module = repo / "ConjectureLab" / "Problems" / "TwoPartName.lean"
    challenge = repo / "ConjectureLab" / "Challenges" / "TwoPartName.lean"
    assert module in created and challenge in created
    assert "namespace ConjectureLab.Problems.TwoPartName" in module.read_text()
    assert "public import ConjectureLab.Challenges.TwoPartName" in module.read_text()
    assert "theorem claim : Claim" in module.read_text()
    assert "def Claim : Prop := sorry" in challenge.read_text()


def test_new_problem_without_lean_leaves_lean_empty(repo: Path) -> None:
    scaffold.new_problem(repo, "plain", "Plain", today=TODAY)
    [problem] = manifest.load(repo)
    assert problem.lean_module == "" and problem.challenge == ""
    assert not (repo / "ConjectureLab").exists()


@pytest.mark.parametrize("slug", ["Bad", "has-dash", "1st", ""])
def test_new_problem_rejects_bad_slugs(repo: Path, slug: str) -> None:
    with pytest.raises(scaffold.ScaffoldError, match="slug must match"):
        scaffold.new_problem(repo, slug, "T")


def test_new_problem_refuses_to_overwrite(repo: Path) -> None:
    scaffold.new_problem(repo, "taken", "T", today=TODAY)
    with pytest.raises(scaffold.ScaffoldError, match="already exists"):
        scaffold.new_problem(repo, "taken", "T")


def test_freeze_pins_the_challenge_once(repo: Path) -> None:
    scaffold.new_problem(repo, "fresh", "Fresh", with_lean=True, today=TODAY)
    challenge = repo / "ConjectureLab" / "Challenges" / "Fresh.lean"
    with pytest.raises(scaffold.ScaffoldError, match="still has `sorry`"):
        scaffold.freeze(repo, "fresh")
    challenge.write_text(challenge.read_text().replace(":= sorry", ":= 1 + 1 = 2"))
    digest = scaffold.freeze(repo, "fresh")
    [problem] = manifest.load(repo)
    assert problem.challenge_sha256 == digest == manifest.sha256_file(challenge)
    with pytest.raises(scaffold.ScaffoldError, match="already frozen"):
        scaffold.freeze(repo, "fresh")


def test_cli_new_then_check(repo: Path, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.chdir(repo)
    source = ["--source", "arXiv:2412.14933v2", "--statement", "Conjecture 3.10", "--no-fetch"]
    with pytest.raises(SystemExit):
        cli.main(["new", "cli_demo", "--title", "CLI demo"])
    assert "--source, --statement" in capsys.readouterr().err
    assert cli.main(["new", "cli_demo", "--title", "CLI demo", *source]) == 0
    assert "- **Source:** arXiv:2412.14933, Conjecture 3.10. <" in (repo / "problems/cli_demo/STATEMENT.md").read_text()
    assert "problems/cli_demo/RESULT.md" in capsys.readouterr().out
    assert cli.main(["check"]) == 1  # the README table does not list the new problem yet
    assert "status table is out of date" in capsys.readouterr().err
    assert cli.main(["status", "--write"]) == 0
    capsys.readouterr()
    assert cli.main(["check"]) == 0
    assert "checked 1 problem(s), 0 settled: ok" in capsys.readouterr().out
    assert cli.main(["new", "cli_demo", "--title", "again", *source]) == 1


def test_cli_check_fails_on_unreviewed_claim(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    scaffold.new_problem(repo, "claim", "Claim", today=TODAY)
    status = repo / "status.toml"
    status.write_text(status.read_text().replace('status = "open"', 'status = "proved"'))
    monkeypatch.chdir(repo)
    assert cli.main(["check"]) == 1
    err = capsys.readouterr().err
    assert "needs a review receipt" in err
    assert "needs `claim`" in err
