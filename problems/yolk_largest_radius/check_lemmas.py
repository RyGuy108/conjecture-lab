"""Test the steps of PROOF.md on examples, from the definitions.

Run from the repo root: uv run python problems/yolk_largest_radius/check_lemmas.py [--self-test]

This proves nothing; it looks for mistakes. --self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable
from itertools import combinations, product

import numpy as np

Array = np.ndarray
TINY = 1e-9


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def length(x: Array) -> Array:
    return np.sqrt((x * x).sum(-1))


def nearest(points: Array, c: Array) -> Array:
    """The point of the convex hull closest to c: the foot of the perpendicular on the span of some of the points, if it is in their hull."""
    best, found = math.inf, points[0]
    for size in range(1, min(len(points), points.shape[1] + 1) + 1):
        for chosen in combinations(points, size):
            p = np.array(chosen)
            sides = p[1:] - p[0]
            gram = sides @ sides.T
            if size > 1 and np.linalg.det(gram) < 1e-14:
                continue
            a = np.linalg.solve(gram, sides @ (c - p[0])) if size > 1 else np.zeros(0)
            if np.all(a >= -TINY) and a.sum() <= 1 + TINY:
                q = p[0] + a @ sides
                if length(q - c) < best:
                    best, found = float(length(q - c)), q
    return found


def distance(points: Array, c: Array) -> float:
    return float(length(nearest(points, c) - c))


def sphere(rng: np.random.Generator, count: int, m: int) -> Array:
    u = rng.normal(size=(count, m))
    return u / length(u)[:, None]


def ball(rng: np.random.Generator, count: int, m: int) -> Array:
    """Points of the unit ball, often on its boundary."""
    return sphere(rng, count, m) * rng.random((count, 1)) ** rng.choice([0, 0.2, 1])


def reach(voters: Array, u: Array, c: Array) -> Array:
    """From the definition, for unit vectors u: the largest distance from c to a median hyperplane x.u = t, |t - c.u| over all median t."""
    n = len(voters)
    heights = voters @ u.T
    levels = np.sort(heights, axis=0)
    median = (2 * (heights[None] >= levels[:, None] - TINY).sum(1) >= n) & (2 * (heights[None] <= levels[:, None] + TINY).sum(1) >= n)
    # for each u the median t form an interval whose ends are heights of voters
    return np.where(median, np.abs(levels - (u @ c)[None]), -1).max(0)


def section_1(change: str = "") -> None:
    """Lemma 0 at each centre c, and the interval of the median hyperplanes for even n."""
    rng = np.random.default_rng(1)
    for m, n in ((2, 3), (2, 5), (2, 7), (3, 3), (3, 5), (3, 7), (4, 5)):
        for _ in range(12):
            x, c = ball(rng, n, m), rng.normal(size=m) * 0.3
            size = (n + 1) // 2 - (change == "half")
            far = [np.array(s) for s in combinations(x, size)]
            dist = [distance(s, c) for s in far]
            # in the direction of the farthest hull, and in 2000 others
            i = int(np.argmax(dist))
            best = nearest(far[i], c) - c
            u = sphere(rng, 2000, m)
            if dist[i] > TINY:
                u = np.vstack([u, best / length(best)])
            value = float(reach(x, u, c).max())
            need(abs(value - dist[i]) < 1e-7, "Lemma 0")
    for _ in range(300):
        n, m = 2 * int(rng.integers(1, 5)), int(rng.integers(1, 4))
        x = ball(rng, n, m)
        u = sphere(rng, 1, m)[0]
        h = np.sort(x @ u)
        top, bottom = h[n - n // 2], h[n // 2 - 1]
        for t in [*h, *rng.uniform(-1, 1, 20)]:
            is_median = 2 * (h >= t).sum() >= n and 2 * (h <= t).sum() >= n
            need(is_median == (bottom <= t <= top), "median hyperplanes for even n")


def section_2(change: str = "") -> None:
    """Theorem 1 by random search below 1, and the equality case."""
    rng = np.random.default_rng(2)
    for n in (2, 4, 6):
        for m in (2, 3):
            u = sphere(rng, 1, m)[0]
            other = -u if change != "not opposite" else -0.9 * u
            x = np.array([u] * (n // 2) + [other] * (n // 2))
            for _ in range(30):
                c = rng.normal(size=m) * 0.5
                need(float(reach(x, np.array([u, -u]), c).max()) >= 1 - TINY, "Theorem 1, equality")
            for _ in range(20):
                y = ball(rng, n, m)
                need(float(reach(y, sphere(rng, 500, m), np.zeros(m)).max()) <= 1 + TINY, "Theorem 1, upper bound")


def delta(x: Array, y: Array) -> Array:
    return (1 - (x * y).sum(-1)) / np.sqrt((1 - (x * x).sum(-1)) * (1 - (y * y).sum(-1)))


def moved(x: Array, c: Array, sign: int = 1) -> Array:
    """The map g_c of section 3 for the rows of x, or its inverse for sign = -1: along c by the fraction, the part orthogonal to c by the root."""
    q = float(length(c))
    if q < 1e-15:
        return x
    axis = c / q
    along = x @ axis
    under = 1 + sign * q * along
    return ((along + sign * q) / under)[:, None] * axis + (1 - q * q) ** 0.5 * (x - along[:, None] * axis) / under[:, None]


def section_3(change: str = "") -> None:
    """Lemmas 1 and 2: the maps of the ball."""
    rng = np.random.default_rng(3)
    tight = 0.0
    for _ in range(400):
        m = int(rng.integers(2, 6))
        c = sphere(rng, 1, m)[0] * rng.random() ** 0.5 * 0.98
        x, y = 0.99 * ball(rng, 20, m), 0.99 * ball(rng, 20, m)
        gx, gy = moved(x, c), moved(y, c)
        q = float(length(c))
        under = (1 + x @ c) * (1 + y @ c)
        need(bool(np.allclose(1 - (gx * gy).sum(1), (1 - q * q) * (1 - (x * y).sum(1)) / under, atol=1e-9)), "(1)")
        need(bool(np.allclose(delta(gx, gy), delta(x, y), rtol=1e-6)), "Lemma 1, delta")
        need(bool(np.allclose(moved(gx, c, -1), x, atol=1e-8)) and bool(np.all(length(gx) < 1)), "Lemma 1, the inverse map")
        need(float(length(moved(np.zeros((1, m)), c)[0] - c)) < TINY, "g_c(0) = c")
        inner = rng.dirichlet(np.ones(4), 5) @ x[:4]
        need(all(distance(gx[:4], p) < 1e-6 for p in moved(inner, c)), "Lemma 1, hulls")
        t = rng.random()
        image = moved(t * np.vstack([sphere(rng, 300, m), c[None] / q, -c[None] / q]), c)
        centre = (1 - t * t) / (1 - q * q * t * t) * c if change != "the ball about c" else c
        largest = float(length(image - centre).max())
        need(largest <= t + TINY, "Lemma 2")
        tight = max(tight, largest / t)
    need(tight > 0.95, "Lemma 2 is nearly attained")


def half_space(a: Array, b: Array, c: Array, sign: int) -> tuple[Array, Array]:
    """The half spaces {z : u.z >= h}, |u| = 1, that the map g_c (sign = 1) or its inverse (sign = -1) makes of {x : a.x >= b}, for the rows of a."""
    q = float(length(c))
    if q > 1e-15:
        axis, along = c / q, a @ c / q
        a, b = (along + sign * q * b)[:, None] * axis + (1 - q * q) ** 0.5 * (a - along[:, None] * axis), b + sign * q * along
    size = length(a)
    return a / size[:, None], b / size


def hyperbolic_centre(x: Array, sets: list[list[int]]) -> tuple[Array, float, Array, Array]:
    """The point c of Lemma 3, the number t, and half spaces u.z >= h that contain hulls of the moved voters with h close to t. Every hull seen so
    far gives a half space that contains it; the next c is the best point for these half spaces, with a small penalty for far moves."""
    c, t = np.zeros(x.shape[1]), math.inf
    normals, levels = np.zeros((0, x.shape[1])), np.zeros(0)
    trial = c
    for _ in range(120):
        z = moved(x, trial, -1)
        feet = np.array([nearest(z[s], np.zeros(x.shape[1])) for s in sets])
        far = length(feet)
        chosen = far > 1e-9
        a, b = half_space(feet[chosen] / far[chosen][:, None], far[chosen], trial, 1)
        normals, levels = np.vstack([normals, a]), np.append(levels, b)
        if far.max() < t - 1e-9:
            c, t = trial, float(far.max())
        u, h = half_space(normals, levels, c, -1)
        # the weights w >= 0 of sum 1 with the largest w.h - |sum of w_i u_i|^2 / 2, nearly, and the move that they stand for
        y = nearest_of_many(np.column_stack([u * 10, 100 - h]))[:-1] / 10
        if float((h - u @ y).max()) > t - 1e-7 or t < 1e-6:
            break
        trial = moved(y[None] * min(1, 0.5 / max(1e-9, float(length(y)))), c)[0]
    return c, t, u, h


def section_4(change: str = "") -> None:
    """Lemma 3 with (2) to (6), and the bounds for t in sections 5 and 6."""
    rng = np.random.default_rng(4)
    largest = {}
    for case in range(240):
        n, m = ((3, 2), (5, 2), (5, 3), (5, 4), (5, 6), (7, 4))[case % 6]
        x = (sphere(rng, n, m) if case % 3 else ball(rng, n, m)) * 0.98
        if case % 5 == 4:  # near an equilateral triangle, where the bound 1/2 is nearly attained
            corners = np.zeros((3, m))
            corners[:, :2] = (1, 0), (-0.5, 0.75**0.5), (-0.5, -(0.75**0.5))
            x = 0.96 * corners[np.arange(n) % 3] + 0.02 * ball(rng, n, m)
        sets = [list(s) for s in combinations(range(n), (n + 1) // 2)]
        c, t, u, h = hyperbolic_centre(x, sets)
        z = moved(x, c, -1)
        need(all(distance(z[s], np.zeros(m)) <= t + 1e-9 for s in sets), "(2)")
        share = (1 - t * t) / (1 - float(c @ c) * t * t)  # the ball of Lemma 2 has its centre at this multiple of c
        need(all(distance(x[s], share * c) <= t + 1e-7 for s in sets), "Lemma 3, r(X) <= t")
        bound = ((n - 1) / (3 * n - 1)) ** 0.5 if change != "two fifths" else 0.4
        need(t <= min(bound, 0.5 if m <= 4 or n <= 5 else 1) + 1e-5, "the bounds for t")
        largest[n] = max(largest.get(n, 0), t)
        if t < 0.05:
            continue
        u = u[h > t - 1e-4]
        need(float(length(nearest_of_many(u))) < 1e-2, "(3)")
        inside = z @ u.T >= t - 1e-3  # voters, half spaces
        need(bool(np.all(2 * inside.sum(0) > n)), "(4)")
        for mine in inside:
            need(not mine.any() or float(length(nearest_of_many(u[mine]))) > t - 1e-3, "(5)")
        need(bool(np.all(u @ u.T > 2 * t * t - 1 - 1e-2)), "(6)")
    need(min(largest.values()) > 0.47, "the examples come close to 1/2")


def nearest_of_many(points: Array) -> Array:
    """The point of the convex hull of any number of points that is closest to 0, by Wolfe's method."""
    chosen = [int(np.argmin(length(points)))]
    weight = np.ones(1)
    for _ in range(500):
        p = weight @ points[chosen]
        gap = points @ p
        i = int(np.argmin(gap))
        if gap[i] > p @ p - 1e-13 or i in chosen:
            break
        chosen.append(i)
        weight = np.append(weight, 0.0)
        while True:
            k = len(chosen)
            q = points[chosen]
            system = np.zeros((k + 1, k + 1))
            system[0, 1:], system[1:, 0], system[1:, 1:] = 1, 1, q @ q.T
            foot = np.linalg.lstsq(system, np.eye(k + 1)[0], rcond=None)[0][1:]
            if np.all(foot > 1e-12):
                weight = foot
                break
            part = min(w / (w - f) for w, f in zip(weight, foot, strict=True) if f <= 1e-12 and w > f)
            weight = weight + part * (foot - weight)
            keep = [j for j in range(k) if weight[j] > 1e-12] or [int(np.argmax(weight))]
            chosen, weight = [chosen[j] for j in keep], weight[keep] / weight[keep].sum()
    return weight @ points[chosen]


def section_5(change: str = "") -> None:
    """Section 5: the octahedron, and the count of the voters."""
    rng = np.random.default_rng(5)
    faces = [np.array([(a, 0, 0), (0, b, 0), (0, 0, c)], float) for a, b, c in product((1, -1), repeat=3) if a * b * c == (1 if change != "all faces" else a * b * c)]
    need(all(sum(any(np.array_equal(p, q) for p in f) for q in g) == 1 for f, g in combinations(faces, 2)), "octahedron, common corners")
    feet = [nearest(f, np.zeros(3)) for f in faces]
    need(bool(np.allclose(sum(feet), 0)) and all(abs(length(q) - 3**-0.5) < TINY for q in feet), "octahedron, distances")
    for _ in range(300):
        k, many = int(rng.integers(1, 6)), int(rng.integers(2, 7))
        n = 2 * k + 1
        weight = rng.dirichlet(np.ones(many))
        of_voter = np.zeros(n)
        for w in weight:
            of_voter[rng.permutation(n)[: k + 1]] += w
        w = 1 - of_voter.max()
        need(of_voter.max() >= (k + 1) / n - TINY and w / (1 + w) <= (n - 1) / (3 * n - 1) + TINY, "the voter with the largest weight")


def division(sets: list[set[int]]) -> bool:
    """Whether the sets can be divided into three groups with (a) to (d) of Lemma 4."""

    def meet(chosen: list[int]) -> bool:
        return bool(set.intersection(*(sets[i] for i in chosen)))

    for label in product(range(3), repeat=len(sets)):
        groups = [[i for i, g in enumerate(label) if g == h] for h in range(3)]
        good = all(meet([i, *groups[h]]) for h in range(3) for i in groups[(h + 1) % 3])
        if good and not all(groups):
            good = all(meet(g) for g in groups if g)
        if good:
            return True
    return False


def section_6(change: str = "") -> None:
    """Lemma 4: its inequalities at random numbers. The bound 1/2: the graphs with five vertices, and divisions of random majorities."""
    rng = np.random.default_rng(6)
    for _ in range(3000):
        # a vector W = rho a e and a unit vector u with |W + s u| > (a + s)/2 for all s >= 0
        a, rho = rng.random() + 0.01, rng.uniform(0.5, 1)
        g = rho * rng.uniform(-1, 1)  # g = W.u / a
        s = np.concatenate([np.linspace(0, 4 * a, 2001), [10 * a, 1000 * a]])
        if np.all(rho * rho * a * a + 2 * s * a * g + s * s > (a + s) ** 2 / 4):
            p = (0.75 * (rho * rho - 0.25)) ** 0.5
            need(g > 0.25 - p - 1e-3 + (0.1 if change == "larger g" else 0), "g > 1/4 - p")

    def h(a: Array, b: Array) -> Array:
        return np.where(b <= a, b * b, 2 * a * b - a * a)

    a, b = rng.random((2, 500))
    p = np.linspace(0, 0.75, 1501)[:, None]
    need(bool(np.allclose((4 / 3 * a * a * p * p - 2 * a * b * p).min(0), -0.75 * h(a, b), atol=1e-5)), "the least value over p")
    a, b, c = rng.dirichlet(np.ones(3) * 0.7, 200000).T
    factor = 3 if change != "larger factor" else 3.1
    bracket = 1 - factor * (h(a, b) + h(b, c) + h(c, a))
    need(float(bracket.min()) > -1e-12 and float(bracket.min()) < 1e-3, "the bracket in (7)")
    pairs = list(combinations(range(5), 2))
    for chosen in range(1 << 10):
        edges = [set(e) for i, e in enumerate(pairs) if chosen >> i & 1]
        avoided = all(any(v not in e for e in edges) for v in range(5))
        covered = all(any(v in e for e in edges) for v in range(5))
        if covered and (avoided or change == "stars allowed"):
            found = any(len(e & f) == 1 and not (e | f) & g for e, f in combinations(edges, 2) for g in edges)
            need(found, "the edges a'b', a'c', d'e'")
    tested = 0
    for _ in range(4000):
        n, many = int(rng.choice([3, 5, 7, 9])), int(rng.integers(2, 6))
        size = (n + 1) // 2 - (change == "smaller sets")
        sets = [set(rng.permutation(n)[:size].tolist()) for _ in range(many)]
        if not set.intersection(*sets):
            tested += 1
            need(division(sets), "a division into three groups")
    need(tested > 800, "enough families without a common voter")


def least_radius(x: Array, u: Array) -> float:
    """The least over c in the plane of the largest distance to a median line with normal in u, by finer and finer grids (a convex function)."""
    n = len(x)
    top = np.sort(x @ u.T, axis=0)[n // 2]
    grid = np.stack(np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 9)), -1).reshape(-1, 2)
    c, h, best = np.zeros(2), 0.6, math.inf
    while h > 1e-4:
        trial = c + h * grid
        value = np.abs(top - trial @ u.T).max(1)
        i = int(np.argmin(value))
        c, best = trial[i], min(best, float(value[i]))
        h *= 0.6
    return best


def section_7(change: str = "") -> None:
    """Theorem 3: in the plane for all choices of 5 voters, and samples of 7, from a finite set; in space the construction on random examples."""
    rng = np.random.default_rng(4)
    a = np.arange(360) * math.pi / 360
    lines = np.stack([np.cos(a), np.sin(a)], 1)
    places = [np.array((math.cos(t), math.sin(t))) for t in np.arange(12) * math.pi / 6]
    places = [places[i] for i in (0, 2, 4, 6, 8, 10, 3)] + [np.array((0.0, 0.0)), 0.7 * places[2], 0.55 * places[2], 0.4 * places[2], 0.6 * places[8], np.array((-0.6, 0.6))]
    triangles = [np.array([places[i] for i in t]) for t in ((0, 2, 4), (1, 3, 5))]
    equal = 0
    choices = [tuple(sorted(rng.integers(0, len(places), n))) for n in (5, 7) for _ in range(500)]
    choices += [tuple(sorted([0, 2, 4, *rng.integers(0, len(places), n - 3)])) for n in (3, 5, 7) for _ in range(800)]
    for chosen in sorted(set(choices)):
        x = np.array([places[i] for i in chosen])
        n = len(x)
        # no other inscribed equilateral triangle has a corner at one of the places except the one through places[6], whose other corners are empty
        caps = any(all(2 * (x @ -t >= 0.5 - TINY).sum() > n for t in triangle) for triangle in triangles)
        if change == "corners only":
            caps = any(all(any(np.allclose(p, t) for t in triangle) for p in x) and all((length(x - t) < TINY).sum() * 2 < n for t in triangle) for triangle in triangles)
        r = least_radius(x, lines)
        need(r <= 0.5 + 1e-3, "Theorem 2")
        need(caps == (r > 0.5 - 2e-3), "Theorem 3 in the plane")
        equal += caps
    need(equal > 25, "enough extremal examples")
    for _ in range(200):
        e = np.array((0.0, 0, 1))
        while True:
            t = rng.uniform(0, 2 * math.pi, 3)
            y = np.stack([np.cos(t) * 0.75**0.5, np.sin(t) * 0.75**0.5, np.full(3, -0.5)], 1)
            if distance(y, -e / 2) < TINY:
                break
        w = int(rng.integers(1, 4))
        level = -0.5 if change != "lower circle" else -0.4
        more = rng.uniform(0, 2 * math.pi, w)
        # the pole n' = (n-1)/2 = w + 1 times, the three y_i and w - 1 further points of the circle
        extra = np.stack([np.cos(more) * 0.75**0.5, np.sin(more) * 0.75**0.5, np.full(w, level)], 1)[: w - 1]
        x = np.vstack([[e] * (w + 1), y if change != "lower circle" else y + (0, 0, 0.1), extra])
        n = len(x)
        for u in [-e, *(y + e)]:
            need(abs(length(u) - 1) < TINY and 2 * (x @ u >= 0.5 - TINY).sum() > n, "the example in space: caps")
        # the hulls of the majorities at the centre 0
        need(max(distance(np.array(s), np.zeros(3)) for s in list(combinations(x, (n + 1) // 2))[:40]) <= 0.5 + 1e-8, "the example in space: upper bound")


def section_8(change: str = "") -> None:
    """Section 8: near an ideal triangle a hyperbolic ball with radius below artanh(s/2) misses a side."""
    rng = np.random.default_rng(8)
    turn = np.array([0, 2, 4]) * math.pi / 3
    for _ in range(300):
        m, s = int(rng.integers(2, 5)), rng.uniform(0.3, 0.999)
        normal = np.zeros((3, m))
        normal[:, 0], normal[:, 1] = -np.cos(turn), -np.sin(turn)
        need(all(abs(float(-s * normal[j] @ normal[i]) - s / 2) < TINY for i in range(3) for j in range(3) if i != j), "the side through two places")
        c = 0.98 * ball(rng, 1, m)[0] * (change != "larger radius")
        least = []
        for v in normal:
            x = 0.99999 * ball(rng, 3000, m)
            x = x - (x @ v)[:, None] * v
            x = x * (1 - s * s / 4) ** 0.5 + s / 2 * v  # points of the hyperplane x.v = s/2 in the ball
            least.append(float(delta(c[None], x).min()))
        need(max(least) >= 1 / (1 - s * s / 4) ** 0.5 + (0.05 if change == "larger radius" else 0) - TINY, "the distance of a side")


SECTIONS: dict[str, tuple[Callable[..., None], list[str]]] = {
    "section 1": (section_1, ["half"]),
    "section 2": (section_2, ["not opposite"]),
    "section 3": (section_3, ["the ball about c"]),
    "section 4": (section_4, ["two fifths"]),
    "section 5": (section_5, ["all faces"]),
    "section 6": (section_6, ["larger g", "larger factor", "stars allowed", "smaller sets"]),
    "section 7": (section_7, ["corners only", "lower circle"]),
    "section 8": (section_8, ["larger radius"]),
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
