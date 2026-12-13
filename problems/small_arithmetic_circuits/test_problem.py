"""Tests for problems/small_arithmetic_circuits: verify.py accepts the record, rejects near misses,
and agrees with the search code's simulator."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.small_arithmetic_circuits import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    for f in sorted((HERE / "controls/verify/good").glob("*.json")):
        assert verify.main([str(f)]) == 0, f
    for f in sorted((HERE / "controls/verify/bad").glob("*.json")):
        assert verify.main([str(f)]) != 0, f


def test_recorded_circuits_match_search_simulator() -> None:
    data = json.loads((HERE / "result.json").read_text())
    for e in data["circuits"]:
        ins, gates, outs = search.parse_ckt(e["ckt"])
        got, _, _ = search.simulate(ins, gates, outs)
        want = search.spec(e["family"], e["n"])
        assert got in (want, want[::-1])
        assert len(gates) == e["size"]


def test_circuit_files_match_result() -> None:
    data = json.loads((HERE / "result.json").read_text())
    for e in data["circuits"]:
        f = HERE / "circuits" / f"{e['family']}{e['n']}_size{e['size']}.ckt"
        assert f.read_text() == e["ckt"]


def test_search_removes_a_redundant_gate() -> None:
    pytest.importorskip("pysat")
    # full adder whose carry is a wasteful 5-gate majority (a 4-gate one exists)
    text = "3 7 2\nx1 x2 x3\na x1 x2 0110\ns a x3 0110\nb x1 x2 0001\nc x1 x3 0001\nd x2 x3 0001\ne b c 0111\nf e d 0111\ns f\n"
    ins, gates, outs = search.parse_ckt(text)
    circ = search.Circ(ins, gates, outs)
    search.EXP = search.spec("sum", 3)
    got, val, full = circ.sim()
    assert got == search.EXP
    import random
    rng = random.Random(0)
    best = circ.size()
    for _ in range(40):
        for S in search.windows(circ, rng.randint(3, 6), rng, tries=5):
            res = search.try_window(circ, S, val, full, 100000, rng)
            if res:
                c2 = search.substitute(circ, S, res[0], res[1], res[2], "t")
                g2, v2, _ = c2.sim()
                assert g2 == search.EXP
                if c2.size() < circ.size():
                    circ, val = c2, v2
            break
    assert circ.size() < 7  # the 3-gate majority is re-synthesised smaller


def test_restrict_fixes_an_input() -> None:
    from problems.small_arithmetic_circuits import restrict

    # fixing one input of the published SORT_5 to 0 gives SORT_4 after dropping the constant output
    text = (HERE / "controls/verify/good/published_small.json").read_text()
    sort5 = [e for e in json.loads(text)["circuits"] if e["family"] == "sort"][0]["ckt"]
    ins, gates, outs = search.parse_ckt(sort5)
    want = search.spec("sort", 4)
    ok = False
    for keep in (outs[:-1], outs[1:]):
        try:
            out = restrict.restrict(ins, gates, outs, {ins[0]: 0}, keep)
        except SystemExit:
            continue
        ins2, gates2, outs2 = search.parse_ckt(out)
        got, _, _ = search.simulate(ins2, gates2, outs2)
        if got in (want, want[::-1]) and len(gates2) < len(gates):
            ok = True
    assert ok


def test_start_circuits_compute_their_functions() -> None:
    for f, fam, n in [("maj13_size42_from_maj15.ckt", "maj", 13), ("sort16_size82_session1.ckt", "sort", 16)]:
        ins, gates, outs = search.parse_ckt((HERE / "circuits/start" / f).read_text())
        got, _, _ = search.simulate(ins, gates, outs)
        want = search.spec(fam, n)
        assert got in (want, want[::-1])
