"""Second check of problems/percolation_threshold_bounds (account D, claude-opus-5-6): p_c(site, Z^2) <= bound.

    python3 docs/review-d/percolation_threshold_bounds_check.py

The argument, checked by hand on 2026-12-23. Cut Z^2 into L x L tiles, L even, at an offset z. A port is
a tile vertex v with an edge of G' that leaves the tile at v. Two ports are joined when their vertices are
open and connected by open vertices inside the tile. Suppose the states of a tile in G at p and in G' at
p' are coupled so that ports joined in G are always joined in G'. Couple the tiles independently. An
infinite open self-avoiding path of G passes through infinitely many tiles. If every edge of G between
tiles is an edge of G', then in each tile it passes through it joins two different ports, so both are open
and joined in G' too, and the edges between tiles connect them: G' has an infinite open cluster. So G'
percolates at p' if G does at p. The chain starts at p > 1/2 on the line graph of Z^2 (Kesten 1980, cited:
p_c = 1/2) and ends on Z^2.

What the numbers must show, for each stage: (1) the edges between tiles; (2) every recorded pair (x, y)
joins in y all that x joins; (3) the pairs, averaged over the 8 symmetries of the square, have the two
laws as marginals. For (3) this checks that both laws are symmetric, and then that each symmetry class
has the right share of the recorded weight, which is the same thing: averaging spreads the weight of a
class evenly over it. The order of the ports is only a convention, since any order that passes is a proof.
"""

import copy
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

RECORD = Path(__file__).parents[2] / "problems/percolation_threshold_bounds/result.json"
AROUND = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (-1, -1), (1, -1)]
CROSSED = {"S": lambda i, j: False, "H": lambda i, j: i % 2 == j % 2 == 1, "LG": lambda i, j: (i + j) % 2 == 0}


def neighbours(lattice, v):
    for dx, dy in AROUND:
        if dx * dy == 0 or CROSSED[lattice](v[0] + min(dx, 0), v[1] + min(dy, 0)):
            yield dx, dy


def named(labels):
    """The partition as a tuple of block numbers in order of first appearance."""
    seen = {}
    return tuple(seen.setdefault(x, len(seen)) for x in labels)


def law(lattice, tile, ports):
    """{partition of the ports: [how many states with k open vertices give it, for each k]}"""
    n, place = len(tile), {v: i for i, v in enumerate(tile)}
    near = [sum(1 << place[u] for d in neighbours(lattice, v) if (u := (v[0] + d[0], v[1] + d[1])) in place) for v in tile]
    present = [(place[v], d in set(neighbours(lattice, v))) for v, d in ports]
    out = defaultdict(lambda: [0] * (n + 1))
    for state in range(1 << n):
        block, left = [None] * n, state
        while left:
            cluster = frontier = left & -left
            while frontier:
                reach, rest = 0, frontier
                while rest:
                    low = rest & -rest
                    reach |= near[low.bit_length() - 1]
                    rest ^= low
                frontier = reach & state & ~cluster
                cluster |= frontier
            for i in range(n):
                if cluster >> i & 1:
                    block[i] = cluster
            left &= ~cluster
        labels = [("block", block[i]) if real and state >> i & 1 else ("alone", k) for k, (i, real) in enumerate(present)]
        out[named(labels)][state.bit_count()] += 1
    return out


def symmetries(tile, ports, size, z):
    """The 8 symmetries of the square as permutations of the ports."""
    where = {port: k for k, port in enumerate(ports)}
    out = []
    for flip in (False, True):
        for turns in range(4):
            image = []
            for (x, y), (dx, dy) in ports:
                x, y = 2 * (x - z[0]) - size + 1, 2 * (y - z[1]) - size + 1  # centred, doubled
                if flip:
                    x, dx = -x, -dx
                for _ in range(turns):
                    x, y, dx, dy = -y, x, -dy, dx
                image.append(where[((x + size - 1) // 2 + z[0], (y + size - 1) // 2 + z[1]), (dx, dy)])
            out.append(image)
    assert len({tuple(p) for p in out}) == 8
    return out


def moved(partition, permutation):
    out = [0] * len(partition)
    for k, to in enumerate(permutation):
        out[to] = partition[k]
    return named(out)


def stage_error(stage, laws):
    size, z = stage["L"], tuple(stage["z"])
    if size % 2 or size < 2:
        return "the tiles do not repeat with the lattice"
    tile = [(z[0] + a, z[1] + b) for a in range(size) for b in range(size)]
    inside = set(tile)

    def leaving(lattice):
        return [(v, d) for v in tile for d in neighbours(lattice, v) if (v[0] + d[0], v[1] + d[1]) not in inside]

    ports = sorted(leaving(stage["Gp"]), key=lambda port: (tile.index(port[0]), AROUND.index(port[1])))
    if not set(leaving(stage["G"])) <= set(ports):
        return "an edge of G between tiles is not in G'"
    group = symmetries(tile, ports, size, z)
    flow = [(named(x), named(y), int(f, 16)) for x, y, f in stage["flow"]]
    if any(f <= 0 or len(x) != len(ports) or len(y) != len(ports) for x, y, f in flow):
        return "a pair is not a weighted pair of partitions of the ports"
    for x, y, _ in flow:
        image = {}
        if any(image.setdefault(a, b) != b for a, b in zip(x, y)):
            return "a pair joins ports in G that are apart in G'"
    total = sum(f for *_, f in flow)
    for side, lattice, (top, bottom) in ((0, stage["G"], stage["p"]), (1, stage["Gp"], stage["pp"])):
        if not 0 < top < bottom:
            return "a parameter is not between 0 and 1"
        key = lattice, size, z, stage["Gp"]
        if key not in laws:
            counts = law(lattice, tile, ports)
            classes = {}
            for x in counts:
                orbit = {moved(x, g) for g in group}
                if any(counts.get(y) != counts[x] for y in orbit):
                    return "a law is not symmetric"
                classes[x] = min(orbit)
            laws[key] = counts, classes
        counts, classes = laws[key]
        weight = [top**k * (bottom - top) ** (len(tile) - k) for k in range(len(tile) + 1)]
        due, given = defaultdict(int), defaultdict(int)
        for x, by_size in counts.items():
            due[classes[x]] += sum(c * w for c, w in zip(by_size, weight))
        for pair in flow:
            if pair[side] not in classes:
                return "a pair uses a partition that no state gives"
            given[classes[pair[side]]] += pair[2]
        scale = bottom ** len(tile)
        if sum(due.values()) != scale or any(given[c] * scale != due[c] * total for c in due):
            return f"the pairs do not have the law of {lattice} as a marginal"
    return None


def error(record, laws):
    at, lattice = None, "LG"
    for stage in record["stages"]:
        p = Fraction(*stage["p"])
        if stage["G"] != lattice or (p <= Fraction(1, 2) if at is None else p < at):
            return "the stages do not follow on from each other"
        if message := stage_error(stage, laws):
            return message
        lattice, at = stage["Gp"], Fraction(*stage["pp"])
    return None if lattice == "S" and at == Fraction(*record["bound"]) else "the chain does not end at the bound on Z^2"


def main():
    record, laws = json.loads(RECORD.read_text()), {}
    failed = message = error(record, laws)
    print(message or f"ok   p_c(site, Z^2) <= {Fraction(*record['bound'])}")

    def lower_bound(r):
        r["bound"][0] -= 1
        r["stages"][-1]["pp"] = r["bound"]

    def one_weight(r):
        r["stages"][0]["flow"][7][2] = hex(int(r["stages"][0]["flow"][7][2], 16) + 1)

    def swapped(r):
        pair = next(f for f in r["stages"][1]["flow"] if f[0] != f[1])
        pair[0], pair[1] = pair[1], pair[0]

    def start_at_half(r):
        r["stages"][0]["p"] = [1, 2]

    def shifted(r):
        r["stages"][1]["z"] = [0, 0]

    def one_stage(r):
        del r["stages"][1]

    for change in (lower_bound, one_weight, swapped, start_at_half, shifted, one_stage):
        wrong = copy.deepcopy(record)
        change(wrong)
        message = error(wrong, laws)
        failed = failed or not message
        print(f"  {change.__name__}: {'refused, ' + message if message else 'ACCEPTED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
