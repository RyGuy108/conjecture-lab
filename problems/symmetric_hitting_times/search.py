"""Write graphs with symmetric hitting times, together with all their hitting times, for verify.py.

Run from the repo root: uv run python problems/symmetric_hitting_times/search.py [OUT]

The graphs are the examples of PROOF.md, section 5, and the smallest member (72 vertices) of the family of Theorem 3. The hitting times are
computed with floating-point numbers and rounded to fractions; verify.py checks them with whole numbers.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable, Hashable, Sequence
from fractions import Fraction
from itertools import product
from math import lcm
from pathlib import Path

import numpy as np

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
# 20 vertices, regular of degree 8, from a search through regular graphs with a cyclic automorphism.
TWENTY = "S?idD@^Vq}JwiGhCSPDAGUG|SRqcVaaN_"


def matrix(points: Sequence[Hashable], joined: Callable[..., bool]) -> np.ndarray:
    return np.array([[int(u != v and (joined(u, v) or joined(v, u))) for v in points] for u in points])


def two_circles() -> np.ndarray:
    """24 vertices (s, x) with x mod 12; degrees 7 and 8."""

    def joined(u: tuple[int, int], v: tuple[int, int]) -> bool:
        step = (v[1] - u[1]) % 12
        if u[0] != v[0]:
            return u[0] == 0 and step in (0, 4, 8)
        return step in ((2, 3), (2, 4, 6))[u[0]]

    return matrix(list(product(range(2), range(12))), joined)


def copies(parts: int, size: int, p: int, q: int) -> np.ndarray:
    """G(X; p, q) of PROOF.md for the complete multipartite graph X: vertices (part, place, copy), where the copies q, ..., q + p - 1 stand for the further vertices."""

    def joined(u: tuple[int, int, int], v: tuple[int, int, int]) -> bool:
        if u[2] < q and v[2] < q:
            return u[2] == v[2] and u[0] != v[0]
        return u[:2] == v[:2] and u[2] < q <= v[2]

    return matrix(list(product(range(parts), range(size), range(p + q))), joined)


def diameter_two() -> np.ndarray:
    """112 vertices (s, b, e, t); degrees 31 and 32."""

    def joined(u: tuple[int, ...], v: tuple[int, ...]) -> bool:
        s, b, e, t = (x != y for x, y in zip(u, v, strict=True))
        if s:
            return not e
        return b + e + t == 2 if u[0] == 0 else e != t

    return matrix(list(product(range(2), range(2), range(14), range(2))), joined)


def from_graph6(text: str) -> np.ndarray:
    n = ord(text[0]) - 63
    bits = "".join(f"{ord(c) - 63:06b}" for c in text[1:])
    a = np.zeros((n, n), dtype=int)
    for bit, (i, j) in zip(bits, ((i, j) for j in range(n) for i in range(j)), strict=False):
        a[i, j] = a[j, i] = int(bit)
    return a


def to_graph6(a: np.ndarray) -> str:
    n = len(a)
    bits = "".join(str(a[i, j]) for j in range(n) for i in range(j))
    bits += "0" * (-len(bits) % 6)
    head = chr(n + 63) if n < 63 else "~" + "".join(chr((n >> s & 63) + 63) for s in (12, 6, 0))
    return head + "".join(chr(int(bits[i : i + 6], 2) + 63) for i in range(0, len(bits), 6))


def hitting_times(a: np.ndarray) -> np.ndarray:
    n, d = len(a), a.sum(axis=1)
    g = np.linalg.inv(np.diag(d) - a + np.ones((n, n)) / n)
    s = g @ d
    return s[:, None] - s[None, :] + d.sum() * (np.diag(g)[None, :] - g)


def diameter(a: np.ndarray) -> int:
    reached, k = np.eye(len(a), dtype=int), 0
    while not reached.all():
        reached, k = ((reached + reached @ a) > 0).astype(int), k + 1
    return k


def entry(a: np.ndarray) -> dict[str, object]:
    h = hitting_times(a)
    if abs(h - h.T).max() > 1e-7:
        raise ValueError("the hitting times are not symmetric")
    n = len(a)
    values = [Fraction(float(h[i, j])).limit_denominator(5000) for j in range(n) for i in range(j)]
    different = sorted(set(values))
    if len(different) > len(LETTERS):
        raise ValueError("too many different hitting times")
    bottom = lcm(*(v.denominator for v in different))
    name = dict(zip(different, LETTERS, strict=False))
    return {
        "graph": to_graph6(a),
        "degrees": sorted({int(d) for d in a.sum(axis=1)}),
        "diameter": diameter(a),
        "denominator": bottom,
        "times": [int(v * bottom) for v in different],
        "table": "".join(name[v] for v in values),
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    record = [entry(a) for a in (from_graph6(TWENTY), two_circles(), copies(4, 2, 2, 7), diameter_two())]
    out.write_text(json.dumps(record, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
