from __future__ import annotations

import datetime as dt
import subprocess
from pathlib import Path

import pytest

from conjecture_lab import cli, collab, manifest, review, scaffold

TODAY = dt.date(2026, 12, 13)
BOARD = """# Working from more than one account

## Claims board

| Problem | Status | Claimed by | Branch | Since |
| --- | --- | --- | --- | --- |
{rows}
## Hand-off notes
"""


def with_problems(repo: Path, *slugs: str) -> list[manifest.Problem]:
    for slug in slugs:
        scaffold.new_problem(repo, slug, slug.title(), today=dt.date(2026, 12, 12))
    return manifest.load(repo)


def write_board(repo: Path, *rows: str) -> Path:
    path = repo / collab.COLLAB
    path.write_text(BOARD.format(rows="".join(r + "\n" for r in rows)))
    return path


def test_board_round_trip(repo: Path) -> None:
    write_board(repo, "| alpha | open | free | | |", "| beta | partial | B | fm/b-beta | 2026-12-13 |")
    rows = collab.load(repo)
    assert rows == [
        collab.Row("alpha", "open"),
        collab.Row("beta", "partial", "B", "fm/b-beta", "2026-12-13"),
    ]
    text = (repo / collab.COLLAB).read_text()
    assert collab.render_board(text, rows) == text


def test_no_collab_file_is_fine(repo: Path) -> None:
    problems = with_problems(repo, "alpha")
    assert collab.check_board(repo, problems) == []
    assert collab.sync_board(repo, problems) is False


def test_check_board_catches_drift(repo: Path) -> None:
    problems = with_problems(repo, "alpha", "beta")
    write_board(
        repo,
        "| alpha | partial | free | | |",
        "| ghost | open | free | | |",
        "| ghost | open | A | | |",
    )
    errors = collab.check_board(repo, problems)
    assert any("alpha shows status 'partial'" in e for e in errors)
    assert any("beta is missing" in e for e in errors)
    assert any("ghost has more than one row" in e for e in errors)
    assert any("lists ghost, which is not in status.toml" in e for e in errors)
    assert any("claimed by A without a branch" in e for e in errors)


def test_free_row_must_be_empty(repo: Path) -> None:
    problems = with_problems(repo, "alpha")
    write_board(repo, "| alpha | open | free | fm/x | |")
    assert any("free but still names" in e for e in collab.check_board(repo, problems))


def test_sync_adds_new_problems_and_keeps_claims(repo: Path) -> None:
    problems = with_problems(repo, "alpha", "beta")
    write_board(repo, "| alpha | partial | A | fm/a-alpha | 2026-12-12 |")
    assert collab.sync_board(repo, problems) is True
    assert collab.load(repo) == [
        collab.Row("alpha", "open", "A", "fm/a-alpha", "2026-12-12"),
        collab.Row("beta", "open"),
    ]
    assert collab.check_board(repo, problems) == []


def test_claim_and_release(repo: Path) -> None:
    with_problems(repo, "alpha")
    write_board(repo, "| alpha | open | free | | |")
    collab.set_claim(repo, "alpha", "A", "fm/a-alpha", TODAY)
    assert collab.load(repo) == [collab.Row("alpha", "open", "A", "fm/a-alpha", "2026-12-13")]
    with pytest.raises(collab.CollabError, match="already claimed by A"):
        collab.set_claim(repo, "alpha", "B", "fm/b-alpha", TODAY)
    with pytest.raises(collab.CollabError, match="not on the claims board"):
        collab.set_claim(repo, "nope", "B", "fm/b", TODAY)
    collab.release(repo, "alpha")
    assert collab.load(repo) == [collab.Row("alpha", "open")]


def test_check_command_reports_board(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    with_problems(repo, "alpha")
    write_board(repo)
    monkeypatch.chdir(repo)
    assert cli.main(["status", "--write"]) == 0
    assert [r.problem for r in collab.load(repo)] == ["alpha"]


# Overlaps across branches ---------------------------------------------------------------


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=cwd, check=True, capture_output=True, text=True,
    ).stdout.strip()


@pytest.fixture
def shared(tmp_path_factory: pytest.TempPathFactory, repo: Path) -> tuple[Path, Path]:
    """A bare 'origin' holding main, and a checkout pushing to it standing in for one account."""
    with_problems(repo, "alpha", "beta")
    write_board(repo, "| alpha | open | free | | |", "| beta | open | free | | |")
    origin = tmp_path_factory.mktemp("remote") / "origin.git"
    git(origin.parent, "init", "-q", "--bare", "-b", "main", str(origin))
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "init")
    git(repo, "remote", "add", "origin", str(origin))
    git(repo, "push", "-q", "origin", "main")
    return origin, repo


def push_branch(repo: Path, branch: str, claim: tuple[str, str] | None, touch: str | None) -> None:
    git(repo, "checkout", "-q", "-b", branch, "main")
    if claim:
        collab.set_claim(repo, claim[0], claim[1], branch, TODAY)
    if touch:
        (repo / "problems" / touch / "notes.txt").write_text(branch)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", branch)
    git(repo, "push", "-q", "origin", branch)
    git(repo, "checkout", "-q", "main")


def test_no_overlap_when_claimed(shared: tuple[Path, Path]) -> None:
    _, repo = shared
    push_branch(repo, "fm/a-alpha", ("alpha", "A"), "alpha")
    push_branch(repo, "fm/b-beta", ("beta", "B"), "beta")
    assert collab.overlaps(repo) == []


def test_overlap_double_claim_and_unclaimed_change(shared: tuple[Path, Path]) -> None:
    _, repo = shared
    push_branch(repo, "fm/a-alpha", ("alpha", "A"), "alpha")
    push_branch(repo, "fm/b-alpha", ("alpha", "B"), "alpha")
    push_branch(repo, "fm/b-beta", None, "beta")
    warnings = collab.overlaps(repo)
    assert "alpha: claimed on more than one branch: fm/a-alpha, fm/b-alpha" in warnings
    assert "alpha: changed on more than one branch: fm/a-alpha, fm/b-alpha" in warnings
    assert "beta: changed on fm/b-beta without a claim" in warnings


def test_merged_branches_are_ignored(shared: tuple[Path, Path]) -> None:
    _, repo = shared
    push_branch(repo, "fm/b-beta", None, "beta")
    git(repo, "merge", "-q", "fm/b-beta")
    git(repo, "push", "-q", "origin", "main")
    assert collab.overlaps(repo) == []


# Review packet ---------------------------------------------------------------------------


def test_review_prep(shared: tuple[Path, Path]) -> None:
    _, repo = shared
    [alpha, _] = manifest.load(repo)
    with pytest.raises(review.ReviewError, match="no claim"):
        review.prep(repo, alpha, "proved", TODAY)
    with pytest.raises(review.ReviewError, match="not 'partial'"):
        review.prep(repo, alpha, "partial", TODAY)
    claimed = manifest.Problem(**{**alpha.__dict__, "claim": 'every "n" works'})
    packet = review.prep(repo, claimed, "proved", TODAY)
    commit = git(repo, "rev-parse", "HEAD")
    assert f'commit = "{commit}"' in packet
    assert 'claim = "every \\"n\\" works"' in packet
    assert "reviews/alpha/proved.toml" in packet
    (repo / "dirty.txt").write_text("x")
    with pytest.raises(review.ReviewError, match="uncommitted"):
        review.prep(repo, claimed, "proved", TODAY)
