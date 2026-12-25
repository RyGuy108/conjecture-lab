"""Recount of neighbour-avoiding walks on the bcc lattice (A336906) and the fcc lattice (A336907)
in plain Python integers, by cutting each walk in the middle.

    python3 program_d_halves.py bcc 18      # a(18), about two minutes
    python3 program_d_halves.py fcc 16      # a(16), about two minutes

WHAT IS COUNTED. Walks w_0 = 0, ..., w_n with w_i, w_(i+1) nearest neighbours, all sites different and w_i, w_j not
nearest neighbours for |i - j| > 1.

THE CUT. Let n = p + q with p, q >= 1 and move w_p to the origin. The walk becomes a pair: A = (a_1..a_p), the first
part read backwards, and B = (b_1..b_q), the second part, two walks of the same kind from the origin. The sites a_i
and b_j are i + j >= 2 steps apart along the walk, so the pair comes from a counted walk iff
    no b_j is equal or adjacent to an a_i  (i, j >= 1),
the other conditions being those on A and on B alone. (The translation back is unique.) So
    a(n) = sum over A of #{B : no b_j in N[a_1] u ... u N[a_p]},   N[s] = s and its nearest neighbours.

SETS AS INTEGERS. The walks B with given first steps are numbered 0, 1, 2, ...; touch[s] is the integer whose bit i is
set iff walk i visits a site of N[s]. For one A the walks that are excluded are the bits of touch[a_1] | ... |
touch[a_p]; their number is a bit count. The OR is carried along the tree of all A.

SYMMETRY. The 48 signed permutation matrices map the lattice, the origin and the set of all B to themselves, so the
number of B depends only on the orbit of A. A is used only if its step sequence is the least in its orbit, with
weight 48 / (number of matrices that fix A). A matrix g whose image of a prefix is larger stays larger, one whose
image is smaller rules the prefix out, so only the matrices that fix the prefix have to be carried along.

Only int arithmetic; no division except the exact 48 // (order of a subgroup); standard library only.
"""

from __future__ import annotations

import sys
from itertools import permutations, product

STEPS = {
    "bcc": [s for s in product((-1, 1), repeat=3)],
    "fcc": [s for s in product((-1, 0, 1), repeat=3) if s.count(0) == 1],
}


class Lattice:
    def __init__(self, name: str, reach: int) -> None:
        """Sites are coded as one int, x * M * M + y * M + z, unique for coordinates up to reach + 1 in size."""
        self.vectors = STEPS[name]
        M = 2 * (reach + 1) + 1
        self.steps = [x * M * M + y * M + z for x, y, z in self.vectors]
        index = {v: i for i, v in enumerate(self.vectors)}
        self.group = [
            tuple([index[tuple([sign[r] * v[perm[r]] for r in range(3)])] for v in self.vectors])
            for perm in permutations(range(3))
            for sign in product((1, -1), repeat=3)
        ]
        self.d = len(self.steps)

    def allowed(self, walk: list[int], step: int) -> int | None:
        """The site walk[-1] + step if it may extend the walk (walk[0] is the origin), else None."""
        s = walk[-1] + step
        if s in walk:
            return None
        for e in self.steps:
            if s + e in walk and s + e != walk[-1]:
                return None
        return s

    def least_walks(self, p: int):
        """Tree of the walks with p steps that are least in their orbit: nodes (site, children), and at the last
        level (site, weight)."""

        def grow(walk: list[int], fixers: list, left: int) -> list:
            out = []
            for i, e in enumerate(self.steps):
                if any(g[i] < i for g in fixers):
                    continue
                s = self.allowed(walk, e)
                if s is None:
                    continue
                keep = [g for g in fixers if g[i] == i]
                if left == 1:
                    out.append((s, len(self.group) // len(keep)))
                else:
                    children = grow([*walk, s], keep, left - 1)
                    if children:
                        out.append((s, children))
            return out

        return grow([0], self.group, p)

    def prefixes(self, k: int) -> list[list[int]]:
        walks = [[0]]
        for _ in range(k):
            walks = [[*w, s] for w in walks for e in self.steps if (s := self.allowed(w, e)) is not None]
        return walks

    def touch_sets(self, prefix: list[int], q: int) -> tuple[int, dict[int, int]]:
        """(number of walks B with q steps that begin with prefix, touch)."""
        visits: dict[int, list[tuple[int, int]]] = {}  # site -> ranges of walk numbers
        count = 0

        def grow(walk: list[int], left: int) -> None:
            nonlocal count
            if left == 0:
                count += 1
                return
            for e in self.steps:
                s = self.allowed(walk, e)
                if s is not None:
                    start = count
                    walk.append(s)
                    grow(walk, left - 1)
                    walk.pop()
                    if count > start:
                        visits.setdefault(s, []).append((start, count))

        grow(list(prefix), q + 1 - len(prefix))
        for s in prefix[1:]:
            visits.setdefault(s, []).append((0, count))
        bits = {}
        for s, ranges in visits.items():
            buffer = bytearray((count >> 3) + 1)
            for lo, hi in ranges:
                while lo < hi and lo & 7:
                    buffer[lo >> 3] |= 1 << (lo & 7)
                    lo += 1
                while hi - lo >= 8:
                    buffer[lo >> 3] = 255
                    lo += 8
                while lo < hi:
                    buffer[lo >> 3] |= 1 << (lo & 7)
                    lo += 1
            bits[s] = int.from_bytes(buffer, "little")
        touch: dict[int, int] = {}
        for s, b in bits.items():
            touch[s] = touch.get(s, 0) | b
            for e in self.steps:
                touch[s + e] = touch.get(s + e, 0) | b
        return count, touch


def fitting(nodes: list, excluded: int, left: int, size: int, touch: dict[int, int]) -> int:
    """Weighted number of pairs (A, B) that fit, A below `nodes`, B among the `size` walks behind `touch`."""
    found = 0
    if left == 1:
        for s, weight in nodes:
            found += weight * (size - (excluded | touch.get(s, 0)).bit_count())
    else:
        for s, children in nodes:
            found += fitting(children, excluded | touch.get(s, 0), left - 1, size, touch)
    return found


def count_walks(name: str, n: int) -> int:
    """a(n) for n >= 2."""
    p = (n + 1) >> 1
    q = n - p
    lattice = Lattice(name, n)
    tree = lattice.least_walks(p)
    total = 0
    for prefix in lattice.prefixes(min(2, q)):
        size, touch = lattice.touch_sets(prefix, q)
        if not size:
            continue
        total += fitting(tree, 0, p, size, touch)
    return total


if __name__ == "__main__":
    print(sys.argv[1], sys.argv[2], count_walks(sys.argv[1], int(sys.argv[2])))
