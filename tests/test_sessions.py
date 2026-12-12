from __future__ import annotations

import datetime as dt
from pathlib import Path

import pytest

from conjecture_lab import cli, manifest, records, scaffold

TODAY = dt.date(2026, 12, 12)
SCREENED = (
    "# Demo\n\n## Literature check\n\nSearched OEIS and arXiv on 2026-12-12; nothing found.\n\n"
    "## Target screen\n\n- **Why this target:** an obscure variant.\n\n## Plan\n\nx\n"
)
FILLED = {
    "Question": "Does every n <= 50 admit a coloring?",
    "Hypotheses": "two colors, x = y allowed",
    "Why it matters": "rules out small counterexamples",
    "First experiment": "SAT search for n = 1..50",
    "Falsified if": "some n <= 50 is UNSAT",
    "Stop when": "all 50 instances return, or 45 minutes",
    "Changed since earlier attempts": "first attempt",
}


def new_problem(repo: Path, statement: str | None = SCREENED) -> manifest.Problem:
    scaffold.new_problem(repo, "demo", "Demo", today=TODAY)
    [problem] = manifest.load(repo)
    if statement is not None:
        (problem.path / "STATEMENT.md").write_text(statement)
    return problem


def fill(path: Path, **overrides: str) -> None:
    text = path.read_text()
    lines = []
    for line in text.splitlines():
        for field, value in {**FILLED, **overrides}.items():
            prefix = f"- **{field}:**"
            if line.startswith(prefix):
                line = f"{prefix} {value}"
        lines.append(line)
    path.write_text("\n".join(lines) + "\n")


def test_session_refuses_before_the_literature_check_and_screen(repo: Path) -> None:
    new_problem(repo, statement=None)  # the template, with both placeholders
    with pytest.raises(scaffold.ScaffoldError, match="Literature check and Target screen"):
        scaffold.new_session(repo, "demo", "small-cases", today=TODAY)


def test_session_is_dated_and_rendered(repo: Path) -> None:
    problem = new_problem(repo)
    path = scaffold.new_session(repo, "demo", "small-cases", today=TODAY)
    assert path == problem.path / "sessions" / "2026-12-12-small-cases.md"
    text = path.read_text()
    assert "{{" not in text
    assert text.startswith("# Session: small-cases (2026-12-12)")
    with pytest.raises(scaffold.ScaffoldError, match="already exists"):
        scaffold.new_session(repo, "demo", "small-cases", today=TODAY)


@pytest.mark.parametrize("topic", ["Small", "small_cases", "-x", ""])
def test_session_topic_is_kebab_case(repo: Path, topic: str) -> None:
    new_problem(repo)
    with pytest.raises(scaffold.ScaffoldError, match="topic must match"):
        scaffold.new_session(repo, "demo", topic, today=TODAY)


def test_session_needs_a_known_problem(repo: Path) -> None:
    with pytest.raises(scaffold.ScaffoldError, match="no problem 'ghost'"):
        scaffold.new_session(repo, "ghost", "x", today=TODAY)


def test_unfilled_contract_fails_the_check(repo: Path) -> None:
    problem = new_problem(repo)
    scaffold.new_session(repo, "demo", "small-cases", today=TODAY)
    errors = records.check_problem(repo, problem)
    assert len(errors) == len(records.SESSION_FIELDS)
    assert all("fill in `" in e for e in errors)


def test_filled_contract_passes(repo: Path) -> None:
    problem = new_problem(repo)
    fill(scaffold.new_session(repo, "demo", "small-cases", today=TODAY))
    assert records.check_problem(repo, problem) == []


def test_one_missing_field_is_named(repo: Path) -> None:
    problem = new_problem(repo)
    fill(scaffold.new_session(repo, "demo", "small-cases", today=TODAY), **{"Stop when": ""})
    assert records.check_problem(repo, problem) == [
        "demo: sessions/2026-12-12-small-cases.md: fill in `Stop when` in the Contract before starting"
    ]


def test_session_names_and_sections_are_checked(repo: Path) -> None:
    problem = new_problem(repo)
    folder = problem.path / "sessions"
    folder.mkdir()
    (folder / "notes.md").write_text("# notes\n")
    errors = records.check_problem(repo, problem)
    assert "demo: sessions/notes.md: name must be YYYY-MM-DD-<topic>.md" in errors
    assert "demo: sessions/notes.md: missing the Contract section" in errors


def test_sessions_without_a_screen_fail(repo: Path) -> None:
    problem = new_problem(repo)
    fill(scaffold.new_session(repo, "demo", "small-cases", today=TODAY))
    (problem.path / "STATEMENT.md").write_text(SCREENED.replace("## Target screen", "## Notes"))
    assert records.check_problem(repo, problem) == [
        "demo: has sessions but no filled-in Target screen"
    ]


def test_cli_session(repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    new_problem(repo)
    monkeypatch.chdir(repo)
    assert cli.main(["session", "demo", "first-try"]) == 0
    printed = capsys.readouterr().out.strip()
    assert printed.startswith("problems/demo/sessions/") and printed.endswith("-first-try.md")
    assert cli.main(["session", "demo", "Bad Topic"]) == 1
