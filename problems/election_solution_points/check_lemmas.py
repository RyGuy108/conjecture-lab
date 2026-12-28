"""Test the steps of PROOF.md on examples, from the definitions.

Run from the repo root: uv run python problems/election_solution_points/check_lemmas.py [--self-test]

This proves nothing; it looks for mistakes. --self-test puts a wrong statement into each section and expects it to be noticed.
All sets that occur have the form {z : at least half of the voters v have |v - z| <= |v - b|} for a base point b, or the same with >=. They are
bounded by spheres about the voters through b. The distance of a point q from such a set is found by going through the points of the spheres,
of their common circles and of their common corners that are closest to q.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable
from itertools import combinations

import numpy as np

Array = np.ndarray
NINE = np.array([(-96, 0, 40), (-96, 0, -40), (48, 84, 40), (48, 84, -40), (48, -84, 40), (48, -84, -40), (8, 0, 0), (-4, 7, 0), (-4, -7, 0)], float)


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def length(x: Array) -> Array:
    return np.sqrt((x * x).sum(-1))


class HalfSet:
    """{z : at least half of the voters have |v - z| >= |v - b|}, or <= if inner is true, in the plane or in space."""

    def __init__(self, voters: Array, base: Array, inner: bool = False) -> None:
        self.v, self.b, self.inner = voters, base, inner
        self.r = length(voters - base)
        m = voters.shape[1]
        corners, circles = [base], []
        for i, j in combinations(range(len(voters)), 2):
            axis = voters[j] - voters[i]
            if axis @ axis < 1e-12:
                continue
            foot = voters[i] + (base - voters[i]) @ axis / (axis @ axis) * axis
            if m == 2:
                corners.append(2 * foot - base)  # the second common point of two circles through b
            else:
                circles.append((foot, axis / length(axis), length(base - foot)))
        if m == 3:
            for i, j, k in combinations(range(len(voters)), 3):
                normal = np.cross(voters[j] - voters[i], voters[k] - voters[i])
                if normal @ normal > 1e-9:
                    corners.append(base - 2 * ((base - voters[i]) @ normal) / (normal @ normal) * normal)
        self.corners, self.circles = np.array(corners), circles

    def holds(self, z: Array) -> Array:
        d = length(z[..., None, :] - self.v)
        good = d <= self.r + 1e-9 if self.inner else d >= self.r - 1e-9
        return 2 * good.sum(-1) >= len(self.v)

    def distance(self, q: Array) -> Array:
        """The distances of the points q (one per row) from the set."""
        q = np.atleast_2d(q)
        near = [q[:, None, :], np.broadcast_to(self.corners, (len(q), *self.corners.shape))]
        away = q[:, None, :] - self.v
        near.append(self.v + (self.r / np.maximum(length(away), 1e-12))[..., None] * away)
        if self.circles:
            foot, axis, radius = (np.array(x) for x in zip(*self.circles, strict=True))
            away = q[:, None, :] - foot
            away = away - (away * axis).sum(-1)[..., None] * axis
            near.append(foot + (radius / np.maximum(length(away), 1e-12))[..., None] * away)
        points = np.concatenate(near, axis=1)
        return np.where(self.holds(points), length(points - q[:, None, :]), np.inf).min(1)


def largest(value: Callable[[Array], Array], centre: Array, half: float, tiny: float = 1e-6, keep: int = 6) -> float:
    """The largest value of a function near a centre: a first set of points, then finer grids about the best of them. In the plane the first
    points are on circles about the centre with radii in a geometric series, since the win set can have small parts close to it."""
    m = len(centre)
    if m == 2:
        a = np.arange(36) * math.pi / 18
        radii = half * 2.0 ** (-np.arange(20) / 2)
        offsets = (radii[:, None, None] * np.stack([np.cos(a), np.sin(a)], 1)).reshape(-1, 2)
        first = np.repeat(radii / 6, len(a))
    else:
        offsets = half * np.stack(np.meshgrid(*[np.linspace(-1, 1, 15)] * m), -1).reshape(-1, m)
        first = np.full(len(offsets), half / 7)
    small = np.stack(np.meshgrid(*[np.linspace(-1, 1, 5)] * m), -1).reshape(-1, m)
    values = value(centre + offsets)
    best = -math.inf
    for i in np.argsort(-values)[:keep]:
        place, top, h = centre + offsets[i], values[i], first[i]
        while h > tiny:
            trial = value(place + h * small)
            j = int(np.argmax(trial))
            if trial[j] > top + 1e-13:
                place, top = place + h * small[j], trial[j]
            h *= 0.6
        best = max(best, float(top))
    return best


def finagle(voters: Array, x: Array, tiny: float = 1e-5) -> float:
    """The finagle radius: the largest distance from a point y to the points that do not beat x. That this agrees for each y with the distance
    in the definition, from x to the points that do not lose to y, is Lemma 1, and section_1 compares the two."""
    return largest(HalfSet(voters, x).distance, x, float(length(voters - x).max()) / 1.5, tiny, keep=3)


def median_height(voters: Array, u: Array) -> Array:
    """M(u) for majority rule: the largest t such that more than half of the voters have v.u >= t."""
    return np.sort(voters @ u.T, axis=0)[(len(voters) - 1) // 2]


def turned(rng: np.random.Generator, count: int, m: int) -> Array:
    u = rng.normal(size=(count, m))
    return u / length(u)[:, None]


def section_1(change: str = "") -> None:
    """Formulas (1) to (3), and Lemma 1 for each y: the distance from x to the points that do not lose to y is the inradius of Win(x) at y."""
    rng = np.random.default_rng(1)
    for m in (2, 3):
        for _ in range(150):
            n = int(rng.integers(3, 8))
            v = rng.normal(size=(n, m))
            x, e = rng.normal(size=m), rng.normal(size=m)
            u = turned(rng, 40, m)
            top = median_height(v, u)
            r = 2 * (top - u @ x)
            t = np.abs(rng.normal(size=40)) * (2 if change != "half" else 1)
            points = x + (t if change != "half" else 2 * t)[:, None] * u
            better = 2 * (length(points[:, None] - v) < length(v - x)).sum(1) > n
            need(bool(np.all(better == (t < r))), "(1)")
            need(bool(np.all(top + median_height(v, -u) < 1e-12)), "(2)")
            need(bool(np.allclose(2 * (top - u @ (x + e)), r - 2 * u @ e)), "(3)")
            y = x + rng.normal(size=(12, m)) * 0.7
            ball_in_win_set = HalfSet(v, x).distance(y)
            for i in range(len(y)):
                all_beaten = float(HalfSet(v, y[i], inner=True).distance(x)[0])
                other = float(ball_in_win_set[i]) if change != "point reflection" else float(length(y[i] - x)) * (ball_in_win_set[i] > 0)
                need(abs(all_beaten - other) < 1e-7, "Lemma 1 at one y")


def section_2(change: str = "") -> None:
    """Theorem 1: descents on the finagle radius in the plane from different starts end at one point."""
    rng = np.random.default_rng(2)
    around = [np.array((math.cos(a), math.sin(a))) for a in np.arange(8) * math.pi / 4]
    for n in (3, 5, 6, 7):
        v = rng.normal(size=(n, 2))
        if n == 6:  # two voters near each corner of a triangle, so that there is no core point
            v = v / 10 + np.array([(1, 0), (1, 0), (-0.5, 0.9), (-0.5, 0.9), (-0.5, -0.9), (-0.5, -0.9)])
        ends = []
        for start in range(3):
            x = rng.normal(size=2) * 0.6
            value, step = finagle(v, x), 0.25
            while step > 8e-3:
                trials = [(finagle(v, x + step * d), i) for i, d in enumerate(around)]
                least, i = min(trials)
                if least < value - 1e-5 and not (change == "stuck" and start == 2):
                    x, value = x + step * around[i], least
                else:
                    step /= 2
            ends.append((x, value))
        need(max(length(x - y) for x, _ in ends for y, _ in ends) < 0.08, "Theorem 1, one minimum")
        x, value = min(ends, key=lambda e: e[1])
        need(all(finagle(v, x + 0.3 * d) > value + 1e-3 for d in around), "Theorem 1, strict minimum")


def section_3(change: str = "") -> None:
    """Section 3: the size of the win set by counting small squares and cubes against the integral, and its convexity."""
    rng = np.random.default_rng(3)
    a = (np.arange(720) + 0.5) * math.pi / 360
    circle = np.stack([np.cos(a), np.sin(a)], 1)
    h = (np.arange(60) + 0.5) / 30 - 1
    b = (np.arange(120) + 0.5) * math.pi / 60
    sphere = np.array([(math.sqrt(1 - s * s) * math.cos(t), math.sqrt(1 - s * s) * math.sin(t), s) for s in h for t in b])
    for m, u, total in ((2, circle, 2 * math.pi), (3, sphere, 4 * math.pi)):
        power = m if change != "power" else m - 1

        def size(v: Array, x: Array, u: Array = u, total: float = total, power: int = power, m: int = m) -> float:
            return 2**m / m * total * float((np.maximum(median_height(v, u) - u @ x, 0) ** power).mean())

        for _ in range(6):
            n = int(rng.choice([3, 5, 6]))
            v = rng.normal(size=(n, m))
            x, y = rng.normal(size=m), rng.normal(size=m)
            reach, count = float(length(v - x).max()) * 2, 500 if m == 2 else 90
            line = (np.arange(count) + 0.5) / count * 2 * reach - reach
            cells = np.stack(np.meshgrid(*[line] * m), -1).reshape(-1, m) + x
            votes = sum((((cells - w) ** 2).sum(1) < ((x - w) ** 2).sum()).astype(int) for w in v)
            counted = float((2 * votes > n).mean()) * (2 * reach) ** m
            need(abs(counted - size(v, x)) < 0.05 * (counted + 0.02 * reach**m), f"size of the win set in dimension {m}")
            middle = size(v, (x + y) / 2) + (0.5 * size(v, x) if change == "concave" else 0)
            need(middle < (size(v, x) + size(v, y)) / 2, "strictly convex")


def section_4(change: str = "") -> None:
    """Section 4: the nine voters. Lower bounds on the plane x3 = 0 at sample points, and values at three points by numerical search."""
    rng = np.random.default_rng(4)
    a = 4.65 if change != "larger radius" else 4.9
    centres = np.array([(11.3, 0, 0), (-5.61, 10, 0), (-5.9, -9.82, 0)])
    for _ in range(2000):
        x = np.append(rng.normal(size=2) * 10 ** rng.uniform(-2, 2.5), 0 if change != "out of the plane" else 3)
        y = max(centres, key=lambda c: -float(c @ x))
        gain = np.sort(length(NINE - x) - length(NINE - x - y))[4]  # five of the nine gain at least this much from x + y
        need(gain >= a - 1e-9, "the epsilon radius in the plane x3 = 0")
    for v, x in ((NINE, np.zeros(3)), (NINE, np.array((0.0, 0, 4))), (rng.normal(size=(5, 3)), np.zeros(3)), (rng.normal(size=(5, 2)), np.zeros(2))):
        outside, n = HalfSet(v, x), len(v)
        half = 14.0 if v is NINE else 3.0
        f = largest(outside.distance, x, half, keep=40)
        eps = largest(lambda y, v=v, x=x, n=n: np.sort(length(x - v) - length(y[:, None, :] - v), axis=1)[:, n // 2], x, half, keep=40)
        need(eps <= f + 1e-6, "epsilon radius at most finagle radius")
        if v is NINE:
            print(f"  at {tuple(int(t) for t in x)}: finagle radius about {f:.3f}, epsilon radius about {eps:.3f}")
            need((min(f, eps) >= 4.65) if x[2] == 0 else (max(f, eps) < 4.65), "values for the nine voters")


SECTIONS: dict[str, tuple[Callable[..., None], list[str]]] = {
    "section 1": (section_1, ["half", "point reflection"]),
    "section 2": (section_2, ["stuck"]),
    "section 3": (section_3, ["power", "concave"]),
    "section 4": (section_4, ["larger radius", "out of the plane"]),
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {error}")
                else:
                    print(f"FAIL: the wrong variant {change!r} of {name} was not noticed")
                    return 1
        else:
            try:
                section()
            except Wrong as error:
                print(f"FAIL {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
