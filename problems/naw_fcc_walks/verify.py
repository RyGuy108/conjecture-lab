"""Re-check the recorded counts of neighbour-avoiding walks on the fcc lattice (OEIS A336907).

Run from the repo root:
    uv run python problems/naw_fcc_walks/verify.py            # the recorded result
    uv run python problems/naw_fcc_walks/verify.py PATH       # another input, e.g. a control

The record holds, for each n, the values computed by two programs. This script checks that the record has the right shape
and every value is a positive int; the programs agree on every n; the published terms a(0..15) equal OEIS A336907 (hard-coded
below, read 2026-12-17); every term beyond them has exactly two values, one per program; a(0..LIMIT) equal a recount by plain
depth-first search in Cartesian coordinates (all first steps, no symmetry); and a(LIMIT+1..RECOUNT) equal a recount that cuts each walk
in the middle, written here. So a(16) is recomputed; for the terms after a(RECOUNT) this script only checks that the
two recorded values agree, and it prints that. Exact arithmetic only.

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
"""

from __future__ import annotations

import json
import sys
from itertools import permutations, product
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
OEIS = [
    1,
    12,
    84,
    564,
    3804,
    25308,
    167796,
    1108452,
    7305132,
    48043044,
    315466884,
    2068604028,
    13549151244,
    88658702484,
    579649775796,
    3786953782764,
]
LIMIT = 7
RECOUNT = 16  # a(8..16) are recounted by halves here
LAST = 17  # the record holds a(0..LAST)
LATTICE = "fcc"
STEPS = [
    (x, y, z)
    for x in (-1, 0, 1)
    for y in (-1, 0, 1)
    for z in (-1, 0, 1)
    if abs(x) + abs(y) + abs(z) == 2
]


def adjacent(p: tuple[int, int, int], q: tuple[int, int, int]) -> bool:
    return sum((a - b) ** 2 for a, b in zip(p, q)) == 2


def count_walks(nmax: int) -> list[int]:
    counts = [0] * (nmax + 1)
    walk = [(0, 0, 0)]

    def dfs() -> None:
        counts[len(walk) - 1] += 1
        if len(walk) - 1 == nmax:
            return
        cur = walk[-1]
        for s in STEPS:
            q = (cur[0] + s[0], cur[1] + s[1], cur[2] + s[2])
            if q in walk:
                continue
            if any(adjacent(q, w) for w in walk[:-1]):
                continue
            walk.append(q)
            dfs()
            walk.pop()

    dfs()
    return counts


STEP_VECTORS = {
    "bcc": [s for s in product((-1, 1), repeat=3)],
    "fcc": [s for s in product((-1, 0, 1), repeat=3) if s.count(0) == 1],
}


class Lattice:
    def __init__(self, name: str, reach: int) -> None:
        """Sites are coded as one int, x * M * M + y * M + z, unique for coordinates up to reach + 1 in size."""
        self.vectors = STEP_VECTORS[name]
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


def count_by_halves(name: str, n: int) -> int:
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


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        return fail(f"cannot read {path}: {e}")
    terms = data.get("terms") if isinstance(data, dict) else None
    if not isinstance(terms, list) or not RECOUNT < len(terms) <= LAST + 1:
        return fail(f"record needs a list 'terms' from a(0) to at least a({RECOUNT}) and at most a({LAST})")
    for i, t in enumerate(terms):
        if not isinstance(t, dict) or type(t.get("n")) is not int or t["n"] != i:
            return fail(f"term {i} missing or out of order")
        vals = t.get("values")
        if not isinstance(vals, list) or not vals:
            return fail(f"a({i}) has no values")
        for v in vals:
            if type(v) is not int or v <= 0:
                return fail(f"a({i}) value {v!r} is not a positive int")
        if len(set(vals)) != 1:
            return fail(f"a({i}) programs disagree: {vals}")
        if i < len(OEIS):
            if vals[0] != OEIS[i]:
                return fail(f"a({i}) = {vals[0]} differs from OEIS {OEIS[i]}")
        elif len(vals) != 2:
            return fail(f"new term a({i}) needs exactly two values, one from each program")
    for i, c in enumerate(count_walks(LIMIT)):
        if terms[i]["values"][0] != c:
            return fail(f"a({i}) recorded {terms[i]['values'][0]}, recount gives {c}")
    for i in range(LIMIT + 1, RECOUNT + 1):
        c = count_by_halves(LATTICE, i)
        if terms[i]["values"][0] != c:
            return fail(f"a({i}) recorded {terms[i]['values'][0]}, recount by halves gives {c}")
    print(f"A336907: a(0..{LIMIT}) recounted by direct search, a({LIMIT + 1}..{RECOUNT}) by halves; OEIS terms ok")
    if len(terms) > RECOUNT + 1:
        print(f"not recounted here, only equal in both programs: a({RECOUNT + 1})..a({len(terms) - 1})")
    low = ", ".join(str(t["values"][0]) for t in terms[: RECOUNT + 1])
    print(f"CLAIM: A336907: a(n) = {low} for every n from 0 to {RECOUNT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
