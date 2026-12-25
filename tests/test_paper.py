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


def test_no_single_previous_value_prints_the_source_not_none(demo) -> None:
    root, problems, entries = demo
    entries[0] = replace(LOWER, previous_best="", previous_best_source="Jackson 1993 already claimed |S| cases")
    text = paper.render(root, problems)
    assert text.count(r"Jackson 1993 already claimed \textbar{}S\textbar{} cases") == 3  # previous, source, row
    assert "none found" not in text


def test_an_exact_value_is_checked_as_its_bounds_are() -> None:
    upper = replace(LOWER, id="w_upper", kind="upper", method="lrat", check="ci-scheduled", rests_on="symmetry")
    for method, check in (("lean", "ci"), ("exhaustive", "ci-scheduled"), ("lrat", "ci")):
        exact = replace(LOWER, id="w", kind="exact", method=method, check=check, verify="", parts=("w_lower", "w_upper"))
        words = paper.how_checked(exact, [LOWER, upper, exact])
        assert words.startswith(r"lower bound re-checked by \texttt{verify.py} in CI on every pull request; upper bound SAT proof")
        assert "weekly" in words and "no script checks" in words and "Lean" not in words


def test_every_way_of_checking_has_words() -> None:
    for method in claims.METHODS:
        for check in claims.CHECK_RANK:
            if method != "lrat" and check in ("ci-scheduled", "ci-own-checker"):
                continue  # only an exact value built from two bounds may say this
            words = paper.how_checked(replace(LOWER, method=method, check=check), [])
            assert ("in CI" in words) == check.startswith("ci") or method in ("written-proof", "lean"), words


def test_times_are_logged_and_go_stale_with_the_script_or_the_record(demo) -> None:
    root, problems, entries = demo
    folder = problems[0].path
    entries[0] = replace(LOWER, record="result.json")
    (folder / "result.json").write_text("{}")

    def timed() -> dict:
        assert paper.time_checks(root, problems, lambda script: records._run(root, script)) == []
        paper.write(root, problems)
        assert paper.check(root, problems) == []
        return json.loads((root / paper.RUNS).read_text())["demo/verify.py"]

    run = timed()
    assert run["seconds"] == 0 and f"Python {sys.version_info[0]}." in run["machine"]
    assert r"\claim@timed{demo/w_lower}{under 1\,s}" in (root / paper.STYLE).read_text()
    (folder / "verify.py").write_text("print('changed')\n")
    assert "changed since it was timed" in paper.check(root, problems)[0]
    timed()
    (folder / "result.json").write_text('{"n": 8}')
    assert "changed since it was timed" in paper.check(root, problems)[0]
    (folder / "verify.py").unlink()
    assert "cannot be read" in paper.check(root, problems)[0]


def test_a_sat_claim_gets_no_time_unless_its_script_checks_the_proof(demo) -> None:
    root, problems, entries = demo
    assert paper.time_checks(root, problems, lambda script: records._run(root, script)) == []
    for check, wanted in (("ci", False), ("ci-scheduled", False), ("ci-own-checker", True)):
        entries[0] = replace(LOWER, method="lrat", check=check)
        assert (r"\claim@timed{demo/w_lower}" in paper.render(root, problems)) == wanted


@pytest.mark.parametrize("seconds", [-5, True, None, "\\bad", 1.5])
def test_a_log_that_was_not_measured_is_refused(demo, seconds) -> None:
    root, problems, _ = demo
    paper.write(root, problems)
    (root / paper.RUNS).write_text(json.dumps({"demo/verify.py": {"seconds": seconds, "machine": "x"}}))
    assert "is not a log" in paper.check(root, problems)[0]
    (root / paper.RUNS).write_text("[]")
    assert "is not a log" in paper.check(root, problems)[0]


def test_a_script_that_fails_loses_its_time(demo) -> None:
    root, problems, _ = demo
    assert paper.time_checks(root, problems, lambda script: records._run(root, script)) == []
    (problems[0].path / "verify.py").write_text("raise SystemExit(1)\n")
    errors = paper.time_checks(root, problems, lambda script: records._run(root, script))
    assert "exited 1" in errors[0] and json.loads((root / paper.RUNS).read_text()) == {}


def test_a_paper_that_lags_the_claims_fails(demo) -> None:
    root, problems, entries = demo
    folder = root / "papers" / "one"
    folder.mkdir()
    tex = folder / "main.tex"

    def found(line: str) -> list[str]:
        tex.write_text("first line\n" + line + "\n")
        paper.write(root, problems)
        return paper.check(root, problems)

    assert found(r"$W(3)\ge \claimvalue{demo/w_lower}$, so $K_8$ % claim: demo/w_lower = 9") == []
    assert "papers/one/main.tex:2 says demo has no claim file" in found("$W(3)\\ge 9$ % by hand: demo has no claim file")[0]
    assert found("$V(3)\\ge 9$ % by hand: other_problem has no claim file") == []
    assert "names the claim demo/gone" in found(r"\claimtext{demo/gone}")[0]
    assert "has text after its `claim:` comment" in found("$K_8$. % claim: demo/w_lower = 9 And so on.")[0]
    assert "tied to the claim demo/gone" in found("% claim: demo/gone = 9")[0]
    for unread in ("claim: demo/w_lower=8", "Claim: demo/w_lower = 8", "claim:  demo/w_lower = 8", "claim: w_lower = 8",
                   "claim: Demo/w_lower = 8", "claim: demo-x/w_lower = 8", "claim : demo/w_lower = 8"):  # fmt: skip
        assert "`claim:` comment that cannot be compared" in found(f"$K_7$ % {unread}")[0], unread
    assert found('% The comment "claim: <problem>/<claim id> = <value>" ties a number to a claim.') == []
    assert found(r"$50\%$ of the claim: all of it") == []
    (folder / "parts").mkdir()
    (folder / "parts" / "more.tex").write_text("$K_7$ % claim: demo/w_lower = 8\n")
    assert "papers/one/parts/more.tex:1 was written for demo/w_lower = 8, which is now 9" in found("fine")[0]
    (folder / "parts" / "more.tex").unlink()
    assert found(r"\newcommand{\x}[1]{\claimvalue{demo/#1}}") == []
    entries[0] = replace(LOWER, value="10")
    assert "written for demo/w_lower = 9, which is now 10" in found("$K_8$ % claim: demo/w_lower = 9")[0]
