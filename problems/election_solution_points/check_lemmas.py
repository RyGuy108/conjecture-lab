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
    """Theorem 1 for the finagle radius: descents in the plane from different starts end at one point."""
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


Sets = list[tuple[int, ...]]
TOVEY = np.array([(4, 8), (6, 3), (11, 14), (1, 5), (9, 2.5)])
PRINTED = (((5.504, 4.998), 0.261), ((6.065, 5.935), 0.235), ((5.469, 4.525), 0.251))


def least_sets(family: list[set[int]]) -> Sets:
    """The minimal sets of a family; they are enough for both radii, since a smaller coalition has a larger set of common gains."""
    return sorted({tuple(sorted(s)) for s in family if not any(t < s for t in family)})


def majority(weights: Array) -> Sets:
    n = len(weights)
    return least_sets([set(s) for k in range(1, n + 1) for s in combinations(range(n), k) if 2 * sum(weights[i] for i in s) > sum(weights)])


def any_game(rng: np.random.Generator, n: int) -> Sets:
    """A random family of sets that pairwise meet, to which no set can be added: the winning sets of a proper simple game."""
    family: list[set[int]] = []
    every = [set(s) for k in range(1, n + 1) for s in combinations(range(n), k)]
    for i in rng.permutation(len(every)):
        if (len(every[i]) > 1 or rng.random() < 0.02) and all(every[i] & t for t in family):
            family.append(every[i])
    return least_sets(family)


def equal_gains(voters: Array, radius: Array) -> list[Array]:
    """For the voters of one coalition and their distances from the points x (points, voters): places y among which one has the largest least
    gain radius - |v - y|. There the voters with the least gain pull y in directions that balance, so y is a voter's place, or on the segment
    between two voters who gain the same, or a place where three voters gain the same."""
    places = [np.broadcast_to(v, (len(radius), 2)) for v in voters]
    for i, j in combinations(range(len(voters)), 2):
        apart = float(length(voters[i] - voters[j]))
        if apart > 1e-12:
            part = np.clip((apart + radius[:, i] - radius[:, j]) / (2 * apart), 0, 1)
            places.append(voters[i] + part[:, None] * (voters[j] - voters[i]))
    for chosen in combinations(range(len(voters)), 3):
        v, r = voters[list(chosen)], radius[:, list(chosen)]
        sides = 2 * (v[1:] - v[0])
        if abs(np.linalg.det(sides)) < 1e-9:
            continue
        # |y - v_i| = r_i - d for all three: the differences of the squares are linear in y and d, so y = p + d q, and one equation in d is left
        inverse = np.linalg.inv(sides)
        p = ((v[1:] ** 2).sum(1) - (v[0] ** 2).sum() - r[:, 1:] ** 2 + r[:, :1] ** 2) @ inverse.T
        q = 2 * (r[:, 1:] - r[:, :1]) @ inverse.T
        square, middle, rest = (q * q).sum(1) - 1, ((p - v[0]) * q).sum(1) + r[:, 0], ((p - v[0]) ** 2).sum(1) - r[:, 0] ** 2
        square = np.where(np.abs(square) < 1e-12, 1e-12, square)
        root = np.sqrt(np.maximum(middle**2 - square * rest, 0))
        places += [p + ((sign * root - middle) / square)[:, None] * q for sign in (1, -1)]
    return places


def gains(voters: Array, sets: Sets, x: Array) -> tuple[Array, Array]:
    """For each point x (one per row) and each coalition the largest d such that, for some y, every member v has |v - x| - |v - y| >= d, and
    such a y. Every value is computed at a place y, so it can only be too small."""
    x = np.atleast_2d(x)
    radius = length(x[:, None] - voters)
    value, y = np.zeros((len(x), len(sets))), np.zeros((len(x), len(sets), 2))
    row = np.arange(len(x))
    for j, s in enumerate(sets):
        places = np.stack(equal_gains(voters[list(s)], radius[:, list(s)]), 1)  # points, places, 2
        least = (radius[:, None, list(s)] - length(places[:, :, None] - voters[list(s)])).min(-1)
        i = least.argmax(1)
        value[:, j], y[:, j] = least[row, i], places[row, i]
    return value, y


def epsilon(voters: Array, sets: Sets, x: Array) -> Array:
    return np.maximum(gains(voters, sets, x)[0].max(1), 0)


def games(rng: np.random.Generator, count: int) -> list[tuple[Array, Sets]]:
    out = []
    for i in range(count):
        n = int(rng.integers(3, 7))
        v = rng.normal(size=(n, 2)) * ((1, 1), (1, 0.2))[i % 2]
        out.append((v, majority(rng.integers(1, 5, n)) if i % 3 else any_game(rng, n)))
    return out


def one_piece(cells: Array, corners: bool) -> bool:
    """Whether the cells marked in a square array hang together, over their sides and, if corners is true, also over their corners."""
    left = {(int(i), int(j)) for i, j in np.argwhere(cells)}
    if not left:
        return True
    steps = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (corners or not (a and b))]
    stack = [left.pop()]
    while stack:
        i, j = stack.pop()
        for a, b in steps:
            if (i + a, j + b) in left:
                left.remove((i + a, j + b))
                stack.append((i + a, j + b))
    return not left


def section_2_epsilon(change: str = "") -> None:
    """Section 2 for the epsilon radius of random simple games in the plane."""
    rng = np.random.default_rng(5)
    turn = np.arange(72) * math.pi / 36
    around = np.stack([np.cos(turn), np.sin(turn)], 1)
    positive = 0
    for v, sets in games(rng, 200):
        if change == "disjoint coalitions":
            sets = [(0,), tuple(range(1, len(v)))]
        # (A): the numbers M_S(u) = least v.u over the coalition S
        low = np.array([(v[list(s)] @ around.T).min(0) for s in sets])
        need(bool(np.all(low[:, None] + np.roll(low, 36, axis=1)[None] <= 1e-12)), "(A)")
        x = rng.normal(size=(4, 2)) * 1.2
        value, y = gains(v, sets, x)
        eps = np.maximum(value.max(1), 0)
        # the definition: no y at all gives every member of a coalition more than eps(x)
        tried = x[:, None] + rng.normal(size=(4, 400, 2)) * eps.max()
        won = length(x[:, None] - v)[:, None] - length(tried[:, :, None] - v)
        need(all(bool(np.all(won[:, :, list(s)].min(-1).max(1) <= eps + 1e-9)) for s in sets), "the definition of the epsilon radius")
        for i in range(len(x)):
            if eps[i] < 0.02:
                continue
            j = int(value[i].argmax())
            s, away = list(sets[j]), y[i, j] - x[i]
            # Lemma 2: points of the disc, given by a direction u and t > 0 from x, have t < 2 (M_S(u) - x.u)
            p = y[i, j] + 0.999 * eps[i] * around - x[i]
            t = length(p)
            need(bool(np.all(t < 2 * ((v[s] - x[i]) @ (p / t[:, None]).T).min(0) + 1e-4)), "Lemma 2")
            need(float(length(away)) >= eps[i] - 1e-4, "x is not inside a critical disc")
            # Lemma 3: moves e with e.u <= 0 for all directions u from x to the disc, up to the two extreme ones
            half = math.asin(min(1, eps[i] / float(length(away))))
            middle = math.atan2(-away[1], -away[0]) + (math.pi if change == "towards the disc" else 0)
            for part in (0, -0.9, 0.9, -1, 1):
                b = middle + part * (math.pi / 2 - half)
                e = np.array((math.cos(b), math.sin(b)))
                grown = epsilon(v, sets, x[i] + np.outer((0.1, 0.4), e))
                need(bool(np.all(grown > eps[i] + (1e-4 if abs(part) < 1 else -1e-5))), "Lemma 3")
        # Theorem 1: descents from four starts
        x, step = np.array([(1.5, 0), (-1.5, 0.5), (0, -1.2), (0.2, 0.9)]) + v.mean(0), 0.4
        eps = epsilon(v, sets, x)
        while step > 1e-4:
            trial = epsilon(v, sets, (x[:, None] + step * around[::6]).reshape(-1, 2)).reshape(4, 12)
            i = trial.argmin(1)
            better = trial.min(1) < eps - 1e-7
            if change == "one stops early":
                better[3] = False
            x = np.where(better[:, None], x + step * around[::6][i], x)
            eps = np.where(better, trial.min(1), eps)
            step *= 1 if better.any() else 0.5
        if eps.min() < 0.005:
            need(eps.max() < 0.005, "Theorem 1, only core points")
            continue
        positive += 1
        need(float(eps.max() - eps.min()) < 1e-3 and max(float(length(a - b)) for a in x for b in x) < 0.05, "Theorem 1, one minimum")
        # Lemma 4 at the minimum: each e has a nearly critical disc whose directions are nearly in the half plane e.u <= 0
        value, y = gains(v, sets, x[:1])
        near = [j for j in range(len(sets)) if value[0, j] > value[0].max() - 3e-3]
        away = y[0, near] - x[0]
        half = np.arcsin(np.minimum(1, value[0, near] / length(away)))
        lean = np.arccos(np.clip((around @ away.T) / length(away), -1, 1)) - half  # the least angle between e and a direction to the disc
        need(bool(np.all(lean.max(1) > math.pi / 2 - 0.1)), "Lemma 4")
    need(positive > 120, "enough games without a core point")


def section_2_levels(change: str = "") -> None:
    """Theorem 4: the sets of the points with epsilon radius at most c hang together and have no holes, on a grid."""
    rng = np.random.default_rng(6)
    line = np.linspace(-1, 1, 49)
    for v, sets in games(rng, 60):
        reach = 1.6 * float(length(v - v.mean(0)).max())
        x = np.stack(np.meshgrid(line, line, indexing="ij"), -1).reshape(-1, 2) * reach + v.mean(0)
        eps = epsilon(v, sets, x)
        if change == "two centres":
            eps = np.minimum(eps, epsilon(v + (reach, 0), sets, x) + 0.01)
        eps = eps.reshape(49, 49)
        frame = min(eps[0].min(), eps[-1].min(), eps[:, 0].min(), eps[:, -1].min())
        for part in (0.15, 0.3, 0.5, 0.7, 0.9):
            level = eps.min() + part * (frame - eps.min())
            need(one_piece(eps <= level, True) and one_piece(eps > level, False), "Theorem 4")


def section_5(change: str = "") -> None:
    """Section 5: the five voters of Tovey's example, and what a test without its last two steps gives."""
    sets = majority(np.ones(5))
    points = np.array([p for p, _ in PRINTED])
    eps = epsilon(TOVEY, sets, points)
    need(bool(np.allclose(eps, (0.7988, 0.6436, 1.0059), atol=2e-4)), "the epsilon radius at the three points")
    least = epsilon(TOVEY, sets, np.array([(5.1784, 5.7557)]))[0]
    need(abs(least - 0.44254) < 1e-4, "the least epsilon radius")
    near = np.array([(5.1784 + s * math.cos(t), 5.7557 + s * math.sin(t)) for s in (0.05, 0.5, 2) for t in np.arange(12) * math.pi / 6])
    need(float(epsilon(TOVEY, sets, near).min()) > least, "a minimum")
    # three open discs with radii |v - x| - e: steps 1 and 2 only ask whether each two of them meet, and whether a centre is in the other two
    for (p, printed), true in zip(PRINTED, eps, strict=True):
        r = length(TOVEY - p)
        short = 0.0
        for s in combinations(range(5), 3):
            pairs = min((r[i] + r[j] - length(TOVEY[i] - TOVEY[j])) / 2 for i, j in combinations(s, 2))
            centres = max(min([r[i], *(r[j] - length(TOVEY[i] - TOVEY[j]) for j in s if j != i)]) for i in s)
            short = max(short, min(pairs, centres))
        found = float(true) if change == "the whole test" else short
        need(0 <= found - printed < 1e-3, "steps 1 and 2 alone give the printed values")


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
    "section 2, finagle radius": (section_2, ["stuck"]),
    "section 2, epsilon radius": (section_2_epsilon, ["disjoint coalitions", "towards the disc", "one stops early"]),
    "section 2, level sets": (section_2_levels, ["two centres"]),
    "section 3": (section_3, ["power", "concave"]),
    "section 4": (section_4, ["larger radius", "out of the plane"]),
    "section 5": (section_5, ["the whole test"]),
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
