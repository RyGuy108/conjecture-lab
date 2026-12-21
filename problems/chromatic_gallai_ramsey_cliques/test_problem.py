"""Tests for problems/chromatic_gallai_ramsey_cliques: encoding, constructions, checker, records."""

from __future__ import annotations

import itertools
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from problems.chromatic_gallai_ramsey_cliques import dp, search, verify

HERE = Path(__file__).parent
HAVE_CADICAL = shutil.which("cadical") is not None


def brute_value(family: str, params: list[int]) -> int:
    """Least n by enumerating every colouring (tiny cases only)."""
    t, sets = search.FAMILIES[family]
    n = 1
    while True:
        es = search.edges(n)
        found = False
        for cols in itertools.product(range(t), repeat=len(es)):
            col = dict(zip(es, cols))
            if any(len({col[(a, b)], col[(a, c)], col[(b, c)]}) != 2
                   for a, b, c in itertools.combinations(range(n), 3)):
                continue
            if any(all(col[e] in s for e in itertools.combinations(sub, 2))
                   for s, p in zip(sets, params)
                   for sub in itertools.combinations(range(n), p)):
                continue
            found = True
            break
        if not found:
            return n
        n += 1


@pytest.mark.parametrize("params", [[3, 3, 4], [3, 4, 4], [2, 3, 3], [3, 3, 5]])
def test_brute_force_matches_table(params: list[int]) -> None:
    table = json.loads((HERE / "table3.json").read_text())
    value = {tuple(v["params"]): v["value"] for v in table["values"]}
    assert brute_value("gr3_12", params) == value[tuple(params)]


def test_cnf_matches_verify_rebuild() -> None:
    for family, params, n, sym in [("gr3_12", [4, 5, 5], 7, False), ("gr4_12", [4] * 6, 6, True),
                                   ("gr4_13", [5, 5, 5, 6], 6, False)]:
        text = search.cnf_text(family, params, n, sym)
        import hashlib
        t, sets = verify.SETS[family]
        assert verify.rebuild_sha(t, sets, params, n, sym) == (
            hashlib.sha256(text.encode()).hexdigest(), text.count("\n") - 1)


def test_sym_rule_agrees() -> None:
    for family, params in [("gr3_12", [4, 5, 5]), ("gr3_12", [5, 5, 5]), ("gr4_12", [5] * 6),
                           ("gr4_12", [3, 4, 4, 4, 4, 3]), ("gr4_13", [7, 7, 7, 7])]:
        t, sets = verify.SETS[family]
        assert search.sym_ok(family, params) == verify.symmetric_enough(t, sets, params)


def test_constructions() -> None:
    for run in (search.blowup16(), search.chung_graham25()):
        verify.check_lower(run)
    bad = search.chung_graham25()
    bad["params"] = [5] * 6           # C5[C5] has 2-coloured K5s
    with pytest.raises(AssertionError):
        verify.check_lower(bad)


def test_dp_agrees_with_three_colour_table() -> None:
    table = json.loads((HERE / "table3.json").read_text())
    for v in table["values"]:
        assert dp.solve("gr3_12", v["params"]) == v["value"], v


def test_dp_witness_is_valid() -> None:
    n, col = dp.solve("gr4_13", [7, 7, 7, 7], witness=True)
    verify.check_lower({"kind": "lower", "family": "gr4_13", "params": [7] * 4, "n": n - 1,
                        "colouring": col})


def test_max_clique() -> None:
    n = 7
    adj = [sum(1 << v for v in range(n) if v != u and (u < 4) == (v < 4)) for u in range(n)]
    assert verify.max_clique(n, adj) == 4


@pytest.mark.skipif(not HAVE_CADICAL, reason="cadical not installed")
def test_upper_run_and_checker(tmp_path: Path) -> None:
    entry = search.upper("gr3_12", [4, 4, 5], 6, tmp_path)
    assert entry["result"] == "UNSAT" and entry["lrat_checked"]
    verify.check_upper(entry)
    cnf = tmp_path / "gr3_12_4_4_5_n6.cnf"
    proof = tmp_path / "gr3_12_4_4_5_n6.lrat"
    checker = HERE / "check_lrat.py"

    def run(p: Path) -> int:
        return subprocess.run([sys.executable, str(checker), str(cnf), str(p)],
                              capture_output=True, check=False).returncode

    assert run(proof) == 0
    lines = proof.read_text().splitlines()
    for k, line in enumerate(lines):          # drop one hint of a multi-hint step
        t = line.split()
        if t[1] != "d":
            z = t.index("0", 1)
            if len(t) - z > 3:
                lines[k] = " ".join(t[:z + 1] + t[z + 2:])
                break
    bad = tmp_path / "bad.lrat"
    bad.write_text("\n".join(lines) + "\n")
    assert run(bad) != 0
    trunc = tmp_path / "trunc.lrat"
    trunc.write_text("".join(l + "\n" for l in proof.read_text().splitlines()
                             if l.split()[1] != "0"))
    assert run(trunc) != 0
    # the same cell one vertex lower is satisfiable, and the witness re-verifies
    w = search.lower("gr3_12", [4, 4, 5], 5, tmp_path)
    assert w is not None
    verify.check_lower(w)


def test_controls() -> None:
    for p in sorted((HERE / "controls" / "verify" / "good").glob("*.json")):
        assert verify.main([str(p)]) == 0, p
    for p in sorted((HERE / "controls" / "verify" / "bad").glob("*.json")):
        assert verify.main([str(p)]) != 0, p


def test_recorded_results() -> None:
    assert verify.main([]) == 0
    table = json.loads((HERE / "table3.json").read_text())
    value = {tuple(v["params"]): v["value"] for v in table["values"]}
    assert len(value) == 35
    # monotone in each argument
    for (i, j, k), v in value.items():
        for d in range(3):
            q = [i, j, k]
            q[d] += 1
            q = tuple(sorted(q))
            if q in value:
                assert value[q] >= v


def test_drat_trim_log_covers_every_refutation() -> None:
    """drat_trim_lrat.json has one VERIFIED row, with the recorded CNF and proof hashes, for
    every upper run in the records."""
    log = json.loads((HERE / "drat_trim_lrat.json").read_text())
    assert "2e3b2dc" in log["checker"]
    rows = {(r["record"], r["family"], tuple(r["params"]), r["n"]): r for r in log["runs"]}
    expected = 0
    for name in ("table3.json", "four_colour.json"):
        for run in json.loads((HERE / name).read_text())["runs"]:
            if run["kind"] != "upper":
                continue
            expected += 1
            row = rows[(name, run["family"], tuple(run["params"]), run["n"])]
            assert row["cnf_sha256"] == run["cnf_sha256"]
            assert row["lrat_sha256"] == run["lrat_sha256"]
            assert row["cnf_matches"] and row["proof_matches"]
            assert row["result"] == "VERIFIED"
    assert expected == len(rows) == log["refutations"] == log["verified"] == 361


LRAT_CHECK = os.environ.get("DRAT_TRIM_LRAT_CHECK")


@pytest.mark.skipif(not (HAVE_CADICAL and LRAT_CHECK), reason="needs cadical and DRAT_TRIM_LRAT_CHECK")
def test_drat_trim_check_one(tmp_path: Path) -> None:
    """With DRAT_TRIM_LRAT_CHECK set to drat-trim's lrat-check: one recorded refutation is
    regenerated with its recorded hash and accepted; a proof with a dropped hint is rejected."""
    from problems.chromatic_gallai_ramsey_cliques import drat_trim_check as dtc
    record, run = next(it for it in dtc.upper_runs()
                       if it[1]["family"] == "gr3_12" and it[1]["params"] == [4, 4, 5])
    row = dtc.check_one(record, run, LRAT_CHECK, [], tmp_path)
    assert row["cnf_matches"] and row["proof_matches"] and row["result"] == "VERIFIED"
    entry = search.upper("gr3_12", [4, 4, 5], 6, tmp_path, check=False)
    proof = tmp_path / "gr3_12_4_4_5_n6.lrat"
    lines = proof.read_text().splitlines()
    for k, line in enumerate(lines):
        t = line.split()
        if t[1] != "d":
            z = t.index("0", 1)
            if len(t) - z > 3:
                lines[k] = " ".join(t[:z + 1] + t[z + 2:])
                break
    bad = tmp_path / "bad.lrat"
    bad.write_text("\n".join(lines) + "\n")
    res = subprocess.run([LRAT_CHECK, str(tmp_path / "gr3_12_4_4_5_n6.cnf"), str(bad)],
                         capture_output=True, text=True, check=False)
    assert entry["result"] == "UNSAT" and res.returncode != 0
