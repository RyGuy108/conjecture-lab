"""Tests for problems/constant_weight_codes: the search finds what it reports and verify.py re-checks it."""

from __future__ import annotations

import json
import random
import shutil
from pathlib import Path

import pytest

from problems.constant_weight_codes import search, verify

HERE = Path(__file__).resolve().parent

needs_gcc = pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not installed")


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("q", [4, 8, 9, 16, 25, 27])
def test_finite_fields(q: int) -> None:
    F = search.GF(q)
    r = range(q)
    assert all(F.mul[a][F.inv[a]] == 1 for a in range(1, q))
    assert all(F.mul[a][F.add[b][c]] == F.add[F.mul[a][b]][F.mul[a][c]] for a in r for b in r for c in r)
    assert len({F.power(F.prim, e) for e in range(q - 1)}) == q - 1


@pytest.mark.parametrize("spec", ["pgl:27", "psl:25", "agl:23:11", "diag:13:3:2:rot", "cyc:7,7,7,7",
                                  "diag:13:3:2+shift:26:cyc:2"])
def test_generators_are_permutations(spec: str) -> None:
    for g in search.padded_gens(spec, 28):
        assert sorted(g) == list(range(28))


@needs_gcc
@pytest.mark.parametrize(("n", "d", "w", "spec", "size"), [
    (24, 8, 8, "psl:23", 759),   # Golay octads, A(24,8,8) = 759
    (26, 8, 6, "psl:25", 130),   # S(3,6,26), A(26,8,6) = 130
    (12, 6, 5, "cyc:1", 12),     # A(12,6,5) = 12, no symmetry
    (10, 4, 3, "cyc:1", 13),     # A(10,4,3) = 13
])
def test_search_reproduces_exact_values(n: int, d: int, w: int, spec: str, size: int, tmp_path: Path) -> None:
    out = tmp_path / "c.json"
    assert search.main([str(n), str(d), str(w), spec, "2", "1", str(out)]) == 0
    assert verify.main([str(out)]) == 0
    assert len(json.loads(out.read_text())["codes"][0]["words"]) == size


def test_verify_agrees_with_popcount_check() -> None:
    """verify.py's string comparison agrees with an XOR popcount check on random small codes."""
    rng = random.Random(5)
    n, w, d = 9, 4, 4
    words = [x for x in range(2**n) if bin(x).count("1") == w]
    for _ in range(60):
        code = rng.sample(words, rng.randrange(2, 12))
        ok = all(bin(a ^ b).count("1") >= d for i, a in enumerate(code) for b in code[i + 1:])
        entry = {"n": n, "d": d, "w": w, "claim": f"A({n},{d},{w}) >= {len(code)}", "group": "random", "words": code}
        assert (verify.check_entry(entry) is None) == ok
