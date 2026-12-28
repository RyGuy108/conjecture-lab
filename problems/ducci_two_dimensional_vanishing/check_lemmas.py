"""Test the numbered statements of PROOF.md on small cases computed from the definition of D2. Not a proof.

    uv run python problems/ducci_two_dimensional_vanishing/check_lemmas.py               # some seconds
    uv run python problems/ducci_two_dimensional_vanishing/check_lemmas.py --self-test   # wrong variants must be noticed

Each section computes both sides of a displayed statement from the definitions in STATEMENT.md, never from a
formula of the proof. Arrays are lists of rows; the cylinder Z_4 x Z holds arrays with finite support as dicts.
"""

from __future__ import annotations

import random
import sys

Array = list[list[int]]


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


def d2(a: Array) -> Array:
    r, c = len(a), len(a[0])
    return [[abs(a[i][j] + a[(i + 1) % r][(j + 1) % c] - a[(i + 1) % r][j] - a[i][(j + 1) % c]) for j in range(c)] for i in range(r)]


def d2_cyl(p: dict[tuple[int, int], int], rows: int) -> dict[tuple[int, int], int]:
    """D2 on Z_rows x Z: every cell (i, j) with j from min - 1 to max is computed; the others are 0 by definition."""
    if not p:
        return {}
    cols = [j for _, j in p]
    out = {}
    for i in range(rows):
        for j in range(min(cols) - 2, max(cols) + 2):
            v = abs(p.get((i, j), 0) + p.get(((i + 1) % rows, j + 1), 0) - p.get(((i + 1) % rows, j), 0) - p.get((i, j + 1), 0))
            if v:
                out[(i, j)] = v
    return out


def wrap(p: dict[tuple[int, int], int], rows: int, n: int) -> Array:
    a = [[0] * n for _ in range(rows)]
    for (i, j), v in p.items():
        a[i][j % n] += v
    return a


def zero(a: Array) -> bool:
    return all(x == 0 for r in a for x in r)


def power_of_two(n: int) -> bool:
    return n & (n - 1) == 0


def projection(change: str = "") -> None:
    """Projection lemma: support in a window of width w and n >= w + 1 give D2(wrap A) = wrap D2(A)."""
    rng = random.Random(1)
    tests = 0
    for _ in range(3000):
        rows, w, low = rng.randint(1, 5), rng.randint(1, 6), rng.randint(-5, 5)
        p = {(i, j): rng.randint(-6, 6) for i in range(rows) for j in range(low, low + w)}
        p = {k: v for k, v in p.items() if v}
        if not p:
            continue
        n = w + (0 if change == "n = w" else 1) + rng.randint(0, 2 if change != "n = w" else 0)
        need(wrap(d2_cyl(p, rows), rows, n) == d2(wrap(p, rows, n)), f"projection, rows {rows}, width {w}, n {n}")
        tests += 1
    need(tests > 1000, "projection: too few tests")


def lifting(change: str = "") -> None:
    """Lemma A: D2 of the periodic extension to (k n1) x (l n2) is the periodic extension of D2."""
    rng = random.Random(2)
    for _ in range(500):
        n1, n2, k, l = rng.randint(1, 5), rng.randint(1, 5), rng.randint(1, 3), rng.randint(1, 3)
        a = [[rng.randint(-9, 9) for _ in range(n2)] for _ in range(n1)]
        ext = [[a[i % n1][(j + (1 if change == "offset" else 0)) % n2] for j in range(l * n2)] for i in range(k * n1)]
        da = d2(a)
        need(d2(ext) == [[da[i % n1][j % n2] for j in range(l * n2)] for i in range(k * n1)], f"lifting, {n1} x {n2}")


def short_sides(change: str = "") -> None:
    """min(n1, n2) <= 2: D2(a) has equal columns when n2 = 2 (equal rows when n1 = 2), and D2^2(a) = 0."""
    rng = random.Random(3)
    limit = 3 if change == "side 3" else 2
    for _ in range(2000):
        n1 = rng.randint(1, 6)
        n2 = rng.randint(1, limit)
        if rng.random() < 0.5:
            n1, n2 = n2, n1
        a = [[rng.randint(-30, 30) for _ in range(n2)] for _ in range(n1)]
        b = d2(a)
        if n2 == 2:
            need(all(r[0] == r[1] for r in b), "n2 = 2: columns of D2(a) not equal")
        if n1 == 2:
            need(b[0] == b[1], "n1 = 2: rows of D2(a) not equal")
        if n1 == 1 or n2 == 1:
            need(zero(b), "a side 1: D2(a) not zero")
        need(zero(d2(b)), f"D2^2 not zero on {n1} x {n2}")


def mod_two_model(change: str = "") -> None:
    """D2(a) = (1 + X^-1)(1 + Y^-1) a mod 2, with a = sum a_ij X^i Y^j in F2[X, Y]/(X^n1 - 1, Y^n2 - 1)."""
    rng = random.Random(4)
    sign = 1 if change == "(1 + X)(1 + Y)" else -1
    for _ in range(500):
        n1, n2 = rng.randint(2, 6), rng.randint(2, 6)
        a = [[rng.randint(0, 20) for _ in range(n2)] for _ in range(n1)]
        # multiply by (1 + X^s)(1 + Y^s): monomial X^i Y^j goes to X^(i+di) Y^(j+dj)
        prod = [[0] * n2 for _ in range(n1)]
        for i in range(n1):
            for j in range(n2):
                for di in (0, sign):
                    for dj in (0, sign):
                        prod[(i + di) % n1][(j + dj) % n2] ^= a[i][j] & 1
        need([[x & 1 for x in r] for r in d2(a)] == prod, f"mod-2 model, {n1} x {n2}")


def single_one(change: str = "") -> None:
    """Theorem 1 (i): neither n1 nor n2 a power of 2 => the single-1 start is never all even. Its orbit mod 2 is
    eventually periodic, so it suffices to follow it until a state repeats."""
    sizes = [(n1, n2) for n1 in range(3, 13) for n2 in range(3, 13) if not power_of_two(n1) and not power_of_two(n2)]
    if change == "one power of 2":
        sizes.append((4, 3))
    for n1, n2 in sizes:
        a = [[0] * n2 for _ in range(n1)]
        a[0][0] = 1
        seen = set()
        while True:
            key = tuple(x & 1 for r in a for x in r)
            need(any(key), f"single 1 on {n1} x {n2} becomes all even")
            if key in seen:
                break
            seen.add(key)
            a = [[x & 1 for x in r] for r in d2(a)]  # D2 mod 2 depends only on the residues
    need(len(sizes) >= 20, "single_one: too few sizes")


def all_even(change: str = "") -> None:
    """Theorem 2, first step: n1 a power of 2 => every entry of D2^n1(a) is even; and D2(2a) = 2 D2(a)."""
    rng = random.Random(5)
    for _ in range(600):
        n1 = rng.choice([1, 2, 4, 8, 6] if change == "n1 = 6" else [1, 2, 4, 8])
        n2 = rng.randint(1, 7)
        a = [[rng.randint(-40, 40) for _ in range(n2)] for _ in range(n1)]
        b = a
        for _ in range(n1):
            b = d2(b)
        need(all(x % 2 == 0 for r in b for x in r), f"D2^{n1} not all even on {n1} x {n2}")
        need(d2([[2 * x for x in r] for r in a]) == [[2 * x for x in r] for r in d2(a)], "D2(2a) != 2 D2(a)")


def dichotomy(change: str = "") -> None:
    """Theorem 2 on random starts: with n1 or n2 a power of 2 no orbit ends in a non-zero cycle."""
    rng = random.Random(6)
    sizes = [(4, 3), (4, 5), (2, 7), (8, 3), (4, 6), (3, 4)]
    if change == "3 x 5":
        sizes = [(3, 5)]
    cycles = 0
    for n1, n2 in sizes:
        for _ in range(40):
            a = [[rng.randint(0, 3) for _ in range(n2)] for _ in range(n1)]
            seen = set()
            for _ in range(4000):
                key = tuple(x for r in a for x in r)
                if key in seen:
                    cycles += 1
                    need(not any(key), f"non-zero cycle on {n1} x {n2}")
                    break
                seen.add(key)
                if max(key) > 10**6:
                    break
                a = d2(a)
    need(cycles > 0, "dichotomy: no orbit reached a cycle")


def four_by_n(change: str = "") -> None:
    """Lemma 4: D2^4(P_n) = 4 S(P_n) with (S a)[i][j] = a[i-2][j+2], computed directly on 4 x n tori, n = 4..40,
    and D2^3(A) = 2A for the 4 x 3 array."""
    p = {(0, 0): 1, (0, 2): 1, (1, -1): 1, (1, 1): 1, (2, 0): 1, (2, 1): 2, (2, 2): 1, (3, -1): 1, (3, 0): 2, (3, 1): 1}
    cs = -2 if change != "columns +2" else 2
    for n in range(4, 41):
        a = wrap(p, 4, n)
        b = d2(d2(d2(d2(a))))
        need(b == [[4 * a[(i - 2) % 4][(j - cs) % n] for j in range(n)] for i in range(4)], f"Lemma 4, n = {n}")
    q = p
    widths = []
    for _ in range(4):
        cols = [j for _, j in q]
        widths.append(max(cols) - min(cols) + 1)
        q = d2_cyl(q, 4)
    need(widths == [4, 5, 4, 5], f"window widths {widths}")
    three = [[1, 2, 3], [1, 6, 5], [3, 2, 1], [5, 6, 1]]
    need(d2(d2(d2(three))) == [[2 * x for x in r] for r in three], "4 x 3 identity")


SECTIONS = {
    "projection lemma": (projection, ["n = w"]),
    "Lemma A (lifting)": (lifting, ["offset"]),
    "min(n1, n2) <= 2 vanish in two steps": (short_sides, ["side 3"]),
    "mod-2 model of D2": (mod_two_model, ["(1 + X)(1 + Y)"]),
    "Theorem 1 (i), single 1": (single_one, ["one power of 2"]),
    "Theorem 2, D2^n1 even": (all_even, ["n1 = 6"]),
    "Theorem 2 on random starts": (dichotomy, ["3 x 5"]),
    "Lemma 4": (four_by_n, ["columns +2"]),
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
