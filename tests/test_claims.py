from __future__ import annotations

import datetime as dt
import gzip
import json
import re
import subprocess
from pathlib import Path

import pytest

from conjecture_lab import claims, manifest, records
from conjecture_lab.cli import main
from conjecture_lab.manifest import Problem

TODAY = dt.date.today()
STATEMENT = "# Demo\n\n## Literature check\n\nKnown.\n\n## Target screen\n\nPractice.\n\n## Plan\n\nx\n"
# Accepts a record whose colouring is as long as it says, and says what that shows.
VERIFY = """\
import json, sys
from pathlib import Path
path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("result.json")
data = json.loads(path.read_text())
ok = len(data["word"]) == data["n"] and data["k"] == 3
print(f"CLAIM: W({data['k']}) >= {data['n'] + 1}" if ok else "rejected")
sys.exit(0 if ok else 1)
"""
CARELESS = "print('CLAIM: W(3) >= 9')\n"
RECORD = {"n": 8, "k": 3, "word": "01100110"}
BASE = {
    "id": "w_lower",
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
    "previous_best": "> 7",
    "previous_best_source": "Someone 1970 (opened 2026-12-23)",
}


def toml(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{k} = {toml(v)}" for k, v in value.items()) + " }"
    if isinstance(value, list):
        return "[" + ", ".join(map(toml, value)) + "]"
    if isinstance(value, dt.date):
        return value.isoformat()
    if isinstance(value, int):
        return str(value)
    return json.dumps(value)


def table(name: str, entry: dict) -> str:
    return f"[[{name}]]\n" + "".join(f"{k} = {toml(v)}\n" for k, v in entry.items())


def entry(**changes: object) -> dict:
    if changes.get("kind") == "upper":
        changes.setdefault("previous_best", "<= 10")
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


def test_a_claim_of_something_new_is_marked_until_there_is_a_claim_file(repo: Path) -> None:
    text = "a new record, the first known proof"
    assert "set claims = 'pending-new'" in errors(repo, claim=text, claims="pending")
    assert "set claims = 'pending-new'" in errors(repo, claim=text, status="open")
    assert errors(repo, claim=text, claims="pending-new") == ""
    assert errors(repo, claims="pending-new") == ""  # the stronger mark is always allowed
    assert "drop `claims`" in errors(repo, status="open", claim="", claims="pending")
    assert "says 'new'" in errors(repo, title="Demo: new bounds", claims="pending")
    assert errors(repo, status="withdrawn", claim="Withdrawn: the new bound was known") == ""


def test_a_claim_file_or_the_pending_mark_is_required_once_something_is_claimed(repo: Path) -> None:
    assert "needs claims.toml" in errors(repo)
    assert errors(repo, claims="pending") == ""
    assert errors(repo, status="open", claim="") == ""
    assert "may only be 'pending' or 'pending-new'" in errors(repo, claims="later")
    assert "drop claims = 'pending'" in errors(repo, entry(), claims="pending")


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"value": "10"}, "says value = '10', but result.json holds '8' + 1"),
        ({"parameters": {"k": 4}}, "says k = 4, but result.json holds '3'"),
        ({"value": "9.0"}, "`value` must be an integer or a fraction"),
        ({"bind": {}}, "needs `bind.value`"),
        ({"statement": "W(3) <= 5000"}, "takes no `statement`"),
        ({"bind": {"value": {"at": "/n", "plus": 1000}}}, "plus = 1 or -1"),
        ({"bind": {"value": {"at": "/k", "plus": 1}, "k": "/k"}}, "uses one pointer twice"),
        ({"bind": {"value": "/n", "k": {"at": "/k", "plus": 1}}}, "only the value may be off by one"),
        ({"parameters": {"k": 3, "r": 999}}, "parameter `r` does not occur in `quantity`"),
        ({"kind": "exact"}, "one witness does not show a claim of kind 'exact'"),
        ({"kind": "exact", "method": "lrat"}, "names both bounds in `from`"),
        ({"kind": "nonexistence", "statement": "none", "quantity": None, "value": ""}, "one witness does not show"),
        ({"kind": "existence", "quantity": None, "value": ""}, "needs `statement`"),
        ({"value": "1" * 5000}, "`value` must be an integer"),
        ({"record": "a\u0001.json"}, "must be a plain path inside"),
        ({"record": "./result.json"}, "must be a plain path inside"),
        ({"parameters": {"value": 3}, "quantity": "W(value)"}, "may not be called `value`"),
        ({"previous_best": "8"}, "a relation and a value"),
        ({"previous_best": "<= 8"}, "bounds the other side"),
        ({"check": "off-ci", "verify": None, "bind": {"value": {"at": "/n", "plus": 1}}}, "must also name k"),
        ({"bind": {"value": "/n/" + "1" * 5000}}, "nothing at"),
        ({"method": "lean"}, "leave out bind, record, verify"),
        ({"id": 7}, "`id` must be str"),
        ({"bind": {"value": "/m"}}, "nothing at /m"),
        ({"bind": {"value": "n"}}, "must be a JSON pointer"),
        ({"bind": {"value": "/n", "r": "/k"}}, "names neither `value`, `statement` nor a parameter"),
        ({"record": "other.json"}, "is not a file in the problem folder"),
        ({"record": "../../status.toml"}, "must be a plain path inside"),
        ({"record": None}, "needs `record`"),
        ({"verify": "other.py"}, "is not listed under `verify`"),
        ({"verify": None}, "needs `verify`"),
        ({"kind": "best"}, "`kind` must be one of"),
        ({"novelty": "new"}, "`novelty` must be one of"),
        ({"check": "yes"}, "`check` must be one of"),
        ({"check": "ci-scheduled"}, "only for method 'lrat'"),
        ({"method": "written-proof", "bind": None, "record": None, "verify": None}, "not checked in CI"),
        ({"method": "lean", "bind": None, "record": None, "verify": None}, "lists no `lean_theorems`"),
        ({"previous_best_source": ""}, "needs `previous_best_source`"),
        ({"quantity": None}, "needs `quantity`"),
        ({"bound": "9"}, "unknown key `bound`"),
        ({"kind": "exact", "strict": True}, "`strict` applies only"),
        ({"kind": "existence", "statement": "one", "quantity": None}, "has no value"),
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
    for text in (b"[[claim]\n", b"\xff", b"x = " + b"1" * 5000, b"x = " + b"[" * 100000):
        (problem.path / "claims.toml").write_bytes(text)
        assert "not valid TOML" in "\n".join(records.check_problem(repo, problem))


def test_a_script_without_a_proof_check_is_no_exhaustive_search(repo: Path) -> None:
    problem = make(repo, entry(kind="upper", method="exhaustive"), sat_proofs="off-ci")
    (problem.path / "result.json").write_text(json.dumps({**RECORD, "cnf_sha256": "ab" * 32}))
    assert "pins CNF or proof hashes, so its method is 'lrat'" in "\n".join(claims.check_problem(repo, problem))


def test_what_a_claim_rests_on_is_part_of_what_a_receipt_covers() -> None:
    bare, cited = (
        claims.parse(table("claim", entry(rests_on=r)).encode())[0] for r in (None, "Smith 1990, Theorem 2 (cited)")
    )
    assert bare.rests_on == "" and cited.rests_on.startswith("Smith") and bare.sha256() != cited.sha256()


def test_the_statement_is_built_from_the_fields() -> None:
    def says(**changes: object) -> str:
        return claims.parse(table("claim", entry(**changes)).encode())[0].in_words()

    assert says() == "W(3) >= 9" and says(strict=True) == "W(3) > 9" and says(kind="upper") == "W(3) <= 9"
    two = {"quantity": "BR_h(k)", "parameters": {"h": 3, "k": 4}, "bind": {"value": "/n"}}
    assert says(**two) == "BR_3(4) >= 9"
    swapped = {"quantity": "T(a,b)", "parameters": {"a": "b", "b": "a"}, "bind": {"value": "/n"}}
    assert says(**swapped) == "T(b,a) >= 9"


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
    claim = claims.parse(table("claim", entry(method="lrat", check=check)).encode())[0]
    assert (claims._check_errors(problem, claim, {}) == []) is ok


def test_an_exact_value_is_its_two_bounds_and_no_better_checked_than_either(repo: Path) -> None:
    upper = entry(id="w_upper", kind="upper", check="off-ci")
    exact = entry(id="w_exact", kind="exact", method="exhaustive", check="off-ci", record=None, bind=None, verify=None)
    exact["from"] = ["w_lower", "w_upper"]
    assert errors(repo, entry(), upper, exact) == ""
    assert "is only 'off-ci'" in errors(repo, entry(), upper, {**exact, "check": "ci"})
    assert "is 10, but w_lower gives 9" in errors(repo, entry(), upper, {**exact, "value": "10"})
    assert "names its lower and upper claim" in errors(repo, entry(), exact)
    assert "one lower and one upper" in errors(repo, entry(), entry(id="w_upper"), exact)
    assert "not about the same quantity" in errors(
        repo, entry(), upper, {**exact, "quantity": "V(k)"}
    )
    assert "neither strict" in errors(repo, entry(strict=True), upper, exact)


# probes ------------------------------------------------------------------------------------


def test_probe_passes_when_the_script_rejects_a_better_value(repo: Path) -> None:
    assert run(repo, make(repo, entry())) == []


def test_probe_fails_a_script_that_accepts_a_better_value(repo: Path) -> None:
    found = run(repo, make(repo, entry(), verify=CARELESS))
    assert len(found) == 1 and "accepts result.json with 9 at /n" in found[0]


@pytest.mark.parametrize(
    "changes",
    [{"strict": True}, {"kind": "upper"}, {"parameters": None, "quantity": "W(4)", "bind": {"value": {"at": "/n", "plus": 1}}}],
)
def test_the_script_must_print_what_the_claim_says(repo: Path, changes: dict) -> None:
    found = run(repo, make(repo, entry(**changes)))
    assert len(found) == 1 and "does not print" in found[0]


def test_only_the_whole_claim_line_counts() -> None:
    assert claims._says("ok\nCLAIM: W(3) >= 9\nCLAIM: W(4) >= 5\n", "W(3) >= 9")
    for line in ("W(3) >= 9", "NOT SHOWN: W(3) >= 9", "CLAIM: W(3) >= 90", "CLAIM: W(3) >= 9 - 2",
                 "CLAIM: assuming GRH, W(3) >= 9", "no CLAIM: W(3) >= 9", "CLAIM: 2*W(3) >= 9"):
        assert not claims._says(line, "W(3) >= 9")


def test_the_copy_of_a_record_stands_beside_the_files_it_stood_beside(repo: Path) -> None:
    script = VERIFY.replace("ok = len", "assert path.with_name('other.txt').read_text() == 'x'\nok = len")
    problem = make(repo, entry(), verify=script)
    (problem.path / "other.txt").write_text("x")
    assert run(repo, problem) == []


def test_a_record_may_not_stand_under_a_second_name(repo: Path) -> None:
    problem = make(repo, entry(record="link.json"))
    (problem.path / "link.json").symlink_to(problem.path / "result.json")
    assert "is not a file in the problem folder" in "\n".join(claims.check_problem(repo, problem))


def test_an_existence_claim_or_one_with_no_probe_still_runs_its_script_on_its_record(repo: Path) -> None:
    there = entry(kind="existence", value="", quantity=None, parameters=None, bind=None, statement="An odd one exists")
    assert "does not print the line 'CLAIM: An odd one exists'" in run(repo, make(repo, there))[0]
    problem = make(repo, entry(record="x.json", value="1000001", no_probe="slow"))
    (problem.path / "x.json").write_text(json.dumps({"n": 10**6, "k": 3}))
    assert records.check_problem(repo, problem) == []
    assert "verify.py rejects a copy of x.json" in run(repo, problem)[0]


def test_a_crash_or_a_timeout_is_not_a_rejection(repo: Path, monkeypatch) -> None:
    crash = VERIFY.replace("ok = len", '{8: 1}[data["n"]]\nok = len')
    assert "crashes or times out" in run(repo, make(repo, entry(), verify=crash))[0]
    problem = make(repo, entry())
    ran = iter([(0, "CLAIM: W(3) >= 9"), (-1, "timed out after 600s")])
    assert "crashes or times out" in claims.probe(repo, problem, lambda script, path: next(ran))[0]


def test_an_exact_value_is_tried_both_ways_and_a_range_not_at_all(repo: Path) -> None:
    script = CARELESS.replace(">= 9", "= 8")
    exact = entry(kind="exact", method="exhaustive", value="8", bind={"value": "/n"})
    found = run(repo, make(repo, exact, verify=script))
    assert ["with 9 at" in found[0], "with 7 at" in found[1]] == [True, True]
    upto = entry(kind="range", method="exhaustive", quantity=None, parameters=None, value="8",
                 statement="it holds for all m <= 8", bind={"value": "/n"})
    assert run(repo, make(repo, upto, verify="print('CLAIM: it holds for all m <= 8')\n")) == []


def test_a_fraction_is_moved_by_one_in_its_last_place(repo: Path) -> None:
    claim = claims.parse(table("claim", entry(value="17680/10000")).encode())[0]
    assert claims._better(claim, "17680/10000", False, True) == "17681/10000"
    # a bound rounded down from sqrt(25/8) is a correct claim, and its script must be able to pass
    script = """\
import json, sys
from fractions import Fraction
from pathlib import Path
path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("result.json")
c = json.loads(path.read_text())["c"]
if Fraction(c) ** 2 > Fraction(25, 8):
    sys.exit(1)
print(f"CLAIM: C >= {c}")
"""
    rounded = entry(quantity="C", parameters=None, value="17677/10000", bind={"value": "/c"}, previous_best="")
    problem = make(repo, rounded, verify=script)
    (problem.path / "result.json").write_text(json.dumps({"c": "17677/10000"}))
    assert records.check_problem(repo, problem) == [] and run(repo, problem) == []


def test_a_gzipped_record_is_read_and_moved(repo: Path) -> None:
    script = VERIFY.replace("import json, sys", "import gzip, json, sys").replace(
        "json.loads(path.read_text())", "json.loads(gzip.decompress(path.read_bytes()))"
    ).replace("result.json", "result.json.gz")
    problem = make(repo, entry(record="result.json.gz"), verify=script)
    (problem.path / "result.json").unlink()
    (problem.path / "result.json.gz").write_bytes(gzip.compress(json.dumps(RECORD).encode()))
    assert records.check_problem(repo, problem) == [] and run(repo, problem) == []
    (problem.path / "verify.py").write_text(script.replace('len(data["word"]) == data["n"] and ', ""))
    assert "accepts result.json.gz with 9 at /n" in run(repo, problem)[0]
    (problem.path / "result.json.gz").write_bytes(b"not gzip")
    assert "result.json.gz' is not a JSON document" in "\n".join(records.check_problem(repo, problem))


def test_a_fraction_kept_as_two_integers_is_read_and_moved(repo: Path) -> None:
    script = """\
import json, sys
from fractions import Fraction
from pathlib import Path
path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("result.json")
c = Fraction(*json.loads(path.read_text())["c"])
if c > Fraction(9, 8):
    sys.exit(1)
print(f"CLAIM: beta >= {c}")
"""
    claim = entry(quantity="beta", parameters=None, value="9/8", bind={"value": "/c"}, previous_best="")
    problem = make(repo, claim, verify=script)
    (problem.path / "result.json").write_text('{"c": [9, 8]}')
    assert records.check_problem(repo, problem) == [] and run(repo, problem) == []
    (problem.path / "verify.py").write_text(script.replace("> Fraction(9, 8)", "> 5"))
    assert "accepts result.json with [10, 8] at /c" in run(repo, problem)[0]
    for wrong in ("[8, 8]", "[9.0, 8]", "[9, 8, 1]", "[9, 0]", "[true, 8]"):
        (problem.path / "result.json").write_text(f'{{"c": {wrong}}}')
        assert "says value = '9/8'" in "\n".join(claims.check_problem(repo, problem))


@pytest.mark.parametrize("method", ["exhaustive", "lrat", "witness"])
def test_an_exact_value_from_two_bounds_takes_any_method(method: str) -> None:
    exact = entry(kind="exact", method=method, check="off-ci", record=None, bind=None, verify=None)
    assert claims.parse(table("claim", {**exact, "from": ["a", "b"]}).encode())[0].parts == ("a", "b")


def test_probe_moves_an_upper_bound_down(repo: Path) -> None:
    lenient = VERIFY.replace('== data["n"]', '>= data["n"]')  # accepts any smaller n
    assert run(repo, make(repo, entry(), verify=lenient)) == []
    found = run(repo, make(repo, entry(kind="upper"), verify=lenient.replace("}) >=", "}) <=")))
    assert len(found) == 1 and "with 7 at /n" in found[0]


def test_probe_needs_the_script_to_accept_an_unchanged_copy(repo: Path) -> None:
    picky = VERIFY.replace("sys.exit(0 if", "sys.exit(1 if len(sys.argv) > 1 else 0 if")
    found = run(repo, make(repo, entry(), verify=picky))
    assert len(found) == 1 and "rejects a copy of result.json" in found[0]


def test_a_bound_recorded_only_in_words_is_bound_and_probed(repo: Path) -> None:
    script = VERIFY.replace("data[\"k\"] == 3", "data[\"says\"] == f\"W(3) > {data['n']}\"").replace(
        "}) >= {data['n'] + 1}", "}) > {data['n']}"
    )
    claim = entry(value="8", strict=True, bind={"statement": "/says"})
    problem = make(repo, claim, verify=script)
    (problem.path / "result.json").write_text(json.dumps({**RECORD, "says": "W(3) > 8"}))
    assert records.check_problem(repo, problem) == [] and run(repo, problem) == []
    (problem.path / "verify.py").write_text(CARELESS.replace(">= 9", "> 8"))
    assert "accepts result.json with 'W(3) > 9'" in run(repo, problem)[0]
    (problem.path / "result.json").write_text(json.dumps({**RECORD, "says": "W(3) > 7"}))
    assert "says statement = 'W(3) > 8'" in "\n".join(records.check_problem(repo, problem))


def test_check_runs_the_probe(repo: Path) -> None:
    problem = make(repo, entry(), verify=CARELESS)
    assert any("does not check this claim" in e for e in records.run_verify(repo, problem))


# novelty -----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("changes", "best", "ok"),
    [
        ({}, "", True),
        ({}, "> 7", True),
        ({}, ">= 8", True),
        ({}, "> 8", False),  # for whole numbers, the same as >= 9
        ({}, ">= 9", False),
        ({}, ">= 1000", False),
        ({}, "= 9", False),
        ({"strict": True}, ">= 9", True),
        ({"strict": True}, "> 9", False),
        ({"value": "9/1"}, "> 8/1", True),  # a real quantity
        ({"value": "9/1"}, "> 9/1", False),
        ({"value": "9/1", "strict": True}, ">= 9/1", True),
        ({"kind": "upper"}, "<= 10", True),
        ({"kind": "upper"}, "< 10", False),
        ({"kind": "upper"}, "<= 9", False),
        ({"kind": "exact", "method": "exhaustive"}, ">= 9", True),  # the bound was known, the value not
        ({"kind": "exact", "method": "exhaustive"}, "= 9", False),
    ],
)
def test_a_claim_above_none_says_more_than_the_previous_best(changes: dict, best: str, ok: bool) -> None:
    claim = claims.parse(table("claim", entry(previous_best=best, **changes)).encode())[0]
    assert claims._beats(claim) is ok


def test_a_claim_that_does_not_beat_the_previous_best_is_not_new(repo: Path) -> None:
    found = errors(repo, entry(novelty="candidate", previous_best=">= 9"), novelty=novelty_record())
    assert "does not improve on its previous_best" in found


def novelty_record(claim: str = "w_lower", account: str = "D", model: str = "model-a", date: dt.date = TODAY, quote: str = "Table 2: W(3) > 7", **rows) -> str:
    head = {"claim": claim, "date": date, "account": account, "model": model, "previous_best_quote": quote}
    text = table("record", {k: v for k, v in head.items() if v is not None})
    for source in claims.SOURCES:
        row = rows.get(source, {"query": "W(3)", "found": "nothing"})
        if row:
            row = row if "not_applicable" in row else {"read": "full", **row}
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
        ({"date": dt.datetime(2026, 12, 1)}, "`date` must be a TOML date"),
        ({"claim": ["w_lower"]}, "missing `claim`"),
        ({"account": 5}, "missing `account`"),
        ({"oeis": {"not_applicable": False}}, "not_applicable needs a reason"),
        ({"oeis": {"query": "W(3)", "found": "nothing", "read": "yes"}}, "oeis: `read` must be one of full, partly, no"),
        ({"oeis": {"query": "W(3)", "found": "nothing", "read": "partly"}}, "oeis: read = 'partly' needs `gap`"),
        ({"oeis": {"query": "W(3)", "found": "nothing", "gap": "x"}}, "oeis: `gap` goes with read = 'partly' only"),
        ({"oeis": {"not_applicable": "no sequence", "read": "no"}}, "oeis: not_applicable needs a reason and stands alone"),
        ({"github": {"not_applicable": "no code is involved"}}, "github: covers every subject, so it cannot be `not_applicable`"),
        ({"arxiv-12-months": {"not_applicable": "no"}}, "arxiv-12-months: covers every subject"),
        ({"product": {"tried": "it", "result": "8", "reaches": "no", "read": "full"}}, "product: unknown keys read"),
        ({"quote": " "}, "`previous_best_quote` must be the line or table cell itself"),
        ({"quote": None}, "needs `previous_best_quote`"),
        ({"product": {"tried": False, "result": "9", "reaches": "no"}}, "product: missing `tried`"),
    ],
)
def test_a_gap_in_the_search_or_a_construction_that_reaches_the_value_fails(
    repo: Path, rows: dict, message: str
) -> None:
    assert message in errors(repo, entry(novelty="candidate"), novelty=novelty_record(**rows))


UNREAD = {"query": "W(3)", "found": "COULD NOT BE READ: human check", "read": "no"}


@pytest.mark.parametrize("source", claims.SOURCES)
def test_a_source_that_nobody_read_leaves_a_claim_at_none(repo: Path, source: str) -> None:
    record = novelty_record(**{source: UNREAD})
    found = errors(repo, entry(novelty="candidate"), novelty=record)
    if source == "google-scholar":  # the citing works in another index stand in for it, for nothing else
        assert found == ""
        both = novelty_record(**{source: UNREAD, "forward-citations": UNREAD})
        assert "nobody has read google-scholar, forward-citations" in errors(repo, entry(novelty="candidate"), novelty=both)
        skipped = novelty_record(**{source: UNREAD, "forward-citations": {"not_applicable": "nothing cites it"}})
        assert "nobody has read google-scholar," in errors(repo, entry(novelty="candidate"), novelty=skipped)
    else:
        assert f"nobody has read {source}, so its novelty must be 'none'" in found
    assert errors(repo, entry(novelty="none"), novelty=record) == ""


def test_a_part_that_was_read_counts_and_a_later_record_fills_a_gap(repo: Path) -> None:
    part = {"query": "W(3)", "found": "nothing", "read": "partly", "gap": "the history page"}
    assert errors(repo, entry(novelty="candidate"), novelty=novelty_record(oeis=part)) == ""
    later = novelty_record(oeis=UNREAD) + novelty_record(account="A", github=UNREAD)
    assert errors(repo, entry(novelty="candidate"), novelty=later) == ""


def test_the_list_of_venues_and_the_required_sources_agree() -> None:
    text = (Path(__file__).resolve().parents[1] / "docs/prior-art-venues.md").read_text()
    assert tuple(re.findall(r"^### `(.*)`$", text, re.MULTILINE)) == claims.SOURCES


@pytest.mark.parametrize(
    ("text", "flagged"),
    [
        ("a new lower bound", True),
        ("the first known example", True),
        ("the first 100 terms", False),
        ("this is not new", False),
        ("not a new construction, no new bound", False),
        ("not published; a new one", True),
        ("not claimed as new", False),
        ("this isn't new", False),
        ("neither new nor exact", False),
        ("not the first known example", False),
        ("improves the best known bound", True),
        ("a previously unknown value", True),
        ("newly found", True),
        ("the first lower bound", True),
        ("a first-ever proof", True),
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
        "claim_sha256": claims.load(problem)[0].sha256(),  # also printed by the check when it differs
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
        ({"reviewer_model": "claude-fable-5-2"}, "a Claude model cannot make a claim new"),
        ({"reviewer_model": "Opus 5.6"}, "a Claude model cannot make a claim new"),
        ({"author_account": "B"}, "no record by the author"),
        ({"blind_record": "problems/demo/novelty.toml"}, "must be a file (no link) in reviews/demo/"),
        ({"blind_record": None}, "`blind_record` must be a non-empty str"),
        ({"blind_commit": "0" * 40}, "not in this branch's history"),
        ({"commit": "abc"}, "full 40-character"),
        ({"reviewer_model": "model-c"}, "is not by the reviewer, account 'A' on 'model-c'"),
        ({"author_model": "model-c"}, "no record by the author, account 'D' on 'model-c'"),
        ({"date": dt.date(1990, 1, 1)}, "dated before the reviewer's own search"),
        ({"date": dt.datetime(2026, 12, 1)}, "`date` must be a non-empty date"),
        ({"comparison": " "}, "`comparison` must be a non-empty str"),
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
    assert "must be as it was first committed" in check()
    blind.write_text(novelty_record(account="A", model="model-b", github=None))
    assert "no entry for github" in check()
    blind.write_text(novelty_record(account="A", model="model-b", github=UNREAD))
    assert "the reviewer did not read github" in check()
    blind.write_text(novelty_record(account="A", model="model-b", table={"tried": "it", "result": "9", "reaches": "yes"}))
    assert "table reaches the value" in check()
    blind.write_text(text)
    check()
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "receipt")
    receipt = repo / "reviews/demo/novelty-w_lower.toml"
    receipt.unlink()
    git(repo, "commit", "-qam", "receipt taken back")
    blind.write_text(text + "\n# rewritten after reading the author's record\n")
    git(repo, "commit", "-qam", "blind record rewritten")
    found = check(blind_commit=git(repo, "rev-parse", "HEAD"))
    assert "committed before the first receipt" in found and "never changed" in found


def test_a_rewrite_hidden_behind_a_merge_is_seen(reviewed) -> None:
    repo, check = reviewed
    trunk = git(repo, "branch", "--show-current")
    check(verdict="not-new")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "receipt: not new")
    git(repo, "checkout", "-qb", "side", "HEAD~2")
    (repo / BLIND).parent.mkdir(parents=True, exist_ok=True)
    (repo / BLIND).write_text(novelty_record(account="A", model="model-b", oeis={"query": "W", "found": "zero"}))
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "another blind record")
    side = git(repo, "rev-parse", "HEAD")
    git(repo, "merge", "-q", "-X", "ours", "-m", "merge", trunk)
    found = check(blind_commit=side)
    assert "never changed" in found and "before the first receipt" in found


def test_a_changed_claim_can_be_reviewed_again_under_a_new_file_name(reviewed) -> None:
    repo, check = reviewed
    assert check() == ""
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "receipt")
    claim = entry(novelty="new-reviewed", previous_best=">= 8")
    (repo / "problems/demo/claims.toml").write_text(table("claim", claim))
    assert "covers another version" in check()
    again = "reviews/demo/novelty-w_lower-blind-2.toml"
    (repo / again).write_text(novelty_record(account="A", model="model-b"))
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "claim changed, searched again")
    head = git(repo, "rev-parse", "HEAD")
    digest = claims.parse(table("claim", claim).encode())[0].sha256()
    assert check(claim_sha256=digest, commit=head, blind_commit=head, blind_record=again) == ""


def test_a_linked_blind_record_a_shallow_clone_and_an_edited_author_record_are_refused(reviewed, tmp_path) -> None:
    repo, check = reviewed
    link = repo / "reviews/demo/novelty-w_lower-blind-link.toml"
    link.symlink_to(repo / BLIND)
    assert "(no link)" in check(blind_record="reviews/demo/novelty-w_lower-blind-link.toml")
    link.unlink()
    mine = repo / "problems/demo/novelty.toml"
    text = mine.read_text()
    later = novelty_record(account="A", model="model-b", date=TODAY)
    mine.write_text(text.replace('found = "nothing"', 'found = "Smith 2007 has it"', 1))
    assert "is not the one in commit" in check()
    mine.write_text(text + later)
    assert "so their search was not blind" in check()
    mine.write_text(text)
    assert check() == ""
    (repo / ".git/shallow").write_text(git(repo, "rev-parse", "HEAD") + "\n")
    assert "needs the full git history" in check()


def test_new_needs_a_check(reviewed) -> None:
    repo, check = reviewed
    (repo / "problems/demo/claims.toml").write_text(table("claim", entry(novelty="new-reviewed", check="unchecked")))
    assert "is unchecked, so it cannot be new-reviewed" in check()


def test_the_reviewed_commit_must_hold_the_claim_and_the_reviewer_not_the_authors_record(reviewed) -> None:
    repo, check = reviewed
    git(repo, "checkout", "-q", "--orphan", "other")
    git(repo, "rm", "-q", "--cached", "problems/demo/claims.toml")
    git(repo, "commit", "-qm", "before the claim")
    bare = git(repo, "rev-parse", "HEAD")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "with it")
    assert f"commit {bare[:12]} does not hold this claim" in check(commit=bare, blind_commit=bare)
    with (repo / "problems/demo/novelty.toml").open("a") as handle:
        handle.write(novelty_record(account="A", model="model-b"))
    assert "so their search was not blind" in check()


def test_a_changed_claim_voids_the_receipt_but_its_level_does_not(reviewed) -> None:
    one, two = (claims.parse(table("claim", entry(novelty=n)).encode())[0].sha256() for n in ("candidate", "new-reviewed"))
    assert one == two
    assert one != claims.parse(table("claim", entry(strict=True)).encode())[0].sha256()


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
    assert "| called new, not reviewed |" in records.status_table([make(repo, claims="pending-new")])
    assert "| nothing new claimed |" in records.status_table([make(repo, entry())])
    problem = make(repo, entry(novelty="candidate"), novelty=novelty_record())
    assert "| candidate |" in records.status_table([problem])
