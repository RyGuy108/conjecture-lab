"""Test the statements of PROOF.md: the identity (2) as an identity of polynomials, and over small fields (1), both theorems and rad P = 0.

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


def section_root(change: str = "") -> None:
    """(1) at random points, and section 4: no u other than 0 is in rad P, for all u over 4 elements and for random u over 8 and 9."""
    rng = random.Random(7)
    for p, modulus in ((2, [1, 1, 1]), (2, [1, 1, 0, 1]), (3, [1, 0, 1]), (5, [3, 0, 1])):
        f = search.Field(p, modulus)
        terms, n = search.first(f)

        def product(*factors: int, f: search.Field = f) -> int:
            out = 1
            for x in factors:
                out = f.times(out, x)
            return out

        def form(z: list[int], a: list[int], b: list[int], f: search.Field = f) -> int:
            """L(z; a, b)"""
            out = 0
            for j in range(1, f.p):
                out = f.add(out, product(f.power(z[0], f.p - 1 - j), f.power(z[1], j - 1), z[2], a[j - 1]))
            for j in range(f.p):
                out = f.add(out, f.minus(product(f.power(z[0], f.p - 1 - j), f.power(z[1], j), b[j])))
            return out

        for _ in range(20):
            x = [rng.randrange(f.q) for _ in range(n)]
            z = [f.root(y) for y in x[:3]]
            s = (
                [product(f.power(z[0], j), f.power(z[1], p - j)) for j in range(1, p)],
                [product(f.power(z[0], j), f.power(z[1], p - 1 - j), z[2]) for j in range(p)],
            )
            own = form(z, *s)
            inner = f.add(form(z, x[3 : p + 2], x[p + 2 :]), own if change == "plus H(z; z)" else f.minus(own))
            need(search.value(f, terms, tuple(x)) == f.power(inner, p), "(1)")
        if f.q > 9:
            continue
        if change == "without the terms in b":
            terms = {key: c for key, c in terms.items() if not any(key[p + 2 :])}
        shifts = every(f, n) if f.q == 4 else [tuple(rng.randrange(f.q) for _ in range(n)) for _ in range(60)]
        for u in shifts:
            points = (tuple(rng.randrange(f.q) for _ in range(n)) for _ in range(300))
            moved = any(search.value(f, terms, a) != search.value(f, terms, tuple(f.add(x, y) for x, y in zip(a, u, strict=True))) for a in points)
            need(moved or not any(u), "section 4, rad P = 0")


def every(f: search.Field, n: int) -> list[tuple[int, ...]]:
    return [tuple(x // f.q**i % f.q for i in range(n)) for x in range(f.q**n)]


def section_finite(change: str = "") -> None:
    """Theorem 2 over the fields with 2, 3, 4, 5, 7, 8 and 9 elements, for all x, y and c, from the definitions."""
    for p, modulus in ((2, [0, 1]), (3, [0, 1]), (2, [1, 1, 1]), (5, [0, 1]), (7, [0, 1]), (2, [1, 1, 0, 1]), (3, [1, 0, 1])):
        f = search.Field(p, modulus)
        terms, n, image = search.second(f)
        if change == "a form with zeros" and f.q > 2:
            terms = {(f.q - 1, f.q - 1): 1}
        points = every(f, n)
        values = {x: search.value(f, terms, x) for x in points}
        add = [[f.add(a, b) for b in range(f.q)] for a in range(f.q)]
        multiple = {(c, x): tuple(f.times(c, a) for a in x) for c in range(f.q) for x in points}

        def plus_(x: tuple[int, ...], y: tuple[int, ...], add: list[list[int]] = add) -> tuple[int, ...]:
            return tuple(add[a][b] for a, b in zip(x, y, strict=True))

        need(all(values[plus_(x, multiple[c, y])] == values[plus_(image[x], multiple[c, image[y]])] for x in points for y in points for c in range(f.q)), "Theorem 2, the map preserves P")
        need(any(image[plus_(x, y)] != plus_(image[x], image[y]) for x in points for y in points), "Theorem 2, the map is not additive")
        need(all(any(values[plus_(a, u)] != values[a] for a in points) for u in points if any(u)), "Theorem 2, rad P = 0")
        gradients = set()
        for x in points:
            entries = []
            for i in range(n):
                partial = {(*key[:i], key[i] - 1, *key[i + 1 :]): f.times(c, key[i] % p) for key, c in terms.items() if key[i] % p}
                entries.append(search.value(f, partial, x))
            gradients.add(tuple(entries))
        span = {(0,) * n}
        for g in gradients:
            if g not in span:
                span = {plus_(x, multiple[c, g]) for x in span for c in range(f.q)}
        need(len(span) == f.q**n, "Theorem 2, the gradients span everything")


SECTIONS = {
    "identity": (section_identity, ["other power of m"]),
    "larger": (section_larger, ["without D"]),
    "root and radical": (section_root, ["plus H(z; z)", "without the terms in b"]),
    "finite": (section_finite, ["a form with zeros"]),
}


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
