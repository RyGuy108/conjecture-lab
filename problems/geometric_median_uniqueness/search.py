"""Write profiles for which the rule of PROOF.md does not choose the geometric median, for verify.py.

Run from the repo root: uv run python problems/geometric_median_uniqueness/search.py [OUT]

A profile is a list of whole-number vectors of the same length with sum 0, no two of them parallel. So the unit forces balance at 0, which is the
geometric median. Recorded are those with sum_i a_i u_i != 0 for a_i = sum_j (u_i.u_j)^2. In the plane x + y + z = 0 a depth-first search finds
profiles with 5, 6 and 7 agents; adding the three cyclic shifts of a further vector, which have sum 0, gives those with 8 to 12. The same search
in the whole of R^3 and R^4 gives the others.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import product
from math import isqrt
from pathlib import Path

Point = tuple[int, ...]


def dot(x: Point, y: Point) -> int:
    return sum(s * t for s, t in zip(x, y, strict=True))


def parallel(x: Point, y: Point) -> bool:
    return dot(x, y) ** 2 == dot(x, x) * dot(y, y)


def push(vectors: list[Point]) -> list[int]:
    """sum_i a_i u_i, with a_i = sum_j (u_i.u_j)^2."""
    weights = [sum(dot(u, v) ** 2 for v in vectors) for u in vectors]
    return [sum(w * u[i] for w, u in zip(weights, vectors, strict=True)) for i in range(len(vectors[0]))]


def rank(vectors: list[Point]) -> int:
    rows = [[Fraction(t) for t in v] for v in vectors]
    found = 0
    for column in range(len(vectors[0])):
        pivot = next((i for i in range(found, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[found], rows[pivot] = rows[pivot], rows[found]
        for i in range(found + 1, len(rows)):
            factor = rows[i][column] / rows[found][column]
            rows[i] = [a - factor * b for a, b in zip(rows[i], rows[found], strict=True)]
        found += 1
    return found


def pool(size: int, dimension: int, flat: bool) -> list[Point]:
    """All whole-number vectors with squared length size; if flat, only those with coordinate sum 0."""
    top = isqrt(size)
    free = product(range(-top, top + 1), repeat=dimension - 1)
    if flat:
        return [(*v, -sum(v)) for v in free if dot(v, v) + sum(v) ** 2 == size]
    out = []
    for v in free:
        rest = size - dot(v, v)
        if rest >= 0 and isqrt(rest) ** 2 == rest:
            out += [(*v, t) for t in sorted({-isqrt(rest), isqrt(rest)})]
    return out


def find(vectors: list[Point], count: int, wanted_rank: int) -> list[Point]:
    """The first set of count vectors, in the given order, with sum 0, no two parallel, push != 0 and the wanted rank."""
    place = {v: i for i, v in enumerate(vectors)}

    def extend(chosen: list[Point], start: int) -> list[Point] | None:
        if len(chosen) == count - 1:
            last = tuple(-sum(v[i] for v in chosen) for i in range(len(vectors[0])))
            if place.get(last, -1) >= start and not any(parallel(last, v) for v in chosen):
                full = [*chosen, last]
                if any(push(full)) and rank(full) == wanted_rank:
                    return full
            return None
        for i in range(start, len(vectors)):
            if not any(parallel(vectors[i], v) for v in chosen):
                full = extend([*chosen, vectors[i]], i + 1)
                if full:
                    return full
        return None

    full = extend([], 0)
    if full is None:
        raise ValueError("nothing found")
    return full


def with_triangle(vectors: list[Point], candidates: list[Point]) -> list[Point]:
    """Three more vectors (a, b, c), (b, c, a), (c, a, b) with a + b + c = 0, so that the conditions still hold."""
    for a, b, c in candidates:
        more = [(a, b, c), (b, c, a), (c, a, b)]
        full = [*vectors, *more]
        if not any(parallel(u, v) for u in more for v in vectors) and any(push(full)):
            return full
    raise ValueError("nothing found")


def records() -> list[list[Point]]:
    plane = pool(3458, 3, flat=True)
    flat = {n: find(plane, n, 2) for n in (5, 6, 7)}
    for n in range(8, 13):
        flat[n] = with_triangle(flat[n - 3], plane)
    return [*flat.values(), *(find(pool(size, d, flat=False), n, d) for d, n, size in ((3, 5, 50), (3, 6, 26), (4, 5, 14), (4, 6, 14)))]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    found = [{"voters": [list(v) for v in vectors], "push": push(vectors)} for vectors in records()]
    for r in found:
        print(len(r["voters"]), "agents, squared length", dot(r["voters"][0], r["voters"][0]), "dimension", rank(r["voters"]), "push", r["push"])
    out.write_text("[\n" + ",\n".join(json.dumps(r) for r in found) + "\n]\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
