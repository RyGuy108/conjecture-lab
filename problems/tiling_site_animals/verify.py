"""Independently re-check the recorded counts of site animals on the node graphs of the
rhombille (A378416) and kisrhombille (A379178) tilings.

Run from the repo root:
    uv run python problems/tiling_site_animals/verify.py            # the recorded result
    uv run python problems/tiling_site_animals/verify.py PATH       # another input, e.g. a control

What is checked (exact integers only, no code from search.py or the C programs):
1. Record shape: both sequences present, every value a positive JSON int, terms indexed
   1..N without gaps, new terms carry two values from two independent programs.
2. Small terms are recomputed here from scratch by a third method: canonical-form growth
   (breadth first, sets of translation-normalised node sets) on the node graph built from
   Euclidean geometry. Points are (a, b) = (a/12, b*sqrt(3)/12) in a unit triangular
   lattice, adjacency is a squared-distance test on integers. Every recorded term with
   n <= LIMIT[seq] must match.
3. The published OEIS terms in the record match the hard-coded copies below (b-files read
   2026-12-17), so the record extends exactly those sequences.
4. Every new term (beyond the published ones) agrees between the two independent programs.
Item 4 is a consistency check of two recorded computations, not a recount.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")

OEIS = {
    "A378416": [3, 6, 21, 73, 273, 1049, 4117, 16416, 66263, 270211, 1111443, 4605575,
                19204920, 80515734, 339137432, 1434319849],
    "A379178": [6, 18, 90, 479, 2718, 16126, 97885, 603741, 3771287, 23792622, 151342506,
                969465873, 6248109573],
}
LATTICE = {"A378416": "dice", "A379178": "kisrhombille"}
LIMIT = {"A378416": 9, "A379178": 7}

# node kinds: (offset (a, b) of the node inside the period cell of vertex (0, 0), kind)
# kind 0 = lattice vertex, 1 = edge midpoint, 2 = triangle centre.
CELL = {
    "dice": [((0, 0), 0), ((6, 2), 2), ((12, 4), 2)],
    "kisrhombille": [((0, 0), 0), ((6, 2), 2), ((12, 4), 2),
                     ((6, 0), 1), ((3, 3), 1), ((9, 3), 1)],
}


def is_vertex(a: int, b: int) -> bool:
    # lattice vertices are a = 12 i + 6 j, b = 6 j
    return b % 6 == 0 and (a - b) % 12 == 0


def node_kind(lat: str, a: int, b: int):
    """Return (offset, kind) if (a, b) is a node of the lattice, else None."""
    for off, kind in CELL[lat]:
        if is_vertex(a - off[0], b - off[1]):
            return off, kind
    return None


def adjacent(lat: str, k1: int, k2: int, d2: int) -> bool:
    lo, hi = min(k1, k2), max(k1, k2)
    if lat == "dice":
        return lo == 0 and hi == 2 and d2 == 48
    return (lo, hi, d2) in {(0, 1, 36), (0, 2, 48), (1, 2, 12)}


def neighbours(lat: str, a: int, b: int) -> list[tuple[int, int]]:
    me = node_kind(lat, a, b)
    out = []
    for db in range(-6, 7):
        for da in range(-12, 13):
            if da == 0 and db == 0:
                continue
            other = node_kind(lat, a + da, b + db)
            if other is None:
                continue
            if adjacent(lat, me[1], other[1], da * da + 3 * db * db):
                out.append((a + da, b + db))
    return out


def normalise(lat: str, cells) -> frozenset:
    a0, b0 = min(cells, key=lambda p: (p[1], p[0]))
    off, _ = node_kind(lat, a0, b0)
    ta, tb = a0 - off[0], b0 - off[1]  # a lattice translation vector
    return frozenset((a - ta, b - tb) for a, b in cells)


def count_animals(lat: str, nmax: int) -> list[int]:
    nbr_cache: dict = {}

    def nbrs(p):
        if p not in nbr_cache:
            nbr_cache[p] = neighbours(lat, *p)
        return nbr_cache[p]

    level = {frozenset([off]) for off, _ in CELL[lat]}
    counts = [len(level)]
    for _ in range(nmax - 1):
        nxt = set()
        for animal in level:
            for p in animal:
                for q in nbrs(p):
                    if q not in animal:
                        nxt.add(normalise(lat, animal | {q}))
        level = nxt
        counts.append(len(level))
    return counts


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
    seqs = data.get("sequences") if isinstance(data, dict) else None
    if not isinstance(seqs, dict) or set(seqs) != set(OEIS):
        return fail("record must hold exactly the sequences " + ", ".join(sorted(OEIS)))
    for name, rec in seqs.items():
        if not isinstance(rec, dict) or rec.get("lattice") != LATTICE[name]:
            return fail(f"{name}: wrong or missing lattice name")
        terms = rec.get("terms")
        if not isinstance(terms, list) or len(terms) <= len(OEIS[name]):
            return fail(f"{name}: terms must extend the {len(OEIS[name])} published terms")
        for i, t in enumerate(terms, start=1):
            if not isinstance(t, dict) or t.get("n") != i:
                return fail(f"{name}: term {i} missing or out of order")
            vals = t.get("values")
            if not isinstance(vals, list) or not vals:
                return fail(f"{name}: a({i}) has no values")
            for v in vals:
                if type(v) is not int or v <= 0:
                    return fail(f"{name}: a({i}) value {v!r} is not a positive int")
            if len(set(vals)) != 1:
                return fail(f"{name}: a({i}) programs disagree: {vals}")
            if i <= len(OEIS[name]):
                if vals[0] != OEIS[name][i - 1]:
                    return fail(f"{name}: a({i}) = {vals[0]} differs from OEIS {OEIS[name][i - 1]}")
            elif len(vals) < 2:
                return fail(f"{name}: new term a({i}) needs values from two programs")
        small = count_animals(LATTICE[name], LIMIT[name])
        for i, c in enumerate(small, start=1):
            if terms[i - 1]["values"][0] != c:
                return fail(f"{name}: a({i}) recorded {terms[i - 1]['values'][0]}, recount gives {c}")
        new = [t["values"][0] for t in terms[len(OEIS[name]):]]
        print(f"{name}: recount n<={LIMIT[name]} ok, OEIS terms ok, new terms {new} agree across programs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
