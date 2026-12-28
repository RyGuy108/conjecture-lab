"""Test the statements of PROOF.md: the identity (2) as an identity of polynomials, and Theorem 1 over larger fields at random points.

Run from the repo root: uv run python problems/polynomial_preserving_maps/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.polynomial_preserving_maps import search

Poly = dict[tuple[int, ...], int]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def times(f: Poly, g: Poly, p: int) -> Poly:
    out: Poly = defaultdict(int)
    for a, x in f.items():
        for b, y in g.items():
            out[tuple(i + j for i, j in zip(a, b, strict=True))] += x * y
    return {key: x % p for key, x in out.items() if x % p}


def plus(f: Poly, g: Poly, p: int, factor: int = 1) -> Poly:
    out: Poly = defaultdict(int, f)
    for key, x in g.items():
        out[key] += factor * x
    return {key: x % p for key, x in out.items() if x % p}


def power(f: Poly, n: int, p: int) -> Poly:
    out: Poly = {(0,) * 7: 1}
    for _ in range(n):
        out = times(out, f, p)
    return out


def bilinear(z: list[Poly], v: list[Poly], p: int) -> Poly:
    """H(z; v)."""
    out: Poly = {}
    for j in range(1, p):
        term = times(times(power(z[0], p - 1 - j, p), power(z[1], j - 1, p), p), z[2], p)
        out = plus(out, times(term, times(power(v[0], j, p), power(v[1], p - j, p), p), p), p)
    for j in range(p):
        term = times(power(z[0], p - 1 - j, p), power(z[1], j, p), p)
        out = plus(out, times(term, times(times(power(v[0], j, p), power(v[1], p - 1 - j, p), p), v[2], p), p), p, -1)
    return out


def section_identity(change: str = "") -> None:
    """(2) and H(z; z) = -M, with v, w and m as variables, for p = 2, 3 and 5."""
    for p in (2, 3, 5):
        unit = [{tuple(int(i == j) for i in range(7)): 1} for j in range(7)]
        v, w, m = unit[:3], unit[3:6], unit[6]
        z = [plus(a, times(m, b, p), p) for a, b in zip(v, w, strict=True)]
        left = plus(bilinear(z, v, p), times(power(m, p if change != "other power of m" else 1, p), bilinear(z, w, p), p), p)
        need(left == bilinear(z, z, p), "(2)")
        monomial = times(times(power(z[0], p - 1, p), power(z[1], p - 1, p), p), z[2], p)
        need(not plus(bilinear(z, z, p), monomial, p), "H(z; z) = -M")


def section_larger(change: str = "") -> None:
    """Theorem 1 over the fields with 8, 9 and 25 elements."""
    rng = random.Random(3)
    for p, modulus, number in ((2, [1, 1, 0, 1], 60), (3, [1, 0, 1], 25), (5, [3, 0, 1], 4)):
        f = search.Field(p, modulus)
        need(all(any(f.times(x, y) == 1 for y in range(f.q)) for x in range(1, f.q)), "the field")
        terms, n = search.first(f)
        additive = 0
        for _ in range(number):
            k = rng.randrange(2, f.q)
            x, y = (tuple(rng.randrange(f.q) for _ in range(n)) for _ in range(2))
            c = rng.randrange(f.q)
            fx, fy = search.first_map(f, k, x), search.first_map(f, k, y)
            if change == "without D":
                back = f.power(k, p)
                fx, fy = ((*u[:2], f.times(back, u[2]), *u[3:]) for u in (fx, fy))
            plain, new = (tuple(f.add(a, f.times(c, b)) for a, b in zip(s, t, strict=True)) for s, t in ((x, y), (fx, fy)))
            need(search.value(f, terms, plain) == search.value(f, terms, new), "Theorem 1")
            both = tuple(f.add(a, b) for a, b in zip(x, y, strict=True))
            additive += search.first_map(f, k, both) == tuple(f.add(a, b) for a, b in zip(fx, fy, strict=True))
        need(additive < number, "the map is not additive")


SECTIONS = {"identity": (section_identity, ["other power of m"]), "larger": (section_larger, ["without D"])}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {error}")
                else:
                    print(f"FAIL: the wrong variant {change!r} of {name} was not noticed")
                    return 1
        else:
            try:
                section()
            except Wrong as error:
                print(f"FAIL {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
