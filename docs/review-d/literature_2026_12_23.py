"""Checks behind the literature notes of 2026-12-23 (integers only, standard library only).

    python3 docs/review-d/literature_2026_12_23.py

1. The universal cycles printed in M. Lanius's honors thesis (Wellesley College, 2012), typed in.
2. Debski and Lonc, Graphs Combin. 32 (2016): how many k-subsets are not "awesome" (p. 2326), and the
   length C(n,k) + (k-1)(s+1) of the string behind inequality (3) (p. 2327), against the recorded lengths.
3. S. Ranto, Des. Codes Cryptogr. 60 (2011), Table 2 (pp. 88-89): the linear codes of lengths 9 to 12,
   and whether one word can be removed. For all linear [9,4] and [10,4] codes see the .c file of the same name.
4. A. Sidorenko, Graphs Combin. 11 (1995), Construction 9 (p. 195): sizes for n = 8..20 and the property
   that every 7 points contain a block; and inequality (37) (p. 194) for T(n,6,4), n = 17..20.
Exit 0 if every result is the one quoted in the problem folders.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from itertools import combinations, product
from math import comb
from pathlib import Path

PROBLEMS = Path(__file__).resolve().parents[2] / "problems"

LANIUS = {
    (8, 3, "p. 6"): "23415741684125634561278347856724678123572367135824581368",
    (8, 3, "p. 10"): "34563412561287123571467856713581368145823748376247524862",
    (9, 2, "p. 49"): "146258279357368478349569245167189123",
    (11, 4, "p. 51"): """14368 11 7169 10 7168 11 235791358 11 1369 11 1356 10 1378 10 1
        357 11 28 10 7 11 2367 11 10 359 11 10 36712358 10 2356923 10 7
        9 11 4 10 792354123 10 11 1258 11 925871259 10 1268 10 125
        6 11 1279 11 12384723891247 10 124896 11 4857 11 10 157 11 48
        9 10 5726 10 5789 10 248 11 12467 11 245671459 11 146 10 11 9
        2678914786 10 4789 11 10 189 11 378926 10 11 1458 10 145682457 10 3
        48 11 10 3456918569 10 456 11 8 10 56 11 7956 11 345893467934
        579245 10 11 2439 11 2463 10 2469123689 10 368573681439 10 1437 11""",
}


def symbols(text: str) -> list[int]:
    return [x for word in text.split() for x in ([int(word)] if word in ("10", "11") else map(int, word))]


def is_universal_cycle(cycle: list[int], n: int, k: int) -> bool:
    size = len(cycle)
    windows = {frozenset(cycle[(i + j) % size] for j in range(k)) for i in range(size)}
    return set(cycle) == set(range(1, n + 1)) and size == comb(n, k) == sum(len(w) == k for w in windows)


def not_awesome(n: int, k: int) -> int:
    """k-subsets of a circle of n points in which no gap greater than 1 occurs exactly once."""
    count = 0
    for s in combinations(range(n), k):
        gaps = Counter([b - a for a, b in zip(s, s[1:])] + [n + s[0] - s[-1]])
        count += not any(g > 1 and c == 1 for g, c in gaps.items())
    return count


# (r, n): dimension and columns of A, where (A | I) is the parity-check matrix. The row (3, 12) prints
# seven columns for dimension 6; the code is 3-identifying only when the last one, 32, is left out.
RANTO = {
    (2, 9): (5, "3 5 10 12 15"), (3, 9): (4, "3 12 21 26"), (3, 10): (5, "3 3 12 21 26"),
    (3, 11): (6, "30 6 27 23 15 17"), (3, 12): (6, "0 3 13 22 39 56"), (4, 9): (4, "3 5 10 12"),
    (4, 10): (4, "3 12 21 26"), (4, 11): (5, "29 3 6 25 21"), (4, 12): (5, "57 79 24 91 47"),
    (5, 11): (5, "39 51 2 19 20"), (5, 12): (5, "0 3 28 45 54"),
}


def linear_code(n: int, k: int, columns: str) -> list[int]:
    words = []
    for bits in product((0, 1), repeat=k):
        word = sum(b << (n - 1 - i) for i, b in enumerate(bits))
        for b, column in zip(bits, map(int, columns.split())):
            word ^= b * column
        words.append(word)
    return words


def identifying(code: list[int], n: int, r: int) -> bool:
    sets = {sum(1 << i for i, c in enumerate(code) if (x ^ c).bit_count() <= r) for x in range(1 << n)}
    return 0 not in sets and len(sets) == 1 << n


def sidorenko_blocks(n: int) -> set[tuple[int, ...]]:
    """Construction 9: eight groups (i, j, k), as equal as possible."""
    groups = list(product((0, 1), repeat=3))
    where = [g for t, g in enumerate(groups) for _ in range((n + t) // 8)]

    def block(q: tuple[int, ...]) -> bool:
        c = Counter(where[x] for x in q)
        by_size = sorted(c, key=lambda g: -c[g])
        shape = [c[g] for g in by_size]
        if shape == [4]:
            return True
        if shape == [3, 1]:
            a, b = by_size
            return b[1] != a[1] and b[2] == a[2]
        if shape == [2, 1, 1]:
            a, b, d = by_size
            return b[2] == d[2] != a[2] and b[1] == d[1] and b[0] != d[0]
        return len({g[2] for g in by_size}) == 1  # shapes 2+2 and 1+1+1+1

    return {q for q in combinations(range(n), 4) if block(q)}


def free_seven(n: int, blocks: set[tuple[int, ...]], chosen: tuple[int, ...] = ()) -> bool:
    """Whether some 7 points contain no block."""
    if len(chosen) == 7:
        return True
    start = chosen[-1] + 1 if chosen else 0
    return any(
        all(t + (x,) not in blocks for t in combinations(chosen, 3)) and free_seven(n, blocks, chosen + (x,))
        for x in range(start, n)
    )


def even_squares(rows: list[list[int]]) -> int:
    """2x2 submatrices with an even number of ones."""
    total = 0
    for a, b in combinations(rows, 2):
        differ = sum(x != y for x, y in zip(a, b))
        total += comb(differ, 2) + comb(len(a) - differ, 2)
    return total


def least_even_squares(rows: int, columns: int) -> int:
    """A lower bound for even_squares over all 0-1 matrices of this size."""
    half = columns // 2
    return max(comb(rows, 2) * (comb(half, 2) + comb(columns - half, 2)), 0)


def inequality_37(a: int, b: int, c: int) -> tuple[int, int]:
    """The right-hand side for groups of sizes a, b, c: with rows of a Hadamard matrix (a <= 8), and a lower bound."""
    hadamard = [[(i & j).bit_count() % 2 for j in range(8)] for i in range(8)]
    fixed = comb(a, 4) + comb(b, 4) + comb(c, 4) + comb(b, 2) * comb(c, 2)
    low = fixed + sum(max(least_even_squares(x, a), least_even_squares(a, x)) for x in (b, c))
    if max(a, b, c) > 8:
        return 10**9, low
    return fixed + sum(even_squares([row[:a] for row in hadamard[:x]]) for x in (b, c)), low


def main() -> int:
    ok = True

    def report(good: bool, text: str) -> None:
        nonlocal ok
        ok &= good
        print("ok  " if good else "BAD ", text)

    for (n, k, page), text in LANIUS.items():
        report(is_universal_cycle(symbols(text), n, k), f"Lanius 2012, {page}: a universal cycle for ({n},{k})")

    entries = json.loads((PROBLEMS / "k_subset_superstrings/result.json").read_text(encoding="utf-8"))["entries"]
    ties = {}
    for e in entries:
        n, k = e["n"], e["k"]
        s = not_awesome(n, k)
        length = comb(n, k) + (k - 1) * (s + 1)
        if length <= e["length"]:
            ties[n, k] = (s, length)
    report(ties == {(9, 4): (0, 129), (10, 5): (2, 264), (11, 4): (0, 333)},
           f"Debski-Lonc 2016, (3): no longer than the recorded string only for {ties} (pair: (s, length))")

    removable = []
    for (r, n), (k, columns) in RANTO.items():
        code = linear_code(n, k, columns)
        report(len(set(code)) == 1 << k and identifying(code, n, r), f"Ranto 2011, Table 2: r = {r}, n = {n}, {1 << k} words")
        # one word is as good as another in a linear code, so remove the zero word
        if identifying([c for c in code if c], n, r):
            removable.append((r, n))
    report(removable == [(3, 10), (4, 9), (5, 11)], f"one word can be removed only for (r, n) in {removable}")
    for n, columns in ((9, RANTO[3, 9][1]), (10, RANTO[4, 10][1])):
        code = linear_code(n, 4, columns)
        report(identifying(code, n, 5) and not identifying([c for c in code if c], n, 5),
               f"the [{n},4] code is 5-identifying, and no longer so without one word")

    sizes = {}
    for n in range(8, 21):
        blocks = sidorenko_blocks(n)
        sizes[n] = len(blocks)
        ok &= not free_seven(n, blocks)
    report(list(sizes.values()) == [2, 5, 10, 17, 26, 40, 58, 81, 108, 150, 200, 260, 328],
           f"Sidorenko 1995, Construction 9: every 7 points contain a block; sizes {sizes}")
    best = {}
    for n in range(17, 21):
        values = [inequality_37(n - b - c, b, c) for b in range(1, n) for c in range(1, n - b)]
        best[n] = (min(v for v, _ in values), min(low for _, low in values))
    report(best == {17: (325, 325), 18: (420, 420), 19: (540, 540), 20: (685, 685)},
           f"Sidorenko 1995, (37): bound on T(n,6,4), and the least any group sizes can give: {best}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
