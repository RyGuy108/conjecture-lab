"""Prints the numbers of this paper that come from the repository's recorded point sets.

    python3 papers/cube_and_halving_lines/numbers.py            # the numbers, a few seconds
    python3 papers/cube_and_halving_lines/numbers.py --tables   # the rows of the two halving-line tables

Python standard library and integers only. A comment "numbers.py: H4" in the LaTeX sources points to the
output line that starts with H4. The sets of 34 and 36 points are read from docs/review-d/. The 38-point set
is the 36-point set with its two deleted points put back; it equals records/n038.asc of
github.com/rhyschappell/rcn-records, commit c711665 (sha256 b1daf8dd...226b72). Two inputs are typed in below
because the repository does not record them: what is left of Aichholzer's best038, and the k-edge vectors of
the two crossing-minimal sets.
"""

import json
import sys
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DELETED = [(586878, 693709), (304756, 928400), (291283, 450623), (355309, 882811)]
# Aichholzer's best038 without the two points in BEST038_DELETED (read 2026-12-22).
BEST038_DELETED = [(830, 1551), (680, 1093)]
BEST038_REST = [
    (843, 1539), (763, 1361), (976, 1381), (999, 1386), (749, 1329), (1009, 1389), (683, 1621), (755, 1345),
    (1055, 1429), (744, 1303), (1068, 1440), (827, 1553), (1115, 1419), (669, 1679), (701, 1114), (1143, 1415),
    (653, 1719), (645, 1060), (1166, 1409), (521, 1974), (560, 979), (1212, 1399), (609, 1853), (335, 559),
    (1421, 1395), (464, 2074), (236, 395), (1286, 1403), (496, 2022), (40, 68), (2015, 1376), (646, 1739),
    (87, 149), (1578, 1391), (457, 2086), (0, 0)]  # fmt: skip
# E_k for k >= 6 (n = 34) and k >= 12 (n = 36) as printed in the version of 21 December 2026 for the sets with
# 16,619 and 21,174 crossings; below these k both have E_k = 3(k + 1).
MINIMAL = {34: [21, 24, 27, 30, 33, 38, 44, 50, 58, 93, 80], 36: [42, 48, 54, 63, 105, 84]}


def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def left_masks(pts):
    """For each pair i < j the set of points strictly left of the line i -> j, as a bit mask."""
    masks = {}
    for i, j in combinations(range(len(pts)), 2):
        mask = 0
        for k in range(len(pts)):
            if k not in (i, j):
                side = orient(pts[i], pts[j], pts[k])
                assert side != 0, "three collinear points"
                mask |= (side > 0) << k
        masks[i, j] = mask
    return masks


def k_edges(pts):
    """E_0, ..., E_(n/2-1) and the halving pairs, n even."""
    n, vector, halving = len(pts), [0] * (len(pts) // 2), []
    for pair, mask in left_masks(pts).items():
        k = min(mask.bit_count(), n - 2 - mask.bit_count())
        vector[k] += 1
        if k == n // 2 - 1:
            halving.append(pair)
    return vector, halving


def crossings(vector, n):
    """The rectilinear crossing number from the k-edge vector, first form of the paper's identity."""
    return 3 * comb(n, 4) - sum(k * (n - k - 2) * e for k, e in enumerate(vector))


def convex_quadruples(pts):
    """The same number counted directly: 4-subsets with no point inside the triangle of the other three."""
    inside = 0
    for a, b, c in combinations(pts, 3):
        if orient(a, b, c) < 0:
            b, c = c, b
        inside += sum(orient(a, b, p) > 0 and orient(b, c, p) > 0 and orient(c, a, p) > 0 for p in pts)
    return comb(len(pts), 4) - inside


def hull(pts):
    def half(seq):
        chain = []
        for p in seq:
            while len(chain) > 1 and orient(chain[-2], chain[-1], p) <= 0:
                chain.pop()
            chain.append(p)
        return chain[:-1]

    s = sorted(pts)
    return s if len(s) < 3 else half(s) + half(s[::-1])


def lower_bound(n, k):
    """The lower bound on E_{<=k} quoted from Abrego et al. (2012)."""
    t = n // 3
    return 3 * comb(k + 2, 2) + 3 * comb(max(0, k + 2 - t), 2) - max(0, (k + 1 - t) * (n - 3 * t))


def deletions(pts, size):
    """How many of the deletions of `size` points leave each number of halving lines."""
    n = len(pts)
    target = (n - size - 2) // 2
    near = [(1 << i | 1 << j, m) for (i, j), m in left_masks(pts).items()
            if min(m.bit_count(), n - 2 - m.bit_count()) >= target]
    counts = Counter()
    for gone in combinations(range(n), size):
        mask = sum(1 << i for i in gone)
        counts[sum(not ends & mask and (m & ~mask).bit_count() == target for ends, m in near)] += 1
    return counts


def read(name):
    witness = json.loads((ROOT / "docs/review-d" / name).read_text())["witnesses"][0]
    pts = [tuple(p) for p in witness["points"]]
    assert len(set(pts)) == len(pts) == witness["n"]
    return pts


def table(pts, columns=3):
    cells = [f"$({x},{y})$" for x, y in pts] + [""] * (-len(pts) % columns)
    return "\n".join(" & ".join(cells[i:i + columns]) + r" \\" for i in range(0, len(cells), columns))


def main():
    p34, p36 = read("halving_lines_h34_82.json"), read("halving_lines_h36_90.json")
    p38 = p36 + DELETED[:2]
    assert set(p34) == set(p38) - set(DELETED)
    if "--tables" in sys.argv:
        print(table(p34), table(p36), sep="\n\n")
        return

    vector, _ = k_edges(p38)
    print(f"H1 Chappell's 38 points: {vector[-1]} halving lines, {crossings(vector, 38)} crossings")
    left = left_masks(p38)
    for label, pts, size in (("H2", p36, 2), ("H3", p34, 4)):
        n = len(pts)
        vector, halving = k_edges(pts)
        assert crossings(vector, n) == convex_quadruples(pts)
        print(f"{label} n = {n}: {vector[-1]} halving lines, {crossings(vector, n)} crossings")
        levels = Counter()
        for a, b in halving:
            mask = left[tuple(sorted((p38.index(pts[a]), p38.index(pts[b]))))]
            levels[min(mask.bit_count(), 36 - mask.bit_count())] += 1
        print(f"{label}a k in the 38-point set of these halving lines: {dict(sorted(levels.items()))}")
        print(f"{label}b E_k, k = 0..{n // 2 - 1}: {vector}")
        print(f"{label}c E_k = 3(k+1) for k <= {next(k for k, e in enumerate(vector) if e != 3 * k + 3) - 1}; "
              f"E_(<=k) equals the lower bound for k <= "
              f"{next(k for k in range(n // 2) if sum(vector[:k + 1]) != lower_bound(n, k)) - 1}")
        layers, rest = [], pts
        while rest:
            outer = set(hull(rest))
            layers.append(len(outer))
            rest = [p for p in rest if p not in outer]
        print(f"{label}d convex layers {layers}, largest coordinate {max(abs(c) for p in pts for c in p)}, "
              f"2^21 = {2**21}")
        degree = Counter(i for pair in halving for i in pair)
        assert all(degree[pts.index(p)] == 1 for p in hull(pts))
        print(f"{label}e degrees {dict(sorted(Counter(degree.values()).items()))}, sum {sum(degree.values())}")
        minimal = [3 * k + 3 for k in range(n // 2 - len(MINIMAL[n]))] + MINIMAL[n]
        assert sum(minimal) == comb(n, 2)
        difference = [sum(vector[:k + 1]) - sum(minimal[:k + 1]) for k in range(n // 2 - 1)]
        print(f"{label}f crossing-minimal set: {crossings(minimal, n)} crossings; E_(<=k) differs by "
              f"{ {k: d for k, d in enumerate(difference) if d} }, weights n-2k-3")
        counts = deletions(p38, size)
        print(f"{label}g all {sum(counts.values())} deletions of {size} points, most halving lines left: "
              f"{sorted(counts.items(), reverse=True)[:3]} (halving lines, number of deletions)")
    vector, _ = k_edges(BEST038_REST + BEST038_DELETED)
    print(f"H4 Aichholzer's best038: {vector[-1]} halving lines, {crossings(vector, 38)} crossings; "
          f"without two points: {k_edges(BEST038_REST)[0][-1]}")

    cube = ROOT / "problems/cube_no_three_in_line"
    witnesses = json.loads((cube / "result.json").read_text())["witnesses"]
    print(f"C1 cube witnesses in result.json: {len(witnesses)}, sizes {[(w['n'], w['claim_size']) for w in witnesses]}")
    for kind in ("good", "bad"):
        files = [len(list((ROOT / "problems" / p / "controls/verify" / kind).glob("*.json")))
                 for p in ("cube_no_three_in_line", "halving_lines_lower")]
        print(f"C2 {kind} controls (cube, halving lines): {files}, together {sum(files)}")


if __name__ == "__main__":
    main()
