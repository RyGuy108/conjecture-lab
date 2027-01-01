"""Exact check of a certificate that no good colouring of the triples of n points exists.

    python problems/hypergraph_ramsey_k4e_k5/verify_upper.py [CERTIFICATE]

Good colouring (STATEMENT.md): every 4-set has at most 2 red triples and every 5-set has at
least one. The default certificate has n = 15, so it shows R(K4^(3)-e, K5^(3); 3) <= 15.
Integers only; nothing is imported from the search scripts.

The certificate has blocks. A block has a colouring sigma of the triples of s points (its red
triples), a number x of further points, the list of its flags, an integer matrix R and "cuts".
A flag is a good colouring of s + x points whose first s points carry sigma, up to renaming
the last x points. Let c be a good colouring of T(n), and theta an ordered s-tuple of points on
which c is sigma. For a flag f let v(f) be the number of x-sets A of further points such that
theta and A carry f. Then the sum of v over all flags is T = C(n - s, x), and

    v' (R'R) v >= 0,
    2 T^2 (a.v)^2 - 2 (2q+1) T (a.v)(1.v) + 2 q (q+1) (1.v)^2 = 2 T^2 (a.v - q)(a.v - q - 1) >= 0

for all integer vectors a and integers q, since a.v is an integer. Let Y be the integer matrix
of R'R plus the sum over the cuts (m, q, a) of m times the second form, m >= 0. So v'Yv >= 0.
Now v'Yv is the sum of Y[f(A), f(B)] over all ordered pairs (A, B) of x-sets. Such a triple
(theta, A, B) uses t <= 7 points, so it lies in exactly C(n - t, 7 - t) sets of 7 points, and

    0 <= sum over theta of v'Yv = sum over the 7-sets S of F(c on S),
    F(H) = sum over the (theta, A, B) inside H of Y[f(A), f(B)] / C(n - t, 7 - t),

added up over the blocks. F depends only on the isomorphism type of H. This script computes F,
times a common multiple of the denominators, for every good colouring H of 7 points up to
isomorphism. If every value is negative, there is no good colouring of T(n), for n >= 7.
"""

from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("upper15_certificate.json")
M = 7


class Rejected(Exception):
    pass


def need(ok: bool, message: str) -> None:
    if not ok:
        raise Rejected(message)


def is_int(x) -> bool:
    return type(x) is int


# ------------------------------------------------------------------ colourings of few points

def triples_of(k: int):
    return list(itertools.combinations(range(k), 3))


def is_good(red: frozenset, k: int) -> bool:
    for q in itertools.combinations(range(k), 4):
        if sum(t in red for t in itertools.combinations(q, 3)) > 2:
            return False
    return all(any(t in red for t in itertools.combinations(f, 3))
               for f in itertools.combinations(range(k), 5))


def rename(red, place) -> tuple:
    """Sorted red triples after point x is renamed place[x]."""
    return tuple(sorted(tuple(sorted((place[a], place[b], place[c]))) for a, b, c in red))


def canonical(red, k: int) -> tuple:
    """Least renaming among those that sort the points by an invariant (the red degree, then
    the sorted codegrees): equal for two colourings exactly when they are isomorphic."""
    deg = [0] * k
    cod = [[0] * k for _ in range(k)]
    for t in red:
        for x in t:
            deg[x] += 1
        for x, y in itertools.permutations(t, 2):
            cod[x][y] += 1
    inv = [(deg[x], sorted(cod[x])) for x in range(k)]
    groups = [[x for x in range(k) if inv[x] == value]
              for value, _ in itertools.groupby(sorted(inv))]
    best = None
    for choice in itertools.product(*(itertools.permutations(g) for g in groups)):
        place = [0] * k
        for new, old in enumerate(itertools.chain(*choice)):
            place[old] = new
        name = rename(red, place)
        if best is None or name < best:
            best = name
    return best


def good_colourings(top: int) -> list[tuple]:
    """One good colouring of `top` points per isomorphism class. Every one arises from a good
    colouring of one point fewer by choosing the colours of the triples at the last point."""
    level = {()}
    for k in range(2, top):  # from k points to k + 1, the new point being k
        pairs = list(itertools.combinations(range(k), 2))
        at = {p: i for i, p in enumerate(pairs)}
        found = set()
        for red in level:
            old = set(red)
            # limits on the number of new red triples: (positions, least, most)
            limits = [([at[(a, b)], at[(a, c)], at[(b, c)]], 0, 2 - ((a, b, c) in old))
                      for a, b, c in itertools.combinations(range(k), 3)]
            limits += [([at[p] for p in itertools.combinations(q, 2)], 1, 6)
                       for q in itertools.combinations(range(k), 4)
                       if not any(t in old for t in itertools.combinations(q, 3))]
            due: dict[int, list] = {}
            for where, least, most in limits:
                due.setdefault(max(where), []).append((where, least, most))
            stack: list[tuple] = [()]
            while stack:
                bits = stack.pop()
                if len(bits) == len(pairs):
                    new = red + tuple((a, b, k) for (a, b), x in zip(pairs, bits) if x)
                    found.add(canonical(new, k + 1))
                    continue
                for x in (0, 1):
                    ext = bits + (x,)
                    if all(least <= sum(ext[i] for i in where) <= most
                           for where, least, most in due.get(len(bits), ())):
                        stack.append(ext)
        level = found
    return sorted(level)


# ------------------------------------------------------------------ one block

def induced(red: frozenset, points) -> tuple:
    """Red triples inside the tuple of points, named by position."""
    return tuple(t for t in triples_of(len(points))
                 if tuple(sorted((points[t[0]], points[t[1]], points[t[2]]))) in red)


def flag_name(red, s: int, k: int) -> tuple:
    """The colouring of s + x = k points up to renaming the points s..k-1."""
    return min(rename(red, tuple(range(s)) + p) for p in itertools.permutations(range(s, k)))


class Block:
    def __init__(self, b, n: int):
        need(isinstance(b, dict) and set(b) == {"s", "m", "sigma", "flags", "R", "cuts"},
             "block keys")
        s, k = b["s"], b["m"]
        need(is_int(s) and is_int(k) and 1 <= s < k and 2 * k - s <= M, "block sizes")
        self.s, self.x = s, k - s

        def colouring(rows, points):
            need(isinstance(rows, list), "a colouring is a list of triples")
            out = []
            for t in rows:
                need(isinstance(t, list) and len(t) == 3 and all(is_int(v) for v in t)
                     and 0 <= t[0] < t[1] < t[2] < points, "a triple")
                out.append(tuple(t))
            need(len(set(out)) == len(out), "a triple is repeated")
            return frozenset(out)
        self.sigma = tuple(sorted(colouring(b["sigma"], s)))
        names = []
        for rows in b["flags"]:
            f = colouring(rows, k)
            need(is_good(f, k), "a flag is not a good colouring")
            need(induced(f, tuple(range(s))) == self.sigma, "a flag does not carry sigma")
            names.append(flag_name(f, s, k))
        need(len(set(names)) == len(names), "a flag is repeated")
        self.index = {f: i for i, f in enumerate(names)}
        d = len(names)
        # every flag must be listed, or the sum of v would not be T
        T = math.comb(n - s, self.x)
        Y = [[0] * d for _ in range(d)]
        need(isinstance(b["R"], list) and isinstance(b["cuts"], list), "R and cuts are lists")
        for row in b["R"]:
            need(isinstance(row, list) and len(row) == d and all(is_int(v) for v in row), "R")
            for i, v in enumerate(row):
                if v:
                    Yi = Y[i]
                    for j in range(i, d):
                        Yi[j] += v * row[j]
        for cut in b["cuts"]:
            need(isinstance(cut, list) and len(cut) == 3, "a cut is [m, q, a]")
            m, q, a = cut
            need(is_int(m) and m >= 0 and is_int(q), "the multiplier and q of a cut")
            need(isinstance(a, list) and len(a) == d and all(is_int(v) for v in a), "a cut vector")
            for i in range(d):
                Yi = Y[i]
                for j in range(i, d):
                    Yi[j] += m * (2 * T * T * a[i] * a[j] - (2 * q + 1) * T * (a[i] + a[j])
                                  + 2 * q * (q + 1))
        for i in range(d):
            for j in range(i):
                Y[i][j] = Y[j][i]
        # Sum over the renamings of sigma onto itself, so that one ordering of each s-set is
        # enough: an automorphism g takes the flag of (theta, A) to that of (theta o g, A).
        moves = []
        for g in itertools.permutations(range(s)):
            if rename(self.sigma, g) == self.sigma:
                full = g + tuple(range(s, k))
                image = [self.index.get(flag_name(rename(f, full), s, k)) for f in names]
                need(None not in image, "the flags are not closed under the symmetries of sigma")
                moves.append(image)
        self.Y = [[sum(Y[g[i]][g[j]] for g in moves) for j in range(d)] for i in range(d)]
        self.order: dict = {}
        self.seen: dict = {}

    def value(self, red: frozenset, weight) -> int:
        """The part of F(H) from this block, times the common multiple."""
        s, x, total = self.s, self.x, 0
        for base in itertools.combinations(range(M), s):
            shape = induced(red, base)
            if shape not in self.order:
                self.order[shape] = next(
                    (p for p in itertools.permutations(range(s))
                     if induced(frozenset(shape), p) == self.sigma), None)
            p = self.order[shape]
            if p is None:
                continue
            theta = tuple(base[i] for i in p)
            rest = [y for y in range(M) if y not in base]
            row = []
            for A in itertools.combinations(rest, x):
                key = induced(red, theta + A)
                if key not in self.seen:
                    i = self.index.get(flag_name(key, s, s + x))
                    need(i is not None, "a flag is missing from the certificate")
                    self.seen[key] = i
                row.append((set(A), self.seen[key]))
            for A, i in row:
                Yi = self.Y[i]
                for B, j in row:
                    total += weight[s + len(A | B)] * Yi[j]
        return total


def check(path: Path) -> str:
    def no_float(text):
        raise Rejected(f"a number is not an integer: {text}")
    try:
        data = json.loads(path.read_text(), parse_float=no_float, parse_constant=no_float)
    except json.JSONDecodeError as e:
        raise Rejected(f"not JSON: {e}") from e
    need(isinstance(data, dict) and set(data) == {"n", "blocks"}, "keys")
    n = data["n"]
    need(is_int(n) and n >= M, "n is an integer, at least 7")
    need(isinstance(data["blocks"], list) and data["blocks"], "there are no blocks")
    multiple = math.lcm(*(math.comb(n - t, M - t) for t in range(1, M + 1)))
    weight = [0] + [multiple // math.comb(n - t, M - t) for t in range(1, M + 1)]
    blocks = [Block(b, n) for b in data["blocks"]]
    types = good_colourings(M)
    greatest = None
    for red in types:
        h = frozenset(red)
        value = sum(b.value(h, weight) for b in blocks)
        need(value < 0, f"F >= 0 at the colouring with red triples {red}")
        greatest = value if greatest is None else max(greatest, value)
    return (f"no good colouring of the triples of {n} points ({len(types)} colourings of 7 "
            f"points, {len(blocks)} blocks, greatest value {greatest})\n"
            f"CLAIM: R(K4-e,K5;3) <= {n}")


def main(argv: list[str]) -> int:
    path = Path(argv[0]) if argv else RECORDED
    try:
        print("OK:", check(path))
    except Rejected as e:
        print("REJECTED:", e)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
