"""Tests for problems/sun_primitive_root_cycles: the C search and verify.py agree on small
ranges, verify.py's field arithmetic and searches are sound, and the q = 11, a0 = 2
counterexample to Sun's Conjecture 3.10 holds by brute force."""

from __future__ import annotations

import itertools
import json
from pathlib import Path

from problems.sun_primitive_root_cycles import search, verify

HERE = Path(__file__).resolve().parent


def test_counterexample_by_brute_force() -> None:
    q, a0 = 11, 2
    prim = {z for z in range(1, q) if len({pow(z, k, q) for k in range(1, q)}) == q - 1}
    assert prim == {2, 6, 7, 8}
    for rest in itertools.permutations(range(2, q)):
        c = (1, *rest)
        assert not all((a0 + c[i] * c[(i + 1) % (q - 1)]) % q in prim for i in range(q - 1))


def test_sun_example_q11_a0_minus1() -> None:
    """Sun's Remark: (1,9,2,4,5,8,10,3,6,7) has all i_k i_{k+1} - 1 primitive mod 11."""
    fld = verify.Field(11)
    vs, arc, _ = verify.instance("F", fld, 10)
    cyc = [vs.index(x) for x in (1, 9, 2, 4, 5, 8, 10, 3, 6, 7)]
    assert verify.check_cycle(cyc, arc, len(vs))


def test_field_arithmetic_prime_powers() -> None:
    for q in (8, 9, 16, 25, 27, 32, 49, 64, 81):
        fld = verify.Field(q)
        elems = range(q)
        # multiplicative group is cyclic of order q - 1 and phi(q-1) generators
        phi = sum(1 for j in range(1, q) if verify.gcd(j, q - 1) == 1)
        assert sum(fld.prim) == phi
        # distributivity and associativity on a sample
        for a, b, c in itertools.islice(itertools.product(elems, repeat=3), 0, None, max(1, q**3 // 400)):
            assert fld.mul(a, fld.add(b, c)) == fld.add(fld.mul(a, b), fld.mul(a, c))
            assert fld.mul(fld.mul(a, b), c) == fld.mul(a, fld.mul(b, c))
        assert all(fld.power(x, q - 1) == 1 for x in range(1, q))


def test_heuristics_agree_with_exhaustive() -> None:
    for fam, q, a0 in [("F", 13, 0), ("F", 16, 5), ("F", 17, 3), ("S", 29, 0), ("D", 29, 0), ("K", 31, 0)]:
        vs, arc, sym = verify.instance(fam, verify.Field(q), a0)
        n = len(vs)
        cyc = verify.find_cycle(n, arc, sym, seed=1)
        assert cyc is not None and verify.check_cycle(cyc, arc, n)
        assert verify.exhaustive(n, arc) is not None


def test_c_search_matches_python_on_small_ranges() -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        exe = search.build(Path(tmp))
        for fam, (lo, hi) in search.QUICK_RANGES.items():
            r = search.run_family(exe, fam, lo, hi)
            assert not r["unresolved"]
            rec = {"lo": lo, "hi": hi, "no_cycle": r["no_cycle"]}
            assert verify.check_family(fam, rec) == []


def test_recorded_result_is_consistent_with_evidence() -> None:
    rec = json.loads(verify.RECORDED.read_text())
    for fam, f in rec["families"].items():
        e = rec["search_evidence"][fam]
        assert e["lo"] <= f["lo"] and f["hi"] <= e["hi"] and not e["unresolved"]
        assert e["found"] + len(e["no_cycle"]) == e["instances"]


def test_controls() -> None:
    for p in sorted((HERE / "controls" / "verify" / "good").iterdir()):
        assert verify.main([str(p)]) == 0, p
    for p in sorted((HERE / "controls" / "verify" / "bad").iterdir()):
        assert verify.main([str(p)]) != 0, p
