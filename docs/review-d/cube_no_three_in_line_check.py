"""Independent check for cube_no_three_in_line (review by account D). Integers only.

    python3 docs/review-d/cube_no_three_in_line_check.py [--structure] [--paper sec_geometry.tex]

Method (differs from verify.py): every pair of points is mapped to the canonical name of the
line through it, (primitive direction d with first non-zero entry positive, moment p x d).
A set has no three collinear points iff no line name occurs for two different pairs.
Witnesses are read from data/*.txt and from result.json and compared.
--structure recomputes the symmetry, layer, depth, axis-line and blocking statements for the
n = 12 and n = 13 sets; --paper also compares the point tables of the paper section.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from itertools import combinations, permutations, product
from math import gcd
from pathlib import Path

PROBLEM = Path(__file__).resolve().parents[2] / "problems" / "cube_no_three_in_line"
# (n, size) pairs named in the status.toml claim
CLAIMED = [(5, 40), (6, 64), (8, 94), (9, 116), (10, 138), (11, 164), (12, 179), (12, 194),
           (13, 205), (13, 222), (14, 242), (15, 266), (16, 296), (17, 314), (18, 344)]


def direction(p, q):
    d = tuple(b - a for a, b in zip(p, q))
    g = gcd(*d)
    assert g, "equal points"
    d = tuple(x // g for x in d)
    return tuple(-x for x in d) if next(x for x in d if x) < 0 else d


def line_name(p, q):
    d = direction(p, q)
    return d, (p[1] * d[2] - p[2] * d[1], p[2] * d[0] - p[0] * d[2], p[0] * d[1] - p[1] * d[0])


def problem_with(n, pts, size):
    if len(pts) != size:
        return "size"
    if any(len(p) != 3 or any(type(c) is not int or not 0 <= c < n for c in p) for p in pts):
        return "range or type"
    if len(set(pts)) != len(pts):
        return "duplicate"
    seen = set()
    for p, q in combinations(pts, 2):
        key = line_name(p, q)
        if key in seen:
            return f"three collinear on {key}"
        seen.add(key)
    return None


def load_data():
    out = {}
    for f in sorted((PROBLEM / "data").glob("*.txt")):
        head, *rows = f.read_text().split("\n")
        n, k = map(int, head.split())
        rows = [r for r in rows if r.strip()]
        assert len(rows) == k, f"{f.name}: {len(rows)} rows, header says {k}"
        out[f.name] = (n, k, [tuple(map(int, r.split())) for r in rows])
    return out


def quadric(p):
    squares = {t * t % p for t in range(1, p)}
    d = next(e for e in range(2, p) if e not in squares)
    return [(x, y, (x * x - d * y * y) % p) for x in range(p) for y in range(p)]


def cube_group(n):
    for perm, flips in product(permutations(range(3)), product((0, 1), repeat=3)):
        yield (perm, flips), lambda v, perm=perm, flips=flips: tuple(
            n - 1 - v[perm[i]] if flips[i] else v[perm[i]] for i in range(3))


def structure(n, pts):
    S = set(pts)
    H = [g for (perm, flips), g in cube_group(n) if flips in ((0, 0, 0), (1, 1, 1))]
    stab = [key for key, g in cube_group(n) if {g(p) for p in S} == S]
    orbits = {frozenset(g(p) for g in H) for p in S}
    units = {frozenset(g(c) for g in H) for c in product(range(n), repeat=3)}
    print(f"  stabiliser order {len(stab)}, equals H: "
          f"{sorted(f for _, f in stab) == [(0, 0, 0)] * 6 + [(1, 1, 1)] * 6}")
    print(f"  orbits {len(orbits)} sizes {dict(Counter(map(len, orbits)))}; units {len(units)}")
    print("  size-6 orbits all have two equal coordinates:",
          all(len(set(p)) < 3 for o in orbits if len(o) == 6 for p in o),
          "; size-2:", [sorted(o) for o in orbits if len(o) == 2])
    for axis in range(3):
        layer = Counter(p[axis] for p in pts)
        lines = Counter(Counter(p[:axis] + p[axis + 1:] for p in pts).values())
        two, one = lines[2], lines[1]
        print(f"  axis {axis}: layers {[layer[t] for t in range(n)]} axis lines (2,1,0) = "
              f"({two},{one},{n * n - two - one})")

    def depth(c):
        return min(min(x, n - 1 - x) for x in c)

    at = Counter(map(depth, pts))
    cells = Counter(depth(c) for c in product(range(n), repeat=3))
    print(f"  points by depth {sorted(at.items())}; boundary cells {cells[0]}/{n ** 3}, "
          f"boundary points {at[0]}/{len(pts)}")
    # blocking: for each empty cell, how many pairs of S span a line through it
    pairs_through = {}
    for c in product(range(n), repeat=3):
        if c not in S:
            byline = {}
            for p in pts:
                byline.setdefault(direction(c, p), []).append(p)
            pairs_through[c] = [v for v in byline.values() if len(v) >= 2]
    times = Counter(sum(len(v) * (len(v) - 1) // 2 for v in b) for b in pairs_through.values())
    # removing p frees c only if every blocking pair of c contains p
    freed = sum(1 for b in pairs_through.values()
                if not b or (len(b) == 1 and len(b[0]) == 2))
    print(f"  empty cells {len(pairs_through)}; blocked m times: m=0:{times[0]} m=1:{times[1]} "
          f"m=2:{times[2]}; cells freed by removing one point: {freed}")
    # directions of lines with >= 3 cells, and number of such lines
    dirs, total = 0, 0
    half = (n - 1) // 2
    for d in product(range(-half, half + 1), repeat=3):
        if gcd(*d) == 1 and next(x for x in d if x) > 0:
            dirs += 1
            # one per line: cells c with c - d outside and c + 2d inside
            after, both = 1, 1
            for x in d:
                after *= max(n - 2 * abs(x), 0)
                both *= max(n - 3 * abs(x), 0)
            total += after - both
    print(f"  directions with 2|d_i| <= n-1: {dirs}; grid lines with >= 3 cells: {total}")


def paper_tables(path, data):
    text = Path(path).read_text()
    for n, k in ((12, 194), (13, 222)):
        body = text.split(r"\label{tab:cube%d}" % n)[0].rsplit(r"\begin{tabular}", 1)[1]
        pts = set()
        for x, count, row in re.findall(r"\$(\w)\$ & (\d+) & \\texttt\{([^}]*)\}", body):
            cells = row.split()
            assert len(cells) == int(count), f"n={n} row {x}: count column wrong"
            pts |= {(int(x, 13), int(c[0], 13), int(c[1], 13)) for c in cells}
        print(f"paper table n={n}: {len(pts)} points, equals data file: "
              f"{pts == set(data[f'tabu_n{n}_k{k}.txt'][2])}")
    body = text.split(r"\label{tab:cube-reps}")[0].rsplit(r"\begin{tabular}", 1)[1]
    for n, k, row in zip((12, 13), (194, 222), re.findall(r"\\raggedright (.*?)\} \\\\", body)):
        pts, sizes_ok = set(), True
        H = [g for (perm, f), g in cube_group(n) if f in ((0, 0, 0), (1, 1, 1))]
        reps = re.findall(r"\\texttt\{(\w{3})\}(?:\$\^\{(\d+)\}\$)?", row)
        for rep, size in reps:
            orbit = {g(tuple(int(ch, 13) for ch in rep)) for g in H}
            sizes_ok &= len(orbit) == int(size or 12) and min(orbit) == tuple(int(c, 13) for c in rep)
            pts |= orbit
        print(f"paper reps n={n}: {len(reps)} orbits, sizes and leastness ok {sizes_ok}, "
              f"union equals data file: {pts == set(data[f'tabu_n{n}_k{k}.txt'][2])}")


def main():
    data = load_data()
    record = json.loads((PROBLEM / "result.json").read_text())["witnesses"]
    record_sets = [(w["n"], w["claim_size"], [tuple(p) for p in w["points"]]) for w in record]
    bad = 0
    for name, (n, k, pts) in data.items():
        why = problem_with(n, pts, k)
        recorded = any((a, b) == (n, k) and set(c) == set(pts) for a, b, c in record_sets)
        print(f"{name}: {why or 'ok'}; in result.json: {recorded}")
        bad += bool(why) or not recorded
    for i, (n, k, pts) in enumerate(record_sets):
        why = problem_with(n, pts, k)
        print(f"result.json[{i}] n={n} k={k}: {why or 'ok'}")
        bad += bool(why)
    have = {(n, k) for n, k, _ in record_sets}
    print("claimed sizes without a witness:", [c for c in CLAIMED if c not in have])
    bad += any(c not in have for c in CLAIMED)
    for p in (3, 5, 7, 11, 13, 17, 19, 23):
        why = problem_with(p, quadric(p), p * p)
        print(f"quadric p={p}: {why or 'ok'}")
        bad += bool(why)
    if "--structure" in sys.argv:
        for n, k in ((12, 194), (13, 222)):
            print(f"structure n={n} k={k}")
            structure(n, data[f"tabu_n{n}_k{k}.txt"][2])
    if "--paper" in sys.argv:
        paper_tables(sys.argv[sys.argv.index("--paper") + 1], data)
    print("FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
