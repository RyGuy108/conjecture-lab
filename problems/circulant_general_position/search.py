"""Count the general position sets of Circ(n, {1, ..., d}) for every d < n <= N and record them in result.json.

Run from the repo root: uv run python problems/circulant_general_position/search.py [N]      (default 22, about 25 seconds)

Sets that contain 0 are built one vertex at a time, level by level, with the distance ceil(g/d). By symmetry (translations) a set size s occurs
n/s times as often as among the sets that contain 0. Of PROOF.md only Lemmas 1 and 3 are used (distances, and the order of the points on a shortest path).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def row(n: int, d: int) -> dict:
    far = [-(-g // d) for g in range(n)]

    def fits(x: int, y: int, z: int) -> bool:
        a, b, c = (y - x) % n, (z - y) % n, (x - z) % n  # x < y < z, so a + b + c = n
        return (
            far[a] + far[b] != far[a + b]
            and far[b] + far[c] != far[b + c]
            and far[c] + far[a] != far[c + a]
        )

    good = [
        [
            [len({x, y, z}) == 3 and fits(*sorted((x, y, z))) for z in range(n)]
            for y in range(n)
        ]
        for x in range(n)
    ]
    counts, maximal = [1, n], set()
    level = [
        ((0,), tuple(range(1, n)))
    ]  # a set, and every vertex that can be added to it
    size = 1
    while level:
        following = []
        for chosen, free in level:
            if not free:
                maximal.add(size)
            for v in free:
                if v > chosen[-1]:
                    rows = [good[x][v] for x in chosen]
                    following.append(
                        (
                            (*chosen, v),
                            tuple(
                                w for w in free if w != v and all(t[w] for t in rows)
                            ),
                        )
                    )
        level, size = following, size + 1
        if level:
            counts.append(n * len(level) // size)
    return {"n": n, "d": d, "counts": counts, "maximal": sorted(maximal)}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    top = int(args[0]) if args else 22
    rows = [row(n, d) for n in range(2, top + 1) for d in range(1, n)]
    text = ",\n  ".join(json.dumps(r) for r in rows)
    Path(__file__).with_name("result.json").write_text(
        f'{{"n_max": {top}, "rows": [\n  {text}\n]}}\n'
    )
    print(f"{len(rows)} pairs (n, d) recorded, n <= {top}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
