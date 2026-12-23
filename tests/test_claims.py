from __future__ import annotations

import datetime as dt
import json
import subprocess
from pathlib import Path

import pytest

from conjecture_lab import claims, manifest, records
from conjecture_lab.cli import main
from conjecture_lab.manifest import Problem

TODAY = dt.date.today()
STATEMENT = "# Demo\n\n## Literature check\n\nKnown.\n\n## Target screen\n\nPractice.\n\n## Plan\n\nx\n"
# Accepts a record whose colouring is as long as it says.
VERIFY = """\
import json, sys
from pathlib import Path
path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("result.json")
data = json.loads(path.read_text())
sys.exit(0 if len(data["word"]) == data["n"] and data["k"] == 3 else 1)
"""
CARELESS = "import sys\nsys.exit(0)\n"
RECORD = {"n": 8, "k": 3, "word": "01100110"}
BASE = {
    "id": "w_lower",
    "statement": "W(3) >= 9",
    "quantity": "W(k)",
    "parameters": {"k": 3},
    "kind": "lower",
    "value": "9",
    "method": "witness",
    "check": "ci",
    "verify": "verify.py",
    "record": "result.json",
    "bind": {"value": {"at": "/n", "plus": 1}, "k": "/k"},
    "novelty": "none",
    "previous_best": "9",
    "previous_best_source": "Someone 1970 (opened 2026-12-23)",
}


def toml(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{k} = {toml(v)}" for k, v in value.items()) + " }"
    if isinstance(value, list):
        return "[" + ", ".join(map(toml, value)) + "]"
    if isinstance(value, (int, dt.date)):
        return str(value)
    return json.dumps(value)


def table(name: str, entry: dict) -> str:
    return f"[[{name}]]\n" + "".join(f"{k} = {toml(v)}\n" for k, v in entry.items())


def entry(**changes: object) -> dict:
    return {k: v for k, v in {**BASE, **changes}.items() if v is not None}


def make(root: Path, *entries: dict, verify: str = VERIFY, novelty: str = "", **fields) -> Problem:
    path = root / "problems" / "demo"
    path.mkdir(parents=True, exist_ok=True)
    (path / "STATEMENT.md").write_text(STATEMENT)
    (path / "RESULT.md").write_text("# Result\n")
    (path / "verify.py").write_text(verify)
    (path / "result.json").write_text(json.dumps(RECORD))
    if entries:
        (path / "claims.toml").write_text("\n".join(table("claim", e) for e in entries))
    if novelty:
        (path / "novelty.toml").write_text(novelty)
    fields = {"title": "Demo", "status": "partial", "claim": "W(3) >= 9", "verify": ("verify.py",), **fields}
    problem = Problem(slug="demo", path=path, **fields)
    manifest.write(root, [problem])
    return manifest.load(root)[0]


def errors(root: Path, *entries: dict, **kwargs) -> str:
    problem = make(root, *entries, **kwargs)
    return "\n".join(records.check_problem(root, problem))


def run(root: Path, problem: Problem) -> list[str]:
    return claims.probe(root, problem, lambda script, path: records._run(root, script, path))


# claims.toml ------------------------------------------------------------------------------


def test_a_claim_that_matches_its_record_passes(repo: Path) -> None:
    assert errors(repo, entry()) == ""


def test_a_claim_file_or_the_pending_mark_is_required_once_something_is_claimed(repo: Path) -> None:
    assert "needs claims.toml" in errors(repo)
    assert errors(repo, claims="pending") == ""
    assert errors(repo, status="open", claim="") == ""
    assert "may only be 'pending'" in errors(repo, claims="later")
    assert "drop claims = 'pending'" in errors(repo, entry(), claims="pending")


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"value": "10"}, "says value = '10', but result.json holds '8' + 1"),
        ({"parameters": {"k": 4}}, "says k = 4, but result.json holds '3'"),
        ({"value": "9.0"}, "`value` must be an integer or a fraction"),
        ({"bind": {}}, "needs `bind.value`"),
        ({"bind": {"value": "/m"}}, "nothing at /m"),
        ({"bind": {"value": "n"}}, "must be a JSON pointer"),
        ({"bind": {"value": "/n", "r": "/k"}}, "names neither `value`, `statement` nor a parameter"),
        ({"record": "other.json"}, "is not a file in the problem folder"),
        ({"record": "../../status.toml"}, "is not a file in the problem folder"),
        ({"record": None}, "needs `record`"),
        ({"verify": "other.py"}, "is not listed under `verify`"),
        ({"verify": None}, "needs `verify`"),
        ({"kind": "best"}, "`kind` must be one of"),
        ({"novelty": "new"}, "`novelty` must be one of"),
        ({"check": "yes"}, "`check` must be one of"),
        ({"check": "ci-scheduled"}, "only for method 'lrat'"),
        ({"method": "written-proof"}, "not checked in CI"),
        ({"method": "lean"}, "lists no `lean_theorems`"),
        ({"previous_best_source": ""}, "needs `previous_best_source`"),
        ({"quantity": None}, "missing `quantity`"),
        ({"bound": "9"}, "unknown key `bound`"),
        ({"kind": "exact", "strict": True}, "`strict` applies only"),
        ({"kind": "existence"}, "has no value"),
        ({"strict": "no"}, "`strict` must be bool"),
    ],
)
def test_a_claim_that_says_more_than_its_record_or_is_malformed_fails(
    repo: Path, changes: dict, message: str
) -> None:
    assert message in errors(repo, entry(**changes))


def test_a_float_or_a_boolean_in_the_record_never_matches() -> None:
    assert claims._same(9, 0, "9") and claims._same("18/2", 0, "9") and claims._same(8, 1, "9")
    assert not claims._same(9.0, 0, "9") and not claims._same(True, 0, "1") and not claims._same(None, 0, "9")
    assert claims._same("C4", 0, "C4") and not claims._same("C4", 0, "C5")


def test_ids_are_unique_and_the_file_holds_only_claims(repo: Path) -> None:
    assert "used twice" in errors(repo, entry(), entry())
    problem = make(repo, entry())
    (problem.path / "claims.toml").write_text("x = 1\n")
    assert "[[claim]] tables and nothing else" in "\n".join(records.check_problem(repo, problem))
    (problem.path / "claims.toml").write_text("[[claim]\n")
    assert "not valid TOML" in "\n".join(records.check_problem(repo, problem))


@pytest.mark.parametrize(
    ("label", "check", "ok"),
    [
        ("ci", "ci", True),
        ("ci", "off-ci", True),
        ("ci-scheduled", "ci", False),
        ("ci-scheduled", "ci-scheduled", True),
        ("ci-own-checker", "ci-scheduled", False),
        ("off-ci", "ci", False),
        ("unchecked", "off-ci", False),
        ("", "off-ci", False),
    ],
)
def test_a_sat_claim_is_never_checked_better_than_the_problems_proofs(
    repo: Path, label: str, check: str, ok: bool
) -> None:
    problem = make(repo, entry())
    problem = Problem(**{**problem.__dict__, "sat_proofs": label})
    claim = claims.parse(table("claim", entry(method="lrat", check=check)))[0]
    assert (claims._check_errors(problem, claim, {}) == []) is ok


def test_an_exact_value_is_its_two_bounds_and_no_better_checked_than_either(repo: Path) -> None:
    upper = entry(id="w_upper", kind="upper", check="off-ci")
    exact = entry(id="w_exact", kind="exact", check="off-ci", record=None, bind=None, verify=None)
    exact["from"] = ["w_lower", "w_upper"]
    assert errors(repo, entry(), upper, exact) == ""
    assert "is only 'off-ci'" in errors(repo, entry(), upper, {**exact, "check": "ci"})
    assert "is 10, but w_lower gives 9" in errors(repo, entry(), upper, {**exact, "value": "10"})
    assert "names its lower and upper claim" in errors(repo, entry(), exact)
    assert "one lower and one upper" in errors(repo, entry(), entry(id="w_upper"), exact)
    assert "not about the same quantity" in errors(
        repo, entry(), upper, {**exact, "parameters": {"k": 5}}
    )
    assert "neither strict" in errors(repo, entry(strict=True), upper, exact)


# probes ------------------------------------------------------------------------------------


def test_probe_passes_when_the_script_rejects_a_better_value(repo: Path) -> None:
    assert run(repo, make(repo, entry())) == []


def test_probe_fails_a_script_that_accepts_a_better_value(repo: Path) -> None:
    found = run(repo, make(repo, entry(), verify=CARELESS))
    assert len(found) == 1 and "accepts result.json with 9 at /n" in found[0]


def test_probe_moves_an_upper_bound_down(repo: Path) -> None:
    lenient = VERIFY.replace('== data["n"]', '>= data["n"]')  # accepts any smaller n
    found = run(repo, make(repo, entry(kind="upper"), verify=lenient))
    assert len(found) == 1 and "with 7 at /n" in found[0]
    assert run(repo, make(repo, entry(), verify=lenient)) == []


def test_probe_needs_the_script_to_accept_an_unchanged_copy(repo: Path) -> None:
    picky = VERIFY.replace("sys.exit(0 if", "sys.exit(1 if len(sys.argv) > 1 else 0 if")
    found = run(repo, make(repo, entry(), verify=picky))
    assert len(found) == 1 and "rejects an unchanged copy" in found[0]


def test_a_bound_recorded_only_in_words_is_bound_and_probed(repo: Path) -> None:
    script = VERIFY.replace("data[\"k\"] == 3", "data[\"says\"] == f\"W(3) > {data['n']}\"")
    claim = entry(statement="W(3) > 8", value="8", strict=True, bind={"statement": "/says"})
    problem = make(repo, claim, verify=script)
    (problem.path / "result.json").write_text(json.dumps({**RECORD, "says": "W(3) > 8"}))
    assert records.check_problem(repo, problem) == [] and run(repo, problem) == []
    (problem.path / "verify.py").write_text(CARELESS)
    assert "accepts result.json with 'W(3) > 9'" in run(repo, problem)[0]
    (problem.path / "result.json").write_text(json.dumps({**RECORD, "says": "W(3) > 7"}))
    assert "says statement = 'W(3) > 8'" in "\n".join(records.check_problem(repo, problem))
    assert "a statement whose last number is the value" in errors(repo, entry(bind={"statement": "/k"}, value="3"))


def test_check_runs_the_probe(repo: Path) -> None:
    problem = make(repo, entry(), verify=CARELESS)
    assert any("does not check this claim" in e for e in records.run_verify(repo, problem))


# novelty -----------------------------------------------------------------------------------


def novelty_record(claim: str = "w_lower", account: str = "D", model: str = "model-a", date: dt.date = TODAY, **rows) -> str:
    text = table("record", {"claim": claim, "date": date, "account": account, "model": model})
    for source in claims.SOURCES:
        row = rows.get(source, {"query": "W(3)", "found": "nothing"})
        if row:
            text += table("record.search", {"source": source, **row})
    for kind in claims.CONSTRUCTIONS:
        row = rows.get(kind, {"tried": "it", "result": "8", "reaches": "no"})
        if row:
            text += table("record.construction", {"kind": kind, **row})
    return text


def test_a_candidate_needs_a_complete_novelty_record(repo: Path) -> None:
    claim = entry(novelty="candidate")
    assert "needs a record in novelty.toml" in errors(repo, claim)
    assert errors(repo, claim, novelty=novelty_record()) == ""
    skipped = {"not_applicable": "no graph is involved"}
    assert errors(repo, claim, novelty=novelty_record(**{"house-of-graphs": skipped})) == ""


@pytest.mark.parametrize(
    ("rows", "message"),
    [
        ({"github": None}, "no entry for github"),
        ({"doubling": None}, "no entry for doubling"),
        ({"oeis": {"query": "W(3)"}}, "oeis: missing `found`"),
        ({"oeis": {"not_applicable": " "}}, "not_applicable needs a reason"),
        ({"product": {"tried": "it", "result": "9"}}, "`reaches` must say yes or no"),
        ({"deletion": {"tried": "drop a point", "result": "9", "reaches": "yes"}}, "one-step construction (deletion)"),
        ({"claim": "other"}, "not a claim in claims.toml"),
        ({"date": TODAY + dt.timedelta(days=1)}, "in the future"),
    ],
)
def test_a_gap_in_the_search_or_a_construction_that_reaches_the_value_fails(
    repo: Path, rows: dict, message: str
) -> None:
    assert message in errors(repo, entry(novelty="candidate"), novelty=novelty_record(**rows))


@pytest.mark.parametrize(
    ("text", "flagged"),
    [
        ("a new lower bound", True),
        ("the first known example", True),
        ("the first 100 terms", False),
        ("this is not new", False),
        ("not a new construction, no new bound", False),
        ("not published; a new one", True),
        ("nothing new is claimed", False),
        ("renewed", False),
    ],
)
def test_the_status_claim_may_say_new_only_after_the_blind_review(repo: Path, text: str, flagged: bool) -> None:
    found = errors(repo, entry(novelty="candidate"), novelty=novelty_record(), claim=text)
    assert ("no claim in claims.toml is new-reviewed" in found) is flagged


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout.strip()


BLIND = "reviews/demo/novelty-w_lower-blind.toml"


@pytest.fixture
def reviewed(repo: Path):
    """A new-reviewed claim with a sound receipt; returns a function that rewrites the receipt."""
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "t@example.com")
    git(repo, "config", "user.name", "t")
    problem = make(repo, entry(novelty="new-reviewed"), novelty=novelty_record(), claim="a new bound")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "work")
    commit = git(repo, "rev-parse", "HEAD")
    blind = repo / BLIND
    blind.parent.mkdir(parents=True)
    blind.write_text(novelty_record(account="A", model="model-b"))
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "blind record")
    fields = {
        "problem": "demo",
        "claim_id": "w_lower",
        "claim_sha256": claims.load(problem)[0].sha256(),
        "commit": commit,
        "date": TODAY,
        "author_account": "D",
        "author_model": "model-a",
        "reviewer_account": "A",
        "reviewer_model": "model-b",
        "blind_record": BLIND,
        "blind_commit": git(repo, "rev-parse", "HEAD"),
        "comparison": "both found nothing",
        "verdict": "new",
    }

    def check(**changes: object) -> str:
        lines = {k: v for k, v in {**fields, **changes}.items() if v is not None}
        (repo / "reviews/demo/novelty-w_lower.toml").write_text(
            "".join(f"{k} = {toml(v)}\n" for k, v in lines.items())
        )
        return "\n".join(records.check_problem(repo, problem))

    return repo, check


def test_a_blind_review_by_another_account_and_model_makes_a_claim_new(reviewed) -> None:
    _, check = reviewed
    assert check() == ""


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"verdict": "not-new"}, "the claim is not new"),
        ({"claim_sha256": "0" * 64}, "covers another version of the claim"),
        ({"claim_id": "other"}, "is for demo/other"),
        ({"reviewer_account": "D"}, "the reviewer must not be the author"),
        ({"reviewer_model": "Model A"}, "a different model"),
        ({"author_account": "B"}, "no record by the author account"),
        ({"blind_record": "problems/demo/novelty.toml"}, "must be a file in reviews/demo/"),
        ({"blind_record": None}, "`blind_record` must be a non-empty str"),
        ({"blind_commit": "0" * 40}, "not in this branch's history"),
        ({"commit": "abc"}, "full 40-character"),
        ({"comparison": ""}, "`comparison` must be a non-empty str"),
    ],
)
def test_a_receipt_that_does_not_show_a_blind_redo_is_refused(reviewed, changes: dict, message: str) -> None:
    _, check = reviewed
    assert message in check(**changes)


def test_the_blind_record_must_be_complete_unchanged_and_committed_first(reviewed) -> None:
    repo, check = reviewed
    blind = repo / BLIND
    text = blind.read_text()
    blind.write_text(text.replace("nothing", "something"))
    assert "not as the reviewer committed it" in check()
    blind.write_text(novelty_record(account="A", model="model-b", github=None))
    assert "no entry for github" in check()
    blind.write_text(novelty_record(account="A", table={"tried": "it", "result": "9", "reaches": "yes"}))
    assert "table reaches the value" in check()
    blind.write_text(text)
    check()
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "receipt")
    assert "committed before the receipt" in check(blind_commit=git(repo, "rev-parse", "HEAD"))


def test_a_changed_claim_voids_the_receipt_but_its_level_does_not(reviewed) -> None:
    one, two = (claims.parse(table("claim", entry(novelty=n)))[0].sha256() for n in ("candidate", "new-reviewed"))
    assert one == two
    assert one != claims.parse(table("claim", entry(statement="W(3) > 8")))[0].sha256()


# freshness and the README -------------------------------------------------------------------


def test_novelty_fresh_lists_old_searches(repo: Path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(repo)
    make(repo, entry(novelty="candidate"), novelty=novelty_record(date=TODAY - dt.timedelta(days=8)))
    assert main(["novelty-fresh"]) == 1 and "8 days ago" in capsys.readouterr().err
    assert main(["novelty-fresh", "--days", "8", "demo"]) == 0
    assert main(["novelty-fresh", "nope"]) == 1
    make(repo, entry())
    assert main(["novelty-fresh"]) == 0
    (repo / "problems/demo/claims.toml").unlink()
    assert main(["novelty-fresh", "demo"]) == 1 and "no claims.toml" in capsys.readouterr().err


def test_the_readme_table_shows_the_novelty_level(repo: Path) -> None:
    assert "| no claim file yet |" in records.status_table([make(repo, claims="pending")])
    assert "| nothing new claimed |" in records.status_table([make(repo, entry())])
    problem = make(repo, entry(novelty="candidate"), novelty=novelty_record())
    assert "| candidate |" in records.status_table([problem])
