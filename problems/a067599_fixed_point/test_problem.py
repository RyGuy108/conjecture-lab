"""Tests for problems/a067599_fixed_point: a(n) matches OEIS A067599, the equation solvers find
planted solutions, and verify.py accepts the recorded result and good controls and rejects the
bad ones."""

from __future__ import annotations

import json
from pathlib import Path

from problems.a067599_fixed_point import search, verify

HERE = Path(__file__).parent

# OEIS A067599, n = 2..30.
OEIS = [21, 31, 22, 51, 2131, 71, 23, 32, 2151, 111, 2231, 131, 2171, 3151, 24, 171, 2132, 191,
        2251, 3171, 21111, 231, 2331, 52, 21131, 33, 2271, 291, 213151]


def test_a_matches_oeis() -> None:
    assert [search.a(n) for n in range(2, 31)] == OEIS


def test_encodings_agree() -> None:
    spf = search.spf_sieve(5000)
    for m in range(2, 5001):
        fac = search.factor(m, spf)
        assert search.encode(fac) == verify.encode_from(fac) == search.a(m)


def test_known_non_fixed_points() -> None:
    assert search.a(31) == search.a(177147) == 311
    # Davis's fixed point of the Conway encoding (A080670) is not one here.
    n = 13532385396179
    assert n == 13 * 53**2 * 3853 * 96179
    assert search.a(n) != n


def planted_e2() -> tuple[int, int, int, int]:
    """m, c, P, e with m*P^e = c*10^(L+l) + P*10^l + e for P = 101, e = 2 (c need not be a(m))."""
    P, e = 101, 2
    mod = 10**4  # 10^(L + l) with L = 3, l = 1
    rhs_low = (P * 10 + e) % mod
    m = rhs_low * pow(P * P, -1, mod) % mod + mod
    c = (m * P * P - P * 10 - e) // mod
    assert m * P**e == c * mod + P * 10 + e and c > 0
    return m, c, P, e


def test_solvers_find_planted_solution() -> None:
    m, c, P, e = planted_e2()
    assert P in search.solve_e_ge2(m, c, 2, e)
    assert verify.no_solution_ge2(m, c, 2, e) is False
    assert verify.no_solution_ge2(m, c + 1, 2, e) is True


def test_iroot() -> None:
    for x in [0, 1, 2, 7, 8, 9, 10**30 + 7, 3**40]:
        for k in (1, 2, 3, 5):
            r = verify.iroot(x, k)
            assert r**k <= x < (r + 1) ** k


def test_prime_proved() -> None:
    assert verify.prime_proved(96179) and not verify.prime_proved(21)
    assert verify.prime_proved(10**12 + 39) and not verify.prime_proved(10**12 + 41)
    assert search.is_prime(10**12 + 39) and not search.is_prime(10**12 + 41)


def test_small_scan_agrees() -> None:
    res = search.scan(20000, 24)
    good = json.loads((HERE / "controls/verify/good/empty_m20000.json").read_text())
    assert res["witnesses"] == [] and res["e2_pairs"] == good["e2_pairs"]


def test_controls() -> None:
    for f in sorted((HERE / "controls/verify/good").glob("*.json")):
        assert verify.main([str(f)]) == 0, f
    for f in sorted((HERE / "controls/verify/bad").glob("*.json")):
        assert verify.main([str(f)]) != 0, f


def test_e1_window_is_necessary() -> None:
    for c in range(1, 60):
        for D in range(1, 7000):
            for L in range(1, 5):
                N = c * 10 ** (L + 1) + 1
                if N % D == 0 and verify.ndigits(N // D) == L:
                    assert 10 * c < D <= 100 * c + 1


def test_e1_candidates_below_1e7_are_composite() -> None:
    # The only (m, L) with m <= 10^7, L <= 400 giving an integral L-digit P > maxprime(m).
    m, c = 2401, 74  # 2401 = 7^4, a(2401) = 74
    assert search.a(m) == c
    for L in (136, 335):
        N = c * 10 ** (L + 1) + 1
        assert N % (m - 10) == 0
        P = N // (m - 10)
        assert verify.ndigits(P) == L
        assert verify.composite_proved(P)
