"""Test the formulas of PROOF.md over fields with 4, 8 and 16 elements at random matrices.

Run from the repo root: uv run python problems/symmetric_determinant_preservers/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import random
import sys

Matrix = list[list[int]]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


class Field:
    """2^e elements; addition is the exclusive or."""

    def __init__(self, e: int) -> None:
        self.q, self.modulus = 1 << e, {2: 7, 3: 11, 4: 19}[e]

    def times(self, x: int, y: int) -> int:
        out = 0
        while y:
            if y & 1:
                out ^= x
            x <<= 1
            if x & self.q:
                x ^= self.modulus
            y >>= 1
        return out

    def power(self, x: int, n: int) -> int:
        out = 1
        for _ in range(n):
            out = self.times(out, x)
        return out

    def root(self, x: int) -> int:
        return self.power(x, self.q // 2)

    def product(self, x: Matrix, y: Matrix) -> Matrix:
        out = [[0] * len(y[0]) for _ in x]
        for i, row in enumerate(x):
            for h, a in enumerate(row):
                for j, b in enumerate(y[h]):
                    out[i][j] ^= self.times(a, b)
        return out

    def det(self, m: Matrix) -> int:
        m, out = [list(row) for row in m], 1
        for c in range(len(m)):
            at = next((i for i in range(c, len(m)) if m[i][c]), None)
            if at is None:
                return 0
            m[c], m[at] = m[at], m[c]
            out = self.times(out, m[c][c])
            inverse = self.power(m[c][c], self.q - 2)
            for i in range(c + 1, len(m)):
                factor = self.times(m[i][c], inverse)
                m[i] = [a ^ self.times(factor, b) for a, b in zip(m[i], m[c], strict=True)]
        return out

    def pfaffian(self, m: Matrix) -> int:
        """Expansion along the first row."""
        if not m:
            return 1
        out = 0
        for j in range(1, len(m)):
            keep = [i for i in range(1, len(m)) if i != j]
            if m[0][j]:
                out ^= self.times(m[0][j], self.pfaffian([[m[a][b] for b in keep] for a in keep]))
        return out


def symmetric(f: Field, n: int, rng: random.Random) -> Matrix:
    m = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            m[i][j] = m[j][i] = rng.randrange(f.q) if rng.random() < 0.8 else 0
    return m


def minors(f: Field, a: Matrix) -> Matrix:
    """Q(A)."""
    n = len(a)
    return [[f.times(a[i][i], a[j][j]) ^ f.times(a[i][j], a[i][j]) if i != j else 0 for j in range(n)] for i in range(n)]


def plus(f: Field, a: Matrix, t: int, b: Matrix) -> Matrix:
    return [[x ^ f.times(t, y) for x, y in zip(row, other, strict=True)] for row, other in zip(a, b, strict=True)]


def section_formulas(change: str = "") -> None:
    """(5) and (6)."""
    rng = random.Random(1)
    for e in (2, 3, 4):
        f = Field(e)
        for n in range(2, 7):
            for _ in range(15):
                a, b, t = symmetric(f, n, rng), symmetric(f, n, rng), rng.randrange(f.q)
                da, db = ([m[i][i] for i in range(n)] for m in (a, b))
                q = minors(f, a)
                border = [[*row, x] for row, x in zip(q, da, strict=True)] + [[*da, 0]]
                need(f.det(a) == f.pfaffian(q if n % 2 == 0 else border), "(5)")
                wedge = [[f.times(da[i], db[j]) ^ f.times(da[j], db[i]) for j in range(n)] for i in range(n)]
                right = plus(f, plus(f, q, t if change != "without the middle term" else 0, wedge), f.times(t, t), minors(f, b))
                need(minors(f, plus(f, a, t, b)) == right, "(6)")


def section_maps(change: str = "") -> None:
    """Section 4: the maps (3) have property (1) and are not additive; for even n the formula fails."""
    rng = random.Random(2)
    for e in (2, 3, 4):
        f = Field(e)
        for n in (3, 5) if change != "even order" else (4,):
            for _ in range(8):
                k = rng.randrange(2, f.q)
                while True:
                    p = [[rng.randrange(f.q) for _ in range(n)] for _ in range(n)]
                    det = f.det(p)
                    if det:
                        break
                factor = f.power(f.times(det, f.power(k, (n - 1) // 2)), f.q - 2)
                p[0] = [f.times(factor, x) for x in p[0]]

                def phi(a: Matrix, k: int = k, p: Matrix = p, f: Field = f, n: int = n) -> Matrix:
                    s = [f.root(a[i][i]) for i in range(n)]
                    inner = [[f.times(k, a[i][j]) ^ f.times(1 ^ k, f.times(s[i], s[j])) for j in range(n)] for i in range(n)]
                    return f.product(f.product(p, inner), [list(row) for row in zip(*p, strict=True)])

                additive = 0
                for _ in range(6):
                    a, b = symmetric(f, n, rng), symmetric(f, n, rng)
                    fa, fb = phi(a), phi(b)
                    need(all(f.det(plus(f, a, t, b)) == f.det(plus(f, fa, t, fb)) for t in range(f.q)), "section 4")
                    additive += phi(plus(f, a, 1, b)) == plus(f, fa, 1, fb)
                need(additive < 6, "the map is not additive")


SECTIONS = {"formulas": (section_formulas, ["without the middle term"]), "maps": (section_maps, ["even order"])}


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
