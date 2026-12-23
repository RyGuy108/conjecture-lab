from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from conjecture_lab import claims, manifest, paper, records
from conjecture_lab.claims import Claim

REPO = Path(__file__).resolve().parents[1]
LOWER = Claim(
    id="w_lower", quantity="W_c(k)", parameters={"k": 3}, kind="lower", value="9", method="witness",
    check="ci", verify="verify.py", novelty="none", previous_best="> 7", previous_best_source="x",
)  # fmt: skip


@pytest.fixture
def demo(tmp_path, monkeypatch):
    """One problem whose claims are the list returned, with a verify script that can be timed."""
    folder = tmp_path / "problems" / "demo"
    folder.mkdir(parents=True)
    (tmp_path / "papers").mkdir()
    (folder / "verify.py").write_text("print('fine')\n")
    problem = replace(manifest.load(REPO)[0], slug="demo", path=folder, verify=("verify.py",))
    entries = [LOWER]
    monkeypatch.setattr(claims, "load", lambda p: entries)
    return tmp_path, [problem], entries


def test_the_repository_file_is_current() -> None:
    assert (REPO / paper.STYLE).is_file()
    assert paper.check(REPO, manifest.load(REPO)) == []


def test_a_claim_becomes_macros(demo) -> None:
    root, problems, _ = demo
    text = paper.render(root, problems)
    assert r"\claim@def{demo/w_lower}{9}{W\_c(3) $\ge$ 9}" in text
    assert "{$>$ 7}" in text and r"re-checked by \texttt{verify.py} in CI on every pull request" in text
    assert "claim@new@demo" not in text


def test_a_changed_claim_makes_the_file_out_of_date(demo) -> None:
    root, problems, entries = demo
    assert "missing" in paper.check(root, problems)[0]
    assert paper.write(root, problems) and not paper.write(root, problems)
    assert paper.check(root, problems) == []
    entries[0] = replace(LOWER, value="10")
    assert "out of date" in paper.check(root, problems)[0]


def test_only_a_reviewed_claim_may_be_called_new(demo) -> None:
    root, problems, entries = demo
    entries[0] = replace(LOWER, novelty="candidate")
    assert "claim@new@demo" not in paper.render(root, problems)
    entries[0] = replace(LOWER, novelty="new-reviewed")
    assert "claim@new@demo/w_lower" in paper.render(root, problems)


def test_an_exact_value_carries_the_caveats_of_its_bounds() -> None:
    upper = replace(LOWER, id="w_upper", kind="upper", method="lrat", rests_on="a symmetry argument")
    exact = replace(LOWER, id="w", kind="exact", method="lrat", verify="", parts=("w_lower", "w_upper"))
    assert "no script checks" not in paper.how_checked(LOWER, [])
    assert "no script checks" in paper.how_checked(exact, [LOWER, upper])


def test_every_way_of_checking_has_words() -> None:
    for method in claims.METHODS:
        for check in claims.CHECK_RANK:
            if method != "lrat" and check in ("ci-scheduled", "ci-own-checker"):
                continue  # the claim file may not say this
            words = paper.how_checked(replace(LOWER, method=method, check=check), [])
            assert ("in CI" in words) == check.startswith("ci") or method in ("written-proof", "lean"), words


def test_times_are_logged_and_go_stale_with_the_script(demo) -> None:
    root, problems, _ = demo
    assert paper.time_checks(root, problems, lambda script: records._run(root, script)) == []
    run = json.loads((root / paper.RUNS).read_text())["demo/verify.py"]
    assert run["seconds"] == 0 and f"Python {sys.version_info[0]}." in run["machine"]
    paper.write(root, problems)
    assert r"\claim@timed{demo/w_lower}{under 1\,s}" in (root / paper.STYLE).read_text()
    assert paper.check(root, problems) == []
    (problems[0].path / "verify.py").write_text("print('changed')\n")
    assert "changed since it was timed" in paper.check(root, problems)[0]


def test_a_failing_script_is_not_timed(demo) -> None:
    root, problems, _ = demo
    (problems[0].path / "verify.py").write_text("raise SystemExit(1)\n")
    errors = paper.time_checks(root, problems, lambda script: records._run(root, script))
    assert "exited 1" in errors[0] and json.loads((root / paper.RUNS).read_text()) == {}
