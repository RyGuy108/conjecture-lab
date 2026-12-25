from __future__ import annotations

import dataclasses
import datetime as dt
import subprocess
from pathlib import Path

import pytest

from conjecture_lab import manifest, receipts, records
from conjecture_lab.manifest import Problem

RECEIPT = "reviews/demo/proved.toml"


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=root, check=True, capture_output=True, text=True
    ).stdout.strip()


@pytest.fixture
def reviewed(repo: Path) -> tuple[Path, Problem, str]:
    """A proved problem committed to git; returns (root, problem, reviewed commit)."""
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "t@example.com")
    git(repo, "config", "user.name", "t")
    path = repo / "problems" / "demo"
    path.mkdir()
    (path / "STATEMENT.md").write_text("# Demo\n")
    (path / "RESULT.md").write_text("# Result\n")
    (path / "verify.py").write_text("print('ok')\n")
    problem = Problem(
        slug="demo", path=path, title="Demo", status="proved", claim="it holds",
        verify=("verify.py",), review=RECEIPT,
    )
    manifest.write(repo, [problem])
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "work")
    return repo, problem, git(repo, "rev-parse", "HEAD")


def write_receipt(root: Path, commit: str, **overrides: object) -> None:
    fields: dict[str, object] = {
        "problem": "demo",
        "status": "proved",
        "claim": "it holds",
        "commit": commit,
        "author": "work agent",
        "author_model": "model-a",
        "reviewer": "review agent",
        "reviewer_model": "model-b",
        "date": dt.date(2026, 12, 12),
        "verdict": "approve",
        "checks_rerun": ["make check"],
        "statement_matches": True,
        **overrides,
    }
    lines = []
    for key, value in fields.items():
        if value is None:
            continue
        if isinstance(value, bool):
            lines.append(f"{key} = {'true' if value else 'false'}")
        elif isinstance(value, dt.date):
            lines.append(f"{key} = {value.isoformat()}")
        elif isinstance(value, list):
            lines.append(f"{key} = [" + ", ".join(f'"{v}"' for v in value) + "]")
        else:
            lines.append(f'{key} = "{value}"')
    target = root / RECEIPT
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n")


def test_receipt_for_the_reviewed_commit_holds(reviewed) -> None:
    root, problem, commit = reviewed
    write_receipt(root, commit)
    # The receipt itself and RESULT.md's Review section may be added after the review.
    (problem.path / "RESULT.md").write_text("# Result\n\n## Review\n\nApproved.\n")
    assert receipts.check_receipt(root, problem) == []


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"reviewer_model": "Model A"}, "is the author's model"),
        ({"reviewer": "Work Agent"}, "the reviewer must not be the author"),
        ({"status": "disproved"}, "approves status 'disproved'"),
        ({"claim": "something broader"}, "approves a different claim"),
        ({"verdict": "request changes"}, "not 'approve'"),
        ({"statement_matches": False}, "did not confirm"),
        ({"problem": "other"}, "is for problem 'other'"),
        ({"date": dt.date.today() + dt.timedelta(days=2)}, "dated in the future"),
        ({"commit": "abc123"}, "full 40-character commit hash"),
        ({"commit": "0" * 40}, "is not in this checkout"),
        ({"reviewer_model": None}, "missing `reviewer_model`"),
        ({"extra": "x"}, "unknown keys: extra"),
        ({"author_model": "author model unknown (pre-account work)"}, "the author's model is unknown"),
        ({"author_model": "model_unknown"}, "the author's model is unknown"),
        ({"author_model": "Not recorded"}, "the author's model is unknown"),
    ],
)
def test_receipt_rejections(reviewed, overrides: dict, message: str) -> None:
    root, problem, commit = reviewed
    write_receipt(root, overrides.pop("commit", commit), **overrides)
    errors = receipts.check_receipt(root, problem)
    assert any(message in e for e in errors), errors


def test_a_person_may_review_work_from_any_model(reviewed) -> None:
    root, problem, commit = reviewed
    write_receipt(root, commit, author_model="human", reviewer_model="human", reviewer="Ryan")
    assert receipts.check_receipt(root, problem) == []


def test_only_a_person_may_sign_when_the_author_model_is_unknown(reviewed) -> None:
    root, problem, commit = reviewed
    write_receipt(root, commit, author_model="unknown", reviewer_model="human", reviewer="Ryan")
    assert receipts.check_receipt(root, problem) == []


def test_receipt_no_longer_covers_changed_work(reviewed) -> None:
    root, problem, commit = reviewed
    write_receipt(root, commit)
    (problem.path / "verify.py").write_text("print('changed')\n")
    [error] = receipts.check_receipt(root, problem)
    assert "changed since the reviewed commit" in error and "problems/demo/verify.py" in error
    git(root, "commit", "-qam", "change after review")
    [error] = receipts.check_receipt(root, problem)
    assert "problems/demo/verify.py" in error


def test_new_untracked_files_also_void_the_receipt(reviewed) -> None:
    root, problem, commit = reviewed
    write_receipt(root, commit)
    (problem.path / "extra.json").write_text("{}")
    [error] = receipts.check_receipt(root, problem)
    assert "problems/demo/extra.json" in error


def test_reviewed_commit_must_be_an_ancestor(reviewed) -> None:
    root, problem, commit = reviewed
    git(root, "checkout", "-q", "--orphan", "elsewhere")
    git(root, "commit", "-qm", "unrelated")
    write_receipt(root, commit)
    [error] = receipts.check_receipt(root, problem)
    assert "is not an ancestor of HEAD" in error


def test_receipt_pins_the_challenge(reviewed) -> None:
    root, problem, commit = reviewed
    problem = dataclasses.replace(problem, challenge="ConjectureLab/Challenges/Demo.lean", challenge_sha256="a" * 64)
    write_receipt(root, commit, challenge_sha256="b" * 64)
    errors = receipts.check_receipt(root, problem)
    assert any("pins a different challenge_sha256" in e for e in errors)


def test_settled_problem_needs_a_receipt(reviewed) -> None:
    root, problem, _ = reviewed
    assert records.check_receipts(root, [problem]) == [
        f"demo: review receipt {RECEIPT} does not exist"
    ]
    unreviewed = dataclasses.replace(problem, review="")
    assert records.check_receipts(root, [unreviewed]) == [
        "demo: status proved needs a review receipt (`review` in status.toml)"
    ]
