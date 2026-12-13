"""Tests for problems/fractran_bbf24: search and verify agree; verify can fail."""

from __future__ import annotations

import json
from itertools import product
from pathlib import Path

from problems.fractran_bbf24 import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_recorded_result_is_what_search_writes() -> None:
    assert json.loads((HERE / "result.json").read_text()) == search.record()


def test_macro_maps_agree() -> None:
    for n in range(0, 60):
        for e in range(0, 60):
            assert search.slow_macro(n, e) == verify.next_ne(n, e)


def test_halting_checker_on_small_programs() -> None:
    # [3/2, 1/3]: 2 -> 3 -> 1, then no rule applies.
    assert verify.check_halt({"program": "[3/2, 1/3]", "steps": 2, "final": 1})
    assert not verify.check_halt({"program": "[3/2, 1/3]", "steps": 1, "final": 3})
    assert not verify.check_halt({"program": "[3/2, 1/3]", "steps": 3, "final": 1})


def test_search_parse_matches_integer_semantics() -> None:
    num, den = search.parse(search.SLOW)
    v, s = [1] + [0] * (len(num[0]) - 1), 2
    prog = verify.rules(search.SLOW)
    for _ in range(2000):
        a, b = search.step(v, num, den), verify.fire(s, prog)
        assert a is not None and b is not None and a[0] == b[0]
        v, s = a[1], b[1]
        assert s == 2 ** v[0] * 3 ** v[1] * 5 ** v[2] * 7 ** v[3] * 11 ** v[4]


def test_verify_rejects_bad_controls() -> None:
    bad = sorted((HERE / "controls" / "verify" / "bad").glob("*.json"))
    assert bad
    for path in bad:
        assert verify.main([str(path)]) == 1, path.name


def test_verify_accepts_good_controls() -> None:
    good = sorted((HERE / "controls" / "verify" / "good").glob("*.json"))
    assert good
    for path in good:
        assert verify.main([str(path)]) == 0, path.name


def test_slow_steps_matches_simulation() -> None:
    prog = verify.rules(search.SLOW)
    for n in range(25):
        for e in range(25):
            s, t = 2 * 5**n * 11**e, 0
            while (r := verify.fire(s, prog)) is not None:
                s, t = r[1], t + 1
                if r[0] == 5:
                    break
            assert t == search.slow_steps(n, e)


def test_symbolic_check_rejects_an_extra_loop_iteration() -> None:
    lem = search.macro_lemma()
    vec = verify.rule_vectors(lem["program"])
    for case in lem["cases"]:
        assert verify.check_case(case, vec), case["name"]
        bad = json.loads(json.dumps(case))
        blk, k = bad["trace"][0]
        bad["trace"][0] = [blk, verify.f_add(k, {"1": 1})]
        bad["steps"] = verify.f_add(bad["steps"], {"1": len(blk)})
        assert not verify.check_case(bad, vec), case["name"]


def test_coverage_leaves_lie_in_their_cases_by_brute_force() -> None:
    lem = search.macro_lemma()
    cases, leaves = lem["cases"], []

    def walk(fam, node):
        if node == "leaf":
            leaves.append(fam)
            return
        for k, nd in zip(verify.children(fam, node["split"]), node["kids"]):
            walk(k, nd)

    walk(({"x": 1}, {"y": 1}), lem["coverage"])
    assert len(leaves) >= 15
    for fam in leaves:
        ps = sorted({k for f in fam for k in f if k != "1"})
        for vals in product(range(6), repeat=len(ps)):
            val = dict(zip(ps, vals))
            n, e = verify.ev(fam[0], val), verify.ev(fam[1], val)
            assert verify.case_map(cases, n, e) is not None, (fam, n, e)


def test_mod7_invariant_by_brute_force() -> None:
    for n in range(150):
        for e in range(450):
            if (e - n * (n + 2)) % 7:
                continue
            nxt = verify.next_ne(n, e)
            if nxt is None:
                assert n % 7 == 5
            else:
                assert (nxt[1] - nxt[0] * (nxt[0] + 2)) % 7 == 0
