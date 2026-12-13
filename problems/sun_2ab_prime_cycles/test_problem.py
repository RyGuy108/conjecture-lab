"""Tests for problems/sun_2ab_prime_cycles: the C search's chains re-check, verify.py accepts the
recorded result and good controls and rejects the bad ones, and the small cases are right."""

from __future__ import annotations

import itertools
from pathlib import Path

from problems.sun_2ab_prime_cycles import search, verify

HERE = Path(__file__).parent


def brute_has_cycle(n: int, s: int) -> bool:
    for p in itertools.permutations(range(2, n + 1)):
        c = [1, *p]
        if all(verify.is_prime(2 * c[k] * c[(k + 1) % n] + s) for k in range(n)):
            return True
    return False


def test_primality_agrees_with_sieve() -> None:
    lim = 200000
    sieve = bytearray([1]) * lim
    sieve[0] = sieve[1] = 0
    for i in range(2, 448):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    assert all(verify.is_prime(m) == bool(sieve[m]) == search.is_prime_small(m) for m in range(lim))
    # strong pseudoprimes at the base-set thresholds are rejected
    assert not any(verify.is_prime(m) for m in verify.PSI[:-1])
    try:
        verify.is_prime(verify.MR_LIMIT)
    except ValueError:
        pass
    else:
        raise AssertionError("inputs beyond the proven range must be refused")


def test_small_cases_brute_force() -> None:
    # minus: every n in 2..8 has a cycle; plus: every n in 1..8 except 4
    assert all(brute_has_cycle(n, -1) for n in range(2, 9))
    assert all(brute_has_cycle(n, 1) == (n != 4) for n in range(2, 9))
    assert verify.no_cycle_brute(4, 1) and not verify.no_cycle_brute(5, 1)


def test_search_chain_reverifies() -> None:
    search.build()
    for sign in (-1, 1):
        rec, fails, _ = search.run(sign, 1, 400)
        assert fails == []
        assert verify.check_version(rec) is None


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    good = sorted((HERE / "controls/verify/good").glob("*.json"))
    bad = sorted((HERE / "controls/verify/bad").glob("*.json"))
    assert good and bad
    for f in good:
        assert verify.main([str(f)]) == 0, f
    for f in bad:
        assert verify.main([str(f)]) != 0, f
