"""Prints the numbers of this paper that come from the repository's records.

    python3 papers/cube_no_three_in_line/numbers.py     # under a second

Python standard library and integers only. A comment "numbers.py: H1" in the LaTeX sources points to the
output line that starts with H1. The sets of 34 and 36 points are read from docs/review-d/. Chappell's 38-point
set is the 36-point set with its two deleted points put back; it equals records/n038.asc of
github.com/rhyschappell/rcn-records, commit c711665 (sha256 b1daf8dd...226b72).
"""

import json
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CUBE = ROOT / "problems/cube_no_three_in_line"
DELETED = [(586878, 693709), (304756, 928400), (291283, 450623), (355309, 882811)]


def halving_lines(points: list[tuple[int, int]]) -> int:
    """Lines through two points with the same number of points on each side; no three points on a line."""
    count = 0
    for a, b in combinations(points, 2):
        sides = [
            (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) for c in points if c not in (a, b)
        ]
        assert 0 not in sides, "three points on a line"
        count += 2 * sum(s > 0 for s in sides) == len(sides)
    return count


def read(name: str) -> list[tuple[int, int]]:
    (witness,) = json.loads((ROOT / "docs/review-d" / name).read_text())["witnesses"]
    return [tuple(p) for p in witness["points"]]


def main() -> None:
    record = json.loads((CUBE / "result.json").read_text())
    witnesses = record["witnesses"]
    print("C1", len(witnesses), "recorded cube sets, (n, size):", sorted((w["n"], len(w["points"])) for w in witnesses))
    good, bad = (len(list((CUBE / "controls/verify" / kind).iterdir())) for kind in ("good", "bad"))
    print("C2", good, "good and", bad, "bad controls")
    p36, p34 = read("halving_lines_h36_90.json"), read("halving_lines_h34_82.json")
    q = p36 + DELETED[:2]
    assert len(set(q)) == 38 and set(p34) == set(q) - set(DELETED)
    for label, points in (("H1", q), ("H2", p36), ("H3", p34)):
        print(label, len(points), "points,", halving_lines(points), "halving lines")


if __name__ == "__main__":
    main()
