"""Tests for problems/a083753_palindrome_divisors: verify.py's arithmetic and enumerations match
brute force, the shape lemma holds on small palindromes, the C programs agree with Python, and
verify.py accepts the recorded result and good controls and rejects the bad ones."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from problems.a083753_palindrome_divisors import search, verify

HERE = Path(__file__).parent

# OEIS A083753, n = 1..45 (data as of 2026-12-21; zeros at n = 7, 11, ... are conditional).
OEIS = [1, 2, 4, 6, 14641, 44, 0, 66, 484, 272, 0, 414, 0, 2912192, 44944, 616, 0, 252, 0, 2992,
        0, 2532352, 0, 4004, 10004000600040001, 2977792, 1002001, 2112, 0, 63536, 0, 4224, 0,
        44356665344, 0, 2772, 0, 6564989894656, 0, 42224, 0, 6336, 0, 4015104, 698896]


def tau_brute(n: int) -> int:
    return sum(1 for d in range(1, n + 1) if n % d == 0)


def test_tau_matches_brute_force() -> None:
    for n in range(1, 3000):
        assert verify.tau(n) == tau_brute(n)
    for n in (2**61 - 1, (2**31 - 1) ** 2, 10**18 + 9, 999999000001 * 1000003):
        f = verify.factor(n)
        prod = 1
        for p, e in f.items():
            assert verify.is_prime(p)
            prod *= p**e
        assert prod == n


def test_oeis_values_below_1e14_reproduced() -> None:
    first: dict[int, int] = {}
    for p in verify.pal_list(10**7):
        first.setdefault(verify.tau(p), p)
    for n, a in enumerate(OEIS, start=1):
        if 0 < a < 10**7:
            assert first[n] == a
    # the recorded C scan (<= 14 digits) gives every nonzero OEIS value below 10^14 and nothing
    # smaller for the zeros
    c: dict[int, int] = {}
    for line in (HERE / "data/paltau_L1_14.txt").read_text().split("\n"):
        w = line.split()
        if len(w) == 3 and w[0] != "count":
            c.setdefault(int(w[1]), int(w[2]))
    for n, a in enumerate(OEIS, start=1):
        if 0 < a < 10**14:
            assert c[n] == a
        else:
            assert n not in c


def test_pals_divisible_matches_brute_force() -> None:
    pals = verify.pal_list(10**7)
    for m in (1, 2, 3, 7, 8, 16, 25, 48, 121, 125, 243, 625, 1024, 7**5, 2**17):
        assert sorted(verify.pals_divisible(m, 10**7)) == [p for p in pals if p % m == 0]


def test_shape_lemma_on_small_palindromes() -> None:
    pals = verify.pal_list(10**6)
    taus = {p: verify.tau(p) for p in pals}
    for n in range(46, 101):
        pairs = verify.shape_pairs(n, 10**6)
        for p in pals:
            if taus[p] == n:
                assert any(p % (q**t) == 0 for t, b in pairs for q in verify.primes_upto(b)), (n, p)


def test_c_programs_match_python() -> None:
    if shutil.which("gcc") is None:
        return
    with tempfile.TemporaryDirectory() as t:
        exe = search.build(Path(t))
        pals = verify.pal_list(10**9)
        for q, e in ((2, 9), (3, 6), (5, 5), (7, 4)):
            out = subprocess.run([str(exe["palmod"]), str(q), str(e), "1", "9", "48", "60"],
                                 capture_output=True, text=True, check=True).stdout
            counts = {int(w[1]): int(w[2]) for w in (x.split() for x in out.split("\n")) if w and w[0] == "count"}
            for L in range(1, 10):
                assert counts[L] == sum(1 for p in pals if len(str(p)) == L and p % q**e == 0)
        out = subprocess.run([str(exe["palsq"]), "1", "15"], capture_output=True, text=True, check=True).stdout
        small = [int(w[3]) for w in (x.split() for x in out.split("\n")) if w and w[0] == "sq" and int(w[1]) <= 9]
        assert small == [x * x for x in range(1, 31623) if verify.is_pal(x * x)]


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    for f in sorted((HERE / "controls/verify/good").glob("*.json")):
        assert verify.main([str(f)]) == 0, f
    for f in sorted((HERE / "controls/verify/bad").glob("*.json")):
        assert verify.main([str(f)]) != 0, f
