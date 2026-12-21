"""Tests for problems/a182510_xor_zeros: the reference recurrence matches OEIS A182510, the C scan
matches it, the structural lemmas hold on a range, and verify.py accepts the recorded result and the
good controls and rejects the bad ones."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from problems.a182510_xor_zeros import search, verify

HERE = Path(__file__).parent

# OEIS A182510 data, n = 0..62.
OEIS = [0, 1, 3, -1, -8, -2, 0, 9, 1, -1, -12, 0, 24, 21, 3, -9, -28, -2, 8, 29, 1, -9, -32, 0, 56,
        33, 3, -9, -24, -2, -8, -23, -47, 7, 84, 112, 0, -75, -109, -1, 68, 110, 0, -67, -111, -1,
        64, 112, 0, -63, -13, -1, -40, -18, 0, 73, 113, -1, -172, -144, -8, 85, 115]


def test_terms_match_oeis() -> None:
    assert search.terms(62) == OEIS


def test_lemmas_on_range() -> None:
    a = search.terms(200000)
    for n in range(2, len(a)):
        e = n - 2 * (a[n - 1] & n)  # x XOR n = x + n - 2 (x AND n)
        assert a[n] == a[n - 1] - a[n - 2] + e and -n <= e <= n
    for n in range(len(a) - 3):
        assert abs(a[n + 3] + a[n]) <= 2 * n + 5
        assert a[n] % 2 == (0, 1, 1, 1, 0, 0)[n % 6]
    assert [n for n, x in enumerate(a) if x == 0] == [0, 6, 11, 23, 36, 42, 48, 54]


def states_from_terms(a: list[int], ns: list[int]) -> list[list[int]]:
    out, pos, neg, zer, last, lo, hi = [], 0, 0, 0, 0, 0, 0
    want = set(ns)
    for n, x in enumerate(a):
        pos += x > 0
        neg += x < 0
        zer += x == 0
        d = pos - neg
        last = n if d <= 0 else last
        lo, hi = min(lo, d), max(hi, d)
        if n in want:
            out.append([n, a[n - 1], x, pos, neg, zer, last, lo, hi])
    return out


def test_c_scan_matches_python() -> None:
    if shutil.which("gcc") is None:
        return
    exe = search.build()
    out = subprocess.run([str(exe), *search.START, "30000", "7000", "13"], capture_output=True, text=True, check=True).stdout
    zeros, states = search.parse(out.splitlines())
    a = search.terms(30000)
    assert zeros == [0, 6, 11, 23, 36, 42, 48, 54]
    assert states == states_from_terms(a, [s[0] for s in states])
    assert [s[0] for s in states] == [7000, 7013, 14000, 14013, 21000, 21013, 28000, 28013, 30000]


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


def test_segment_mode_on_control() -> None:
    f = HERE / "controls/verify/good/n_5500000.json"
    assert verify.main(["--segment", "2", str(f)]) == 0
    assert verify.main(["--segment", "1", str(f)]) == 0
