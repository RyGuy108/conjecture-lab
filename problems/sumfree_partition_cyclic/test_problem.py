"""Tests for problems/sumfree_partition_cyclic: verify.py re-checks the witnesses and rejects
near misses, verify_upper.py rebuilds the refuted CNFs, the two CNF builders agree, and the CNF
is satisfied by every good colouring (so UNSAT is a sound upper bound). No solver needed."""

from __future__ import annotations

import itertools
import json
import random
from pathlib import Path

import pytest

from problems.sumfree_partition_cyclic import search, verify, verify_upper

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_verify_upper_accepts_recorded_runs() -> None:
    assert verify_upper.main([str(HERE / "upper_bounds.json")]) == 0


@pytest.mark.parametrize("stem", ["verify", "verify_upper"])
def test_controls(stem: str) -> None:
    mod = {"verify": verify, "verify_upper": verify_upper}[stem]
    good = sorted((HERE / "controls" / stem / "good").glob("*.json"))
    bad = sorted((HERE / "controls" / stem / "bad").glob("*.json"))
    assert good and bad
    for path in good:
        assert mod.main([str(path)]) == 0, path.name
    for path in bad:
        assert mod.main([str(path)]) == 1, path.name


def good_colouring(n: int, colour: tuple[int, ...], k: int) -> bool:
    """colour[i - 1] in 0..k is the colour of i, k meaning unused. Brute force over triples."""
    for x, y in itertools.product(range(1, n), repeat=2):
        z = (x + y) % n
        if z and colour[x - 1] == colour[y - 1] == colour[z - 1] < k:
            return False
    return True


def brute(n: int, k: int) -> int:
    return max(
        sum(c < k for c in col)
        for col in itertools.product(range(k + 1), repeat=n - 1)
        if good_colouring(n, col, k)
    )


@pytest.mark.parametrize("k", [2, 3])
def test_brute_force_matches_published(k: int) -> None:
    for n in range(2, 9 if k == 3 else 11):
        assert brute(n, k) == verify.published(k, n)


def test_verify_matches_brute_force_on_random_entries() -> None:
    rng = random.Random(7)
    for _ in range(500):
        k = rng.choice([2, 3])
        n = rng.randint(42, 60)  # beyond the published range, so only goodness is tested
        col = tuple(rng.randrange(k + 1) for _ in range(n - 1))
        classes = [[i for i in range(1, n) if col[i - 1] == c] for c in range(k)]
        entry = {"k": k, "n": n, "value": sum(map(len, classes)), "classes": classes}
        assert (verify.check_entry(entry) is None) == good_colouring(n, col, k)


@pytest.mark.parametrize("n,k,m", [(2, 2, 1), (5, 2, 4), (6, 2, 5), (15, 3, 14), (26, 2, 18), (41, 3, 37), (44, 2, 34)])
def test_builders_agree(n: int, k: int, m: int) -> None:
    nvars, clauses = search.build_cnf(n, k, m)
    count, text = verify_upper.rebuild(n, k, m)
    assert count == len(clauses)
    assert text == search.dimacs(nvars, clauses)


def assignment(n: int, k: int, m: int, col: tuple[int, ...]) -> dict[int, bool]:
    """The model described in verify_upper.py's soundness argument."""
    big = n - 1
    firsts = sorted({min(i for i in range(1, n) if col[i - 1] == c) for c in set(col) if c < k})
    rename = {col[f - 1]: r for r, f in enumerate(firsts)}
    val: dict[int, bool] = {}
    for i in range(1, n):
        for c in range(k):
            val[k * (i - 1) + c + 1] = col[i - 1] < k and rename[col[i - 1]] == c
        val[k * big + i] = col[i - 1] < k
    cap = big - m
    base = k * big + big
    for i in range(1, big + 1):
        false_so_far = sum(col[j - 1] == k for j in range(1, i + 1))
        for j in range(1, cap + 1):
            val[base + (i - 1) * cap + j] = false_so_far >= j
    return val


def test_good_colourings_satisfy_the_cnf() -> None:
    rng = random.Random(3)
    checked = 0
    for n, k in [(7, 2), (9, 2), (8, 3), (10, 3), (12, 3)]:
        target = verify.published(k, n)
        tries = 0
        while tries < 20000 and checked < 400:
            tries += 1
            col = tuple(rng.randrange(k + 1) for _ in range(n - 1))
            size = sum(c < k for c in col)
            if size < target - 1 or not good_colouring(n, col, k):
                continue
            m = size  # every good colouring of size m must satisfy the CNF for m
            _, clauses = search.build_cnf(n, k, m)
            val = assignment(n, k, m, col)
            assert all(any(val[abs(l)] == (l > 0) for l in cl) for cl in clauses)
            checked += 1
    assert checked > 20


def test_recorded_runs_cover_new_terms() -> None:
    runs = {(r["k"], r["n"]) for r in json.loads((HERE / "upper_bounds.json").read_text())["runs"]}
    wit = {(r["k"], r["n"]): r["value"] for r in json.loads((HERE / "result.json").read_text())["witnesses"]}
    for (k, n), value in wit.items():
        if verify.published(k, n) is None:
            assert value == n - 1 or (k, n) in runs, (k, n)


def max_sum_free(n: int) -> int:
    """A211316(n), the largest sum-free subset of Z/nZ (formula on that OEIS entry)."""
    for p in range(2, n + 1):
        if n % p == 0 and all(p % q for q in range(2, p)) and p % 3 == 2:
            return n * (p + 1) // (3 * p)
    return n // 3 if n % 3 == 0 else (n - 1) // 3


def test_odd_k2_terms_match_published_formula() -> None:
    # A396815 comment: a(n) = 2 * A211316(n) for odd n.
    rows = json.loads((HERE / "result.json").read_text())["witnesses"]
    odd = [r for r in rows if r["k"] == 2 and r["n"] % 2]
    assert len(odd) >= 30
    for r in odd:
        assert r["value"] == 2 * max_sum_free(r["n"]), r["n"]
