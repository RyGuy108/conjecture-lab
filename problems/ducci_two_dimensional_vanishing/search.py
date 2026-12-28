"""Find the self-similar D2 identities of PROOF.md and write the record for verify.py.

Run from the repo root:
    uv run python problems/ducci_two_dimensional_vanishing/search.py [OUT]            # writes result.json
    uv run python problems/ducci_two_dimensional_vanishing/search.py --survey          # random starts, evidence only

Arrays are numpy-free lists of ints. For the 4-row pattern P (found by a random search over 4 x 5 starts, then cut to
its smallest self-similar piece) this script iterates D2 on the cylinder Z_4 x Z until an iterate is a positive
multiple of a translate of P, and records the step count, the factor, the shift and the column windows. It does the
same for the 4 x 3 array. The arrays with a side of length at most 2 are random (fixed seed). verify.py re-checks
everything with its own code.
"""

from __future__ import annotations

import json
import random
import sys
from math import gcd
from pathlib import Path

HERE = Path(__file__).parent
PATTERN = {(0, 0): 1, (0, 2): 1, (1, -1): 1, (1, 1): 1, (2, 0): 1, (2, 1): 2, (2, 2): 1, (3, -1): 1, (3, 0): 2, (3, 1): 1}
THREE = [[1, 2, 3], [1, 6, 5], [3, 2, 1], [5, 6, 1]]
N_TO = 120


def d2(a: list[list[int]]) -> list[list[int]]:
    r, c = len(a), len(a[0])
    return [[abs(a[i][j] + a[(i + 1) % r][(j + 1) % c] - a[(i + 1) % r][j] - a[i][(j + 1) % c]) for j in range(c)] for i in range(r)]


def d2_cylinder(p: dict[tuple[int, int], int]) -> dict[tuple[int, int], int]:
    cols = [j for _, j in p]
    out = {}
    for i in range(4):
        for j in range(min(cols) - 1, max(cols) + 1):
            g = lambda x, y: p.get((x % 4, y), 0)  # noqa: E731
            v = abs(g(i, j) + g(i + 1, j + 1) - g(i + 1, j) - g(i, j + 1))
            if v:
                out[(i, j)] = v
    return out


def cylinder_identity() -> tuple[int, int, int, int, list[list[int]]]:
    q, windows = dict(PATTERN), []
    for steps in range(1, 13):
        cols = [j for _, j in q]
        windows.append([min(cols), max(cols)])
        q = d2_cylinder(q)
        g = 0
        for v in q.values():
            g = gcd(g, v)
        for rs in range(4):
            for cs in range(-12, 13):
                for factor in range(2, g + 1):
                    if q == {((i + rs) % 4, j + cs): factor * v for (i, j), v in PATTERN.items()}:
                        return steps, factor, rs, cs, windows
    raise SystemExit("no self-similar iterate within 12 steps")


def three_identity() -> tuple[int, int]:
    b = THREE
    for steps in range(1, 13):
        b = d2(b)
        for factor in range(2, 64):
            if b == [[factor * x for x in r] for r in THREE]:
                return steps, factor
    raise SystemExit("no self-similar iterate for the 4 x 3 array")


def record() -> dict:
    steps, factor, rs, cs, windows = cylinder_identity()
    s3, f3 = three_identity()
    rng = random.Random(20261227)
    short = []
    for n1, n2 in [(1, 1), (1, 3), (1, 7), (2, 1), (2, 2), (2, 5), (2, 9), (3, 2), (6, 2), (9, 1), (5, 2), (2, 12)]:
        short.append([[rng.randint(-20, 50) for _ in range(n2)] for _ in range(n1)])
    return {
        "pattern": [[i, j, v] for (i, j), v in sorted(PATTERN.items())],
        "steps": steps,
        "factor": factor,
        "row_shift": rs,
        "col_shift": cs,
        "windows": windows,
        "n_from": 4,
        "n_to": N_TO,
        "three": {"array": THREE, "steps": s3, "factor": f3},
        "short": short,
    }


def survey(rows: int, cols: int, tries: int = 300, steps: int = 3000) -> dict[str, int]:
    """Random starts with entries 0..3: count those that vanish, end periodic, or repeat up to a factor > 1."""
    rng = random.Random(rows * 1000 + cols)
    out = {"vanish": 0, "periodic": 0, "unbounded": 0, "undecided": 0}
    for _ in range(tries):
        a = [[rng.randint(0, 3) for _ in range(cols)] for _ in range(rows)]
        seen: dict[tuple, int] = {}
        for _ in range(steps):
            g = 0
            for r in a:
                for x in r:
                    g = gcd(g, x)
            if g == 0:
                out["vanish"] += 1
                break
            key = tuple(x // g for r in a for x in r)
            if key in seen:
                out["unbounded" if g > seen[key] else "periodic"] += 1
                break
            seen[key] = g
            a = d2(a)
        else:
            out["undecided"] += 1
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["--survey"]:
        for size in [(4, 4), (4, 5), (3, 5), (3, 7)]:
            print(size, survey(*size))
        return 0
    out = Path(args[0]) if args else HERE / "result.json"
    out.write_text(json.dumps(record()) + "\n")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
