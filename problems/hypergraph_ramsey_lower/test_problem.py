"""Tests for problems/hypergraph_ramsey_lower: the search finds what it reports and verify.py re-checks it."""

from __future__ import annotations

import json
from pathlib import Path

from problems.hypergraph_ramsey_lower import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_verify_controls() -> None:
    good = sorted((HERE / "controls/verify/good").glob("*.json"))
    bad = sorted((HERE / "controls/verify/bad").glob("*.json"))
    assert good and bad
    for path in good:
        assert verify.main([str(path)]) == 0, path
    for path in bad:
        assert verify.main([str(path)]) != 0, path


def test_reduced_check_agrees_with_brute_force() -> None:
    # the {inf,0,1} reduction gives the same verdict as checking every subset, where both run
    for name in ("good/r554_q7.json", "good/r554_q13.json", "good/r554_q23.json",
                 "good/r564_q16.json", "bad/bad_r554_q23_one_class_flipped.json"):
        rec = json.loads((HERE / "controls/verify" / name).read_text())
        assert bool(verify.check(rec)) == bool(verify.check(rec, force_reduced=True)), name


def test_pgl_search_matches_published_list() -> None:
    # arXiv:2611.25143 (Appendix C) lists PGL(2,q) (5,5;4)-colourings at q = 7, 13, 17, 23, 47;
    # among the primes below 50 the search finds exactly these
    sat = [q for q in (7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)
           if search.solve(q, 5, 5, timeout=60, verbose=False)[1] is not None]
    assert sat == [7, 13, 17, 23, 47]


def test_search_record_verifies(tmp_path: Path) -> None:
    status, rec = search.solve(49, 5, 6, timeout=60, verbose=False)
    assert rec is not None, status
    out = tmp_path / "r.json"
    out.write_text(json.dumps(rec))
    assert verify.main([str(out)]) == 0


def test_search3_reproduces_r453_37(tmp_path: Path) -> None:
    # arXiv:2611.25143: a G(37,10)-invariant colouring of the triples of Z_37 with 78 orbits
    from problems.hypergraph_ramsey_lower import search3

    status, rec = search3.solve(37, 10, 0, 4, 5, timeout=120, verbose=False)
    assert rec is not None, status
    assert verify.check(rec) == []
