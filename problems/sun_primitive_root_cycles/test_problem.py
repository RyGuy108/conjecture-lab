"""Tests for problems/sun_primitive_root_cycles: the C search and verify.py agree on small
ranges, verify.py's field arithmetic and searches are sound, and the q = 11, a0 = 2
counterexample to Sun's Conjecture 3.10 holds by brute force."""

from __future__ import annotations

import itertools
import json
from pathlib import Path

import cmath
from fractions import Fraction
from itertools import combinations
from math import gcd

from problems.sun_primitive_root_cycles import search, verify, verify_proof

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


# ---- verify_proof.py (PROOF.md) --------------------------------------------------------

SMARAN_44 = [9, 11, 13, 16, 19, 23, 25, 27, 29, 31, 37, 41, 43, 49, 61, 67, 71, 79, 103, 121, 127,
             151, 169, 181, 211, 241, 271, 331, 361, 421, 463, 547, 571, 631, 661, 841, 991, 1051,
             1471, 1681, 2311, 2731, 3571, 4621]


def test_verify_proof_controls() -> None:
    for p in sorted((HERE / "controls" / "verify_proof" / "good").iterdir()):
        assert verify_proof.main([str(p)]) == 0, p
    for p in sorted((HERE / "controls" / "verify_proof" / "bad").iterdir()):
        assert verify_proof.main([str(p)]) != 0, p


def test_criterion_eps0_reproduces_smaran_list() -> None:
    """With degree phi - 1 and sieve mean delta (a0 not primitive) the per-q criterion leaves
    exactly the 44 prime powers of arXiv:2612.16111, Prop. 5.1."""
    found = [q for q in range(8, 8100) if verify_proof.prime_power(q)
             and not verify_proof.criterion_holds(q, eps=0)]
    assert found == SMARAN_44


def _field_tables(q: int):
    fld = verify_proof.GF(q)
    n = q - 1
    g = next(z for z in range(1, q) if fld.prim[z])
    expo, x = [], 1
    for _ in range(n):
        expo.append(x)
        x = fld.mul(x, g)
    log = {z: t for t, z in enumerate(expo)}
    return fld, expo, log


def test_sieve_weight_b3b() -> None:
    """PROOF.md B3(b): w <= 1_P pointwise, sum w = delta n, and for every a0 != 0 and every
    nontrivial character chi, |sum_u w(a0 + u) chi(u)| <= delta (K sqrt(q) + 1)."""
    for q in (31, 61, 211, 421):
        fld, expo, log = _field_tables(q)
        n = q - 1
        primes = verify_proof.factor(n)
        for size in range(len(primes) + 1):
            for s_set in combinations(primes, size):
                e_set = [p for p in primes if p not in s_set]
                big_delta = 1 - sum(Fraction(1, p) for p in s_set)
                if big_delta <= 0:
                    continue

                def one(z: int, ps) -> int:  # 1_E for E = ps
                    return int(z != 0 and all(log[z] % p != 0 for p in ps))

                w = [sum(one(z, e_set + [p]) for p in s_set) - (len(s_set) - 1) * one(z, e_set)
                     for z in range(q)]
                assert all(w[z] <= int(z != 0 and fld.prim[z]) for z in range(q))
                delta = verify_proof.theta(e_set) * big_delta
                assert sum(w) == delta * n
                k = (2 ** len(e_set) * (Fraction(len(s_set) - 1) / big_delta + 2) - 1 if s_set
                     else Fraction(2 ** len(e_set) - 1))
                bound = float(delta) * (float(k) * q**0.5 + 1) + 1e-9
                for a0 in (1, expo[1], expo[2], q - 1):
                    for j in range(1, n):
                        total = sum(w[fld.add(a0, u)] * cmath.exp(2j * cmath.pi * j * log[u] / n)
                                    for u in range(1, q))
                        assert abs(total) <= bound, (q, s_set, a0, j)


def test_degree_bound_b4() -> None:
    """Every vertex of G(q, a0) has degree >= phi(q - 1) - 1 - [a0 primitive]."""
    for q in (8, 9, 13, 16, 25, 31):
        fld = verify_proof.GF(q)
        phi = sum(fld.prim)
        for a0 in range(1, q):
            for x in range(1, q):
                deg = sum(1 for y in range(1, q) if y != x and fld.prim[fld.add(a0, fld.mul(x, y))])
                assert phi - 1 - int(fld.prim[a0]) <= deg <= phi - int(fld.prim[a0])


def test_zero_shift_in_fields() -> None:
    for q in (8, 9, 16, 27, 32, 49, 64, 81, 128, 97):
        fld, expo, _ = _field_tables(q)
        n = q - 1
        cyc = [expo[t] for t in verify_proof.zero_shift_sequence(n)]
        assert sorted(cyc) == list(range(1, q))
        assert all(fld.prim[fld.mul(cyc[i], cyc[(i + 1) % n])] for i in range(n))
    assert verify_proof.check_zero_shift(400) == []


def test_cycle_search_rejects_non_hamiltonian() -> None:
    """The cycle stage cannot pass on graphs with no Hamilton cycle: q = 7 (a0 != 0) and (11, 2)."""
    for q, a0s in ((7, range(1, 7)), (11, [2])):
        fld, expo, _ = _field_tables(q)
        for a0 in a0s:
            assert not verify_proof.find_and_check_cycle(fld, expo, a0)
    fld, expo, _ = _field_tables(11)
    assert all(verify_proof.find_and_check_cycle(fld, expo, a0) for a0 in range(11) if a0 != 2)
    assert verify_proof.no_cycle_11_2() == []


def test_uniform_margins_are_not_vacuous() -> None:
    """The tail check fails if Q0 is lowered to 7000, so the recorded Q0 = 8100 is doing work."""
    rec = json.loads(verify_proof.RECORDED.read_text())
    assert verify_proof.check_uniform(rec["uniform"]) == []
    low = json.loads(json.dumps(rec["uniform"]))
    low["Q0"] = 7000
    for r in "12345":
        low["rows"][r]["n_lo"] = 6999
    assert verify_proof.check_uniform(low) != []
