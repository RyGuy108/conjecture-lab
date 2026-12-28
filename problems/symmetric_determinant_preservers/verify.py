"""Independently count all maps phi of symmetric matrices with det(A + tB) = det(phi(A) + t phi(B)), and check one that is not additive.

Run from the repo root:
    uv run python problems/symmetric_determinant_preservers/verify.py            # result.json
    uv run python problems/symmetric_determinant_preservers/verify.py PATH       # another record, e.g. a control

"counts" holds triples [q, n, number]. No map is assumed to be linear. Let T(A, B) be the list of all det(A + tB), t in the field. The script
chooses matrices A_1, ..., A_m for which the lists T(A_1, B), ..., T(A_m, B) together determine B. So phi is known from the images of A_1, ..., A_m. It goes
through all images that agree with T among each other. Those that belong to a map a P A P^T with a^n det(P)^2 = 1 are fine, since these maps
have the property. For any other the script computes phi(B) for every B and checks T(phi(A), phi(B)) = T(A, B) for all A, B; none may
pass. The number of the maps must be the recorded one.
"example" gives k and P over the field with 4 elements (0, 1, 2 = w, 3 = w + 1, w^2 = w + 1): the map P(kA + (1 + k) s s^T)P^T of PROOF.md. The script checks T for all pairs of
symmetric 3 x 3 matrices and that the map is not additive. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from itertools import permutations, product
from pathlib import Path

Matrix = list[list[int]]

RECORDED = Path(__file__).with_name("result.json")
ALLOWED = [(2, 2), (3, 2), (4, 2), (3, 3)]


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


class Space:
    """The symmetric n x n matrices over the field with q = 2, 3 or 4 elements; a matrix is also a number, with its entries from the diagonal on as digits in the base q."""

    def __init__(self, q: int, n: int) -> None:
        self.q, self.n = q, n
        r = range(q)
        if q == 4:
            self.add = [[x ^ y for y in r] for x in r]
            self.times = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]
        else:
            self.add = [[(x + y) % q for y in r] for x in r]
            self.times = [[x * y % q for y in r] for x in r]
        self.minus = [row.index(0) for row in self.add]
        self.places = [(i, j) for i in range(n) for j in range(i, n)]
        self.size = q ** len(self.places)
        self.all = [self.matrix(x) for x in range(self.size)]
        self.values = [self.det(m) for m in self.all]
        self.multiples = [[self.number([[self.times[t][x] for x in row] for row in m]) for m in self.all] for t in r]
        self.half = q ** (len(self.places) // 2)
        self.sums = [[self.slow_sum(x, y) for y in range(self.size // self.half)] for x in range(self.size // self.half)]

    def matrix(self, x: int) -> Matrix:
        out = [[0] * self.n for _ in range(self.n)]
        for i, j in self.places:
            x, digit = divmod(x, self.q)
            out[i][j] = out[j][i] = digit
        return out

    def number(self, m: Matrix) -> int:
        return sum(m[i][j] * self.q**at for at, (i, j) in enumerate(self.places))

    def slow_sum(self, x: int, y: int) -> int:
        out, unit = 0, 1
        while x or y:
            out += self.add[x % self.q][y % self.q] * unit
            x, y, unit = x // self.q, y // self.q, unit * self.q
        return out

    def plus(self, x: int, y: int) -> int:
        """The number of the sum of two matrices."""
        a, b = divmod(x, self.half)
        c, d = divmod(y, self.half)
        return self.sums[a][c] * self.half + self.sums[b][d]

    def det(self, m: Matrix) -> int:
        total = 0
        for p in permutations(range(self.n)):
            term = 1
            for i in range(self.n):
                term = self.times[term][m[i][p[i]]]
            if sum(p[i] > p[j] for i in range(self.n) for j in range(i + 1, self.n)) % 2:
                term = self.minus[term]
            total = self.add[total][term]
        return total

    def table(self) -> list[list[int]]:
        """T(A, B) as one number, for all A and B."""
        out = [[0] * self.size for _ in range(self.size)]
        for a, row in enumerate(out):
            for t in range(self.q):
                shifted = self.multiples[t]
                for b in range(self.size):
                    row[b] = row[b] * self.q + self.values[self.plus(a, shifted[b])]
        return out

    def product(self, x: Matrix, y: Matrix) -> Matrix:
        out = [[0] * self.n for _ in range(self.n)]
        for i in range(self.n):
            for j in range(self.n):
                for h in range(self.n):
                    out[i][j] = self.add[out[i][j]][self.times[x[i][h]][y[h][j]]]
        return out

    def scaled(self, t: int, m: Matrix) -> Matrix:
        return [[self.times[t][x] for x in row] for row in m]


def count_maps(space: Space) -> tuple[int, bool]:
    """The number of all maps, and whether they are the maps a P A P^T."""
    table, size = space.table(), space.size
    # A base, greedily: each new matrix separates as many of the others as possible.
    label, base = [0] * size, []
    while len(set(label)) < size:
        best = max(range(size), key=lambda a: len(set(zip(label, table[a], strict=True))))
        pairs = list(zip(label, table[best], strict=True))
        need(len(set(pairs)) > len(set(label)), "the table does not separate the matrices")
        names = {pair: k for k, pair in enumerate(sorted(set(pairs)))}
        label = [names[pair] for pair in pairs]
        base.append(best)
    columns = {tuple(table[a][b] for a in base): b for b in range(size)}
    # The images of the base under the maps a P A P^T. These have the property, because det(P X P^T) = det(P)^2 det(X).
    known = set()
    for entries in product(range(space.q), repeat=space.n**2):
        p = [list(entries[space.n * i : space.n * (i + 1)]) for i in range(space.n)]
        turned = [list(row) for row in zip(*p, strict=True)]
        square = space.times[space.det(p)][space.det(p)]
        if not square:
            continue
        images = [space.product(space.product(p, space.all[b]), turned) for b in base]
        for a in range(1, space.q):
            value = square
            for _ in range(space.n):
                value = space.times[value][a]
            if value == 1:
                known.add(tuple(space.number(space.scaled(a, m)) for m in images))
    # All choices of images of the base that agree with T among each other.
    todo: list[tuple[int, ...]] = [()]
    for at, b in enumerate(base):
        wanted = [table[b][b], *(table[base[i]][b] for i in range(at)), *(table[b][base[i]] for i in range(at))]
        todo = [
            (*images, x)
            for images in todo
            for x in range(size)
            if table[x][x] == wanted[0] and all(table[images[i]][x] == wanted[1 + i] and table[x][images[i]] == wanted[1 + at + i] for i in range(at))
        ]
    count = 0
    only_known = known <= set(todo)
    for images in todo:
        if images in known:
            count += 1
            continue
        # The images of the base determine phi: T(image of A_i, phi(B)) = T(A_i, B).
        inverse = [columns.get(tuple(table[x][y] for x in images), -1) for y in range(size)]
        if -1 not in inverse and len(set(inverse)) == size and all(table[inverse[a]][inverse[b]] == table[a][b] for a in range(size) for b in range(size)):
            count, only_known = count + 1, False
    return count, only_known


def check(record: object) -> list[str]:
    need(type(record) is dict and set(record) == {"counts", "example"}, "wrong keys")
    counts, example = record["counts"], record["example"]
    need(type(counts) is list and len(counts) >= 1, "counts must be a non-empty list")
    need(all(type(c) is list and len(c) == 3 and all(type(x) is int for x in c) for c in counts), "counts: bad entry")
    cases = [(c[0], c[1]) for c in counts]
    need(set(cases) <= set(ALLOWED) and len(set(cases)) == len(cases), "counts: a case that is not allowed, or twice")
    need(type(example) is dict and set(example) == {"k", "p"}, "example: wrong keys")
    k, p = example["k"], example["p"]
    need(type(k) is int and k in (2, 3), "example: k must be an element other than 0 and 1")
    need(type(p) is list and len(p) == 3 and all(type(row) is list and len(row) == 3 and all(type(x) is int and 0 <= x < 4 for x in row) for row in p), "example: bad matrix P")

    space = Space(4, 3)
    root, turned = [0, 1, 3, 2], [list(row) for row in zip(*p, strict=True)]
    phi = []
    for m in space.all:
        s = [root[m[i][i]] for i in range(3)]
        inner = [[space.add[space.times[k][m[i][j]]][space.times[space.add[1][k]][space.times[s[i]][s[j]]]] for j in range(3)] for i in range(3)]
        phi.append(space.number(space.product(space.product(p, inner), turned)))
    # If phi(tB) = t phi(B) for all t and B, the equation for t = 0 and t = 1 gives it for all t. The sum of two matrices is the exclusive or.
    need(all(phi[space.multiples[t][b]] == space.multiples[t][phi[b]] for t in range(4) for b in range(space.size)), "example: the map does not commute with scalars")
    need([space.values[x] for x in phi] == space.values, "example: the determinants differ")
    additive = True
    for b, image in enumerate(phi):
        plain, new = map(b.__xor__, range(space.size)), list(map(image.__xor__, phi))
        need(list(map(space.values.__getitem__, plain)) == list(map(space.values.__getitem__, new)), "example: the determinants differ")
        additive = additive and [phi[b ^ x] for x in range(space.size)] == new
    need(not additive, "example: the map is additive")

    for q, n, number in counts:
        found, only_known = count_maps(Space(q, n))
        need(only_known, f"q = {q}, n = {n}: the maps are not those of the form a P A P^T")
        need(found == number, f"q = {q}, n = {n}: there are {found} maps")
    shown = ", ".join(f"({q}, {n}, {number})" for q, n, number in counts)
    return [
        f"for (q, n, N) = {shown} there are exactly N maps phi of the symmetric n x n matrices over the field with q elements into themselves with det(A + tB) = det(phi(A) + t phi(B)) for all A, B and t, and all are of the form a P A P^T",
        "over the field with 4 elements there is a map phi of the symmetric 3 x 3 matrices into themselves that is not additive with det(A + tB) = det(phi(A) + t phi(B)) for all A, B and t",
    ]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        lines = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for line in lines:
        print(f"CLAIM: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
