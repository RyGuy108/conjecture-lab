"""Write the record for verify.py: nine voters in space, three balls, and a cover of space by cubes; and the record for verify_plane.py.

Run from the repo root: uv run python problems/election_solution_points/search.py [OUT]

The record shows two things about majority rule with the nine voters V (PROOF.md, section 4).
  1. Three balls of radius A with centres Y in the plane x3 = 0 are each contained in the balls of five voters v about v through 0.
  2. No ball of radius A fits into the set of points that beat P. A tree splits a cube that contains this set into eight halves again and
     again. A leaf is a cube without points that beat P ("d"), or a cube with a point next to it that does not beat P ("w").
The second record, plane_example.json beside OUT, is about five voters in the plane, the example of Tovey (2010), section 5 (PROOF.md, section 5): for
four points x a point y that three voters prefer by a large amount, and for two points x an upper bound for the epsilon radius.
Floating point is used only to guess the points; whole-number arithmetic decides, here and again in the verify scripts.
"""

from __future__ import annotations

import json
import math
import sys
from itertools import combinations, product
from pathlib import Path

import numpy as np

VOTERS = [(-96, 0, 40), (-96, 0, -40), (48, 84, 40), (48, 84, -40), (48, -84, 40), (48, -84, -40), (8, 0, 0), (-4, 7, 0), (-4, -7, 0)]
A = (93, 20)  # the radius 4.65
P = (0, 0, 4)
CENTRES = ((1130, 0, 0), (-561, 1000, 0), (-590, -982, 0))  # in units of 1/100
HALF = 256  # half the side of the first cube, whose centre is 0
UNIT = 4096  # all points are written in units of 1/UNIT
MAJORITY = 5

Cube = tuple[tuple[int, int, int], int]


def beaten_by(z: tuple[int, ...]) -> int:
    """The number of voters who are strictly closer to z (in units) than to P."""
    return sum(sum((z[i] - UNIT * v[i]) ** 2 for i in range(3)) < UNIT**2 * sum((P[i] - v[i]) ** 2 for i in range(3)) for v in VOTERS)


def empty(cube: Cube) -> bool:
    """At least five voters are nowhere in the cube closer than to P."""
    c, h = cube
    far = 0
    for v in VOTERS:
        nearest = sum(max(0, abs(c[i] - UNIT * v[i]) - h) ** 2 for i in range(3))
        far += nearest >= UNIT**2 * sum((P[i] - v[i]) ** 2 for i in range(3))
    return far >= MAJORITY


def close(cube: Cube, z: tuple[int, ...]) -> bool:
    """Every point of the cube is less than A away from z."""
    c, h = cube
    return A[1] ** 2 * sum((abs(z[i] - c[i]) + h) ** 2 for i in range(3)) < (A[0] * UNIT) ** 2


class Guess:
    """Points near a given point where at least five voters do not prefer them to P: on spheres about voters through P, on their circles and corners."""

    def __init__(self) -> None:
        self.v = np.array(VOTERS, float)
        self.p = np.array(P, float)
        self.r = np.linalg.norm(self.v - self.p, axis=1)
        corners, circles = [self.p], []
        for i, j in combinations(range(len(self.v)), 2):
            axis = self.v[j] - self.v[i]
            foot = self.v[i] + (self.p - self.v[i]) @ axis / (axis @ axis) * axis
            circles.append((foot, axis / np.linalg.norm(axis), np.linalg.norm(self.p - foot)))
        for i, j, k in combinations(range(len(self.v)), 3):
            normal = np.cross(self.v[j] - self.v[i], self.v[k] - self.v[i])
            if normal @ normal > 1e-9:
                corners.append(self.p - 2 * ((self.p - self.v[i]) @ normal) / (normal @ normal) * normal)
        self.corners = np.array(corners)
        self.foot, self.axis, self.radius = (np.array(x) for x in zip(*circles, strict=True))

    def near(self, y: np.ndarray) -> np.ndarray:
        away = y - self.v
        spheres = self.v + (self.r / np.maximum(np.linalg.norm(away, axis=1), 1e-9))[:, None] * away
        away = y - self.foot
        away = away - (away * self.axis).sum(1)[:, None] * self.axis
        circles = self.foot + (self.radius / np.maximum(np.linalg.norm(away, axis=1), 1e-9))[:, None] * away
        points = np.vstack([self.corners, spheres, circles, y[None, :]])
        far = (np.linalg.norm(points[:, None, :] - self.v[None], axis=2) >= self.r - 1e-7).sum(1)
        points = points[far >= MAJORITY]
        return points[np.argsort(np.linalg.norm(points - y, axis=1))[:3]]


def witness(cube: Cube, guess: Guess) -> tuple[int, ...] | None:
    y = np.array(cube[0], float) / UNIT
    for z in guess.near(y):
        outward = (z - y) / max(float(np.linalg.norm(z - y)), 1e-9)
        for push in (0, 1e-3, 4e-3, 1.5e-2):
            for step in ([outward, *np.eye(3), *-np.eye(3)] if push else [outward]):
                w = tuple(int(t) for t in np.rint((z + push * step) * UNIT))
                if close(cube, w) and beaten_by(w) <= len(VOTERS) - MAJORITY:
                    return w
    return None


def cover() -> tuple[str, list[list[int]]]:
    guess, tree, witnesses = Guess(), [], []
    stack: list[Cube] = [((0, 0, 0), HALF * UNIT)]
    while stack:
        cube = stack.pop()
        c, h = cube
        if empty(cube):
            tree.append("d")
            continue
        w = witness(cube, guess) if h <= 4 * UNIT else None
        if w:
            tree.append("w")
            witnesses.append(list(w))
            continue
        if h % 2 or h < UNIT // 64:
            raise RuntimeError(f"no witness near {c}")
        tree.append("s")
        half = h // 2
        stack += [((c[0] + s[0] * half, c[1] + s[1] * half, c[2] + s[2] * half), half) for s in reversed(list(product((-1, 1), repeat=3)))]
    return "".join(tree), witnesses


FIVE = ((4, 8), (6, 3), (11, 14), (1, 5), (9, 2.5))
LOWER = ((5.504, 4.998), (6.065, 5.935), (5.469, 4.525), (2, 0.5))  # three printed points, and the midpoint of the two in UPPER
UPPER = ((2, 2), (2, -1))
THOUSAND = 1000


def plane() -> dict[str, object]:
    """Lower bounds from a search on finer and finer grids for a point y; upper bounds from the pairs of voters. Both are rounded to 1/1000."""
    v = np.array(FIVE, float)
    square = np.stack(np.meshgrid(np.linspace(-1, 1, 41), np.linspace(-1, 1, 41)), -1).reshape(-1, 2)

    def third(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """The third largest of the gains |v - x| - |v - y|, for each y."""
        return np.sort(np.linalg.norm(v - x, axis=1) - np.linalg.norm(y[:, None] - v, axis=2), axis=1)[:, 2]

    lower, upper = [], []
    for x in np.array(LOWER):
        y, h = v.mean(0), 10.0
        while h > 0.01:
            trial = np.round(y + h * square, 3)
            y, h = trial[third(x, trial).argmax()], h / 4
        lower.append({"x": x, "y": y, "bound": math.floor(float(third(x, y[None])[0]) * THOUSAND)})
    for x in np.array(UPPER, float):
        r = np.linalg.norm(v - x, axis=1)
        pairs = {(i, j): (r[i] + r[j] - np.linalg.norm(v[i] - v[j])) / 2 for i, j in combinations(range(5), 2)}
        most = max(min(pairs[t] for t in combinations(three, 2)) for three in combinations(range(5), 3))
        upper.append({"x": x, "bound": math.ceil(float(most) * THOUSAND)})

    def units(p: np.ndarray) -> list[int]:
        return [round(float(t) * THOUSAND) for t in p]

    return {
        "unit": THOUSAND,
        "voters": [units(w) for w in v],
        "lower": [{**r, "x": units(r["x"]), "y": units(r["y"])} for r in lower],
        "upper": [{**r, "x": units(r["x"])} for r in upper],
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    tree, witnesses = cover()
    print(f"{tree.count('s')} cubes split, {tree.count('d')} without better points, {tree.count('w')} with a witness")
    record = {
        "voters": VOTERS, "radius": A, "point": P, "centres": CENTRES, "centre_unit": 100,
        "half_side": HALF, "unit": UNIT, "tree": tree, "witnesses": witnesses,
    }  # fmt: skip
    out.write_text(json.dumps(record) + "\n")
    out.with_name("plane_example.json").write_text(json.dumps(plane()) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
