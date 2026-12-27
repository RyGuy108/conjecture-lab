"""Independently re-check the record on total k-domination of the rook's graph K_n [] K_m.

Run from the repo root:
    uv run python problems/rook_total_domination/verify.py            # result.json
    uv run python problems/rook_total_domination/verify.py PATH       # another record, e.g. a control

Checked in integers:
  1. The recorded sets: distinct cells of the n x m board, as many as said, and every cell of the board has at least k neighbours in the set.
     The size equals the lower bound f(n, m, k) of PROOF.md, Theorem A, so the sets are least possible if Theorem A holds.
  2. For 2 <= k <= k_to and every board with 2k + 2 <= n <= 6k + 11 and n <= m < (2k+1)n/3, the conditions of PROOF.md, Lemma 1 hold for
     T = f(n, m, k), computed here, or f = kn. With Theorems A, B and C this gives gamma_kt = f(n, m, k) for all m >= n >= 2k + 2.
The theorems are the written proof; this script does not prove them. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object) -> bool:
    return type(x) is int


def enough(t: int, a: int, b: int, n: int, m: int) -> bool:
    """(2), (3), (4) of PROOF.md"""
    return t >= a * n and t >= b * m and t + a * ((t - a * n) // 2) + b * ((t - b * m) // 2) >= a * n + b * m


def formula(n: int, m: int, k: int) -> tuple[int, list[int]]:
    """f(n, m, k) and the list of all a that attain it"""
    best, where = k * n, [k]  # a = k gives kn
    for a in range(k):
        b = k - a
        if not enough(best, a, b, n, m):
            continue
        low, high = -1, best  # low fails, high is enough
        while high - low > 1:
            middle = (low + high) // 2
            low, high = (low, middle) if enough(middle, a, b, n, m) else (middle, high)
        if high < best:
            best, where = high, []
        where.append(a)
    return best, where


def construction_applies(t: int, a: int, n: int, m: int, k: int) -> bool:
    """The conditions of Lemma 1 (or Lemma 2 for a = k)"""
    b = k - a
    if b == 0:
        return t == k * n and m >= k and n >= 2
    r, c = (t - a * n) // 2, (t - b * m) // 2
    y = t - a * (n - r) - b * (m - c)
    return a >= 1 and enough(t, a, b, n, m) and b <= r <= n and a <= c <= m and 0 <= y <= r * c


def check_set(entry: object) -> str:
    need(type(entry) is dict and set(entry) == {"n", "m", "k", "size", "cells"}, "wrong keys in a set")
    n, m, k, size, cells = (entry[x] for x in ("n", "m", "k", "size", "cells"))
    need(all(whole(x) and 1 <= x <= 200 for x in (n, m, k, size)), "n, m, k and size must be integers from 1 to 200")
    need(type(cells) is list and all(type(c) is list and len(c) == 2 and all(whole(x) for x in c) for c in cells), "bad cells")
    chosen = {(c[0], c[1]) for c in cells}
    need(len(chosen) == len(cells) == size, f"{n} x {m}: not {size} different cells")
    need(all(0 <= i < n and 0 <= j < m for i, j in chosen), f"{n} x {m}: a cell outside the board")
    for i in range(n):
        for j in range(m):
            near = sum((i, t) in chosen for t in range(m) if t != j) + sum((t, j) in chosen for t in range(n) if t != i)
            need(near >= k, f"{n} x {m}: cell ({i}, {j}) has only {near} neighbours in the set")
    need(size == formula(n, m, k)[0], f"{n} x {m}: the size is not f(n, m, k)")
    return f"{n} x {m}, k = {k}: {size}"


def check(record: object) -> tuple[str, int]:
    need(type(record) is dict and set(record) == {"sets", "k_to", "boards"}, "wrong keys")
    need(type(record["sets"]) is list and len(record["sets"]) > 0, "no sets")
    sizes = [check_set(entry) for entry in record["sets"]]
    k_to = record["k_to"]
    need(whole(k_to) and 2 <= k_to <= 20, "k_to must be an integer from 2 to 20")
    boards = 0
    for k in range(2, k_to + 1):
        for n in range(2 * k + 2, 6 * k + 12):
            m = n
            while 3 * m < (2 * k + 1) * n:
                t, where = formula(n, m, k)
                need(any(construction_applies(t, a, n, m, k) for a in where), f"no construction for {n} x {m}, k = {k}")
                boards += 1
                m += 1
    need(whole(record["boards"]) and record["boards"] == boards, f"the number of boards is {boards}")
    return "; ".join(sizes), k_to


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        sizes, k_to = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: total k-dominating sets of the n x m rook's graph with these numbers of cells: {sizes}")
    print(f"CLAIM: the conditions of Lemma 1 or 2 hold on every board with 2k+2 <= n <= 6k+11 and n <= m < (2k+1)n/3, for every k from 2 to {k_to}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
