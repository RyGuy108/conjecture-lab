"""Tests for problems/total_collapse_primes: the C scan's codes agree with full traversal, the lemmas
are sound, verify.py accepts the recorded result and good controls and rejects the bad ones."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from problems.total_collapse_primes import search, verify

HERE = Path(__file__).parent
NAMES = verify.NAMES
# OEIS data below 10^6 (exhaustive there, per the entries), read 2026-12-21
OEIS_BELOW_1E6 = {
    "A401667": [5, 7, 13, 19, 31, 47, 59, 73, 151, 331, 401],
    "A400024": [3, 5, 13, 17, 23, 47, 71, 89, 193, 313, 863, 1103, 1777, 107183],
    "A400025": [2, 11, 73, 1297, 6733, 7393, 658871],
    "A402158": [3, 7, 17, 233, 1373, 1531, 5861, 27427, 52937, 125287],
}


def small_primes(n: int) -> list[int]:
    return [p for p in range(2, n + 1) if all(p % d for d in range(2, int(p**0.5) + 1))]


def test_lemmas_sound_and_explicit() -> None:
    # wherever the search's lemma condition holds, the explicit witness exists and p fails
    for name in NAMES:
        for p in small_primes(4000):
            if p < 5:
                continue
            if verify.lemma_holds(name, p):
                assert verify.lemma_witness(name, p), (name, p)
                assert not verify.collapses(name, p), (name, p)


def test_roots_count() -> None:
    # x^2 - 2 has two roots mod 7 (3^2 = 2) and none mod 5; V9 mod 11 has the roots of V3, V3 +- sqrt3
    assert verify.roots_count([-2, 0, 1], 7) == 2
    assert verify.roots_count([-2, 0, 1], 5) == 0
    for p in (11, 13, 23, 101):
        brute = sum(1 for x in range(p) if sum(c * pow(x, i, p) for i, c in enumerate(verify.V9)) % p == 0)
        assert verify.roots_count(verify.V9, p) == brute


def test_scan_agrees_with_traversal_and_oeis() -> None:
    search.build()
    with tempfile.TemporaryDirectory() as tmp:
        for fam, name in search.FAMS.items():
            codes, terms, escapes, _ = search.run(fam, 5, 30000, Path(tmp))
            plist = [p for p in small_primes(30000) if p >= 5]
            assert len(codes) == len(plist)
            for p, c in zip(plist, codes):
                if p <= 3000:
                    assert verify.collapses(name, p) == (c == 0), (name, p)
            assert search.small_terms(fam) + terms == [t for t in OEIS_BELOW_1E6[name] if t <= 30000]
            esc = {e[0]: e[1] for e in escapes}
            for p, c in zip(plist, codes):
                if c:
                    assert verify.check_cert(name, p, c, esc), (name, p, c)


def test_recorded_result_and_oeis_prefix() -> None:
    assert verify.main([]) == 0
    data = json.loads((HERE / "result.json").read_text())
    for fam in data["families"]:
        assert [t for t in fam["terms"] if t < 10**6] == OEIS_BELOW_1E6[fam["oeis"]]


def test_controls() -> None:
    good = sorted((HERE / "controls" / "verify" / "good").glob("*.json"))
    bad = sorted((HERE / "controls" / "verify" / "bad").glob("*.json"))
    assert good and len(bad) >= 6
    for path in good:
        assert verify.main([str(path)]) == 0, path
    for path in bad:
        assert verify.main([str(path)]) != 0, path
