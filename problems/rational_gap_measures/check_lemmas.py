"""Test the lemmas of PROOF.md on finite unions of intervals, from the definitions, with floating point numbers.

Run from the repo root: uv run python problems/rational_gap_measures/check_lemmas.py [--self-test]

The equilibrium measure of a union of intervals is found as the probability measure whose logarithmic potential is constant on the set, and the
Green function is the potential minus this constant. No formula of PROOF.md is used for them. This is evidence, not proof.
--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import math
import random
import sys

import numpy as np

Set = list  # end points of the intervals, in order


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def close(x: float, y: float, tolerance: float = 1e-7) -> bool:
    return abs(x - y) < tolerance


class Equilibrium:
    """On each interval, centre m and half-length r, the measure is a sum of c_n T_n(u) du/(pi sqrt(1 - u^2)), z = m + r u.

    The potential of the n-th part is log|J| + log(r/2) for n = 0 and -Re(J^-n)/n for n >= 1, where J + 1/J = 2 (z - m)/r and |J| >= 1
    (tested in section_1 by summation). The coefficients are found from the condition that the whole potential is constant on the set."""

    def __init__(self, ends: Set, terms: int = 24) -> None:
        self.bands = list(zip(ends[::2], ends[1::2], strict=True))
        self.terms = terms
        u = np.cos(np.pi * (np.arange(terms) + 0.5) / terms)
        points = np.concatenate([(a + b) / 2 + (b - a) / 2 * u for a, b in self.bands])
        size = len(points)
        matrix = np.zeros((size + 1, size + 1))
        matrix[:size, :size] = self.parts(points.astype(complex))
        matrix[:size, size] = -1
        matrix[size, 0:size:terms] = 1
        solution = np.linalg.solve(matrix, np.append(np.zeros(size), 1))
        self.c, self.constant = solution[:size], solution[size]
        self.masses = self.c[:: terms]

    def parts(self, z: np.ndarray) -> np.ndarray:
        columns = []
        for a, b in self.bands:
            u = (2 * z - a - b) / (b - a)
            root = np.sqrt(u - 1 + 0j) * np.sqrt(u + 1 + 0j)
            j = u + root
            columns.append(np.log(np.abs(j)) + math.log((b - a) / 4))
            columns += [-np.real(j ** (-n)) / n for n in range(1, self.terms)]
        return np.array(columns).T

    def green(self, z: object) -> np.ndarray:
        return self.parts(np.atleast_1d(np.asarray(z, dtype=complex))) @ self.c - self.constant

    def positions(self) -> list[float]:
        return list(np.cumsum(self.masses)[:-1])

    def mass_left_of(self, x: float) -> float:
        """The measure of the points up to x."""
        total = 0.0
        for i, (a, b) in enumerate(self.bands):
            c = self.c[i * self.terms : (i + 1) * self.terms]
            if x >= b:
                total += c[0]
            elif x > a:
                angle = math.acos((2 * x - a - b) / (b - a))
                total += c[0] * (1 - angle / math.pi) - sum(c[n] * math.sin(n * angle) / (n * math.pi) for n in range(1, self.terms))
        return total

    def heights(self) -> list[float]:
        out = []
        for (_, low), (high, _) in zip(self.bands, self.bands[1:], strict=False):
            for _ in range(8):  # g has one maximum on the gap
                x = np.linspace(low, high, 25)
                i = int(np.argmax(self.green(x)))
                low, high = x[max(i - 1, 0)], x[min(i + 1, 24)]
            out.append(float(self.green((low + high) / 2)[0]))
        return out


def with_gaps(positions: list[float], heights: list[float], first: list[float] | None = None) -> Set:
    """The set with smallest interval [-1, 1] and these positions and heights, by Newton's method for the lengths."""

    def ends(u: np.ndarray) -> Set:
        lengths = np.exp(np.append(u, 0.0))
        return list(np.concatenate([[-1.0], -1 + 2 * np.cumsum(lengths) / lengths.sum()]))

    def rest(u: np.ndarray) -> np.ndarray:
        e = Equilibrium(ends(u))
        return np.concatenate([np.array(e.positions()) - positions, np.log(np.array(e.heights()) / heights)])

    if first is None:
        first = [-1.0]
        for x, h in zip(positions, heights, strict=True):
            c, w = -math.cos(math.pi * x), math.sin(math.pi * x) * h * 0.7
            first += [max(c - w, (first[-1] + c) / 2), min(c + w, (1 + c) / 2)]
        first.append(1.0)
        for i in range(1, len(first)):
            first[i] = max(first[i], first[i - 1] + 1e-3)
    d = np.diff(first)
    u = np.log(d[:-1] / d[-1])
    now = rest(u)
    for _ in range(60):
        size = float(np.abs(now).max())
        if size < 1e-10:
            break
        jacobian = np.array([(rest(u + 1e-6 * e) - now) / 1e-6 for e in np.eye(len(u))]).T
        step = np.linalg.solve(jacobian, -now)
        t = min(1.0, 1.0 / float(np.abs(step).max()))
        while t > 1e-6 and not float(np.abs(rest(u + t * step)).max()) < size:
            t /= 2
        u = u + t * step
        now = rest(u)
    need(float(np.abs(now).max()) < 1e-8, "Newton's method did not end")
    return ends(u)


def inverse_image(r: list[float], ends: Set) -> Set:
    """The end points of r^(-1)(the set), coefficients from the highest degree."""
    out = []
    for e in ends:
        roots = np.roots(np.polysub(r, [e]))
        need(float(np.abs(roots.imag).max()) < 1e-6, "the inverse image is not real")
        out += list(roots.real)
    return sorted(out)


def close_sets(a: Set, b: Set, tolerance: float = 1e-6) -> bool:
    return len(a) == len(b) and max(abs(x - y) for x, y in zip(a, b, strict=True)) < tolerance


def section_1(change: str = "") -> None:
    """Lemma 1 for random unions of intervals."""
    angle = np.pi * (np.arange(4000) + 0.5) / 4000
    for z in (0.3 + 0.8j, -1.7 + 0j, 2 - 1j):  # the potentials of the parts, by summation
        whole = Equilibrium([-1.0, 2.0])
        t = 0.5 + 1.5 * np.cos(angle)
        for n in range(5):
            need(close(float(np.mean(np.log(np.abs(z - t)) * np.cos(n * angle))), float(whole.parts(np.array([z]))[0, n])), "potential of a part")
    rng = random.Random(4)
    for bands in (1, 2, 3, 4):
        ends = sorted(rng.uniform(-3, 3) for _ in range(2 * bands))
        ends = [x + 0.15 * i for i, x in enumerate(ends)]
        e = Equilibrium(ends)
        inside = np.concatenate([np.linspace(a, b, 41) for a, b in e.bands])
        need(float(np.abs(e.green(inside)).max()) < 1e-7, "g is not 0 on the set")
        need(min(e.masses) > 0 and close(sum(e.masses), 1), "masses")
        need(close(float(e.green(1e6 + 1e6j)[0]) - math.log(abs(1e6 + 1e6j)), -e.constant, 1e-5), "g at infinity")

        def theta(z: complex, e: Equilibrium = e) -> complex:
            """From the definition: pi minus the integral of arg(z - t), by summation over the measure, and i g(z)."""
            total = 0.0
            for i, (a, b) in enumerate(e.bands):
                density = sum(e.c[i * e.terms + n] * np.cos(n * angle) for n in range(e.terms))
                total += float(np.mean(np.angle(z - ((a + b) / 2 + (b - a) / 2 * np.cos(angle))) * density))
            return complex(math.pi - total, float(e.green(z)[0]))

        for x in np.linspace(ends[0] - 0.5, ends[-1] + 0.5, 23):
            need(close(theta(x + 1e-7j).real, math.pi * e.mass_left_of(x) * (0.5 if change == "half" else 1), 2e-3), "real part on the line")
        samples = [complex(rng.uniform(-4, 5), rng.uniform(0.01, 3)) for _ in range(40)]
        images = [theta(z) for z in samples]
        need(all(0 < w.real < math.pi and w.imag > 0 for w in images), "theta(H) is not in S")
        need(all((theta(z + 1e-4) - w).real > 0 for z, w in zip(samples, images, strict=True)), "Re theta' > 0")
        for low, high in zip(ends[1::2], ends[2::2], strict=False):
            values = e.green(np.linspace(low, high, 60)[1:-1])
            need(bool(np.all(np.diff(values, 2) < 0)) and float(values.min()) > 0, "g is concave and positive in a gap")


def section_2(change: str = "") -> None:
    """Lemma 2: sets with given positions and heights, from two different starting sets."""
    for positions, heights in (([0.37], [0.4]), ([1 / 9, 1 / 3], [0.1, 0.3]), ([0.2, 0.5, 0.9], [0.3, 0.05, 0.2])):
        one = with_gaps(positions, heights)
        count = 2 * len(positions) + 2
        other = with_gaps(positions, heights, first=list(np.linspace(-1, 1, count)))
        need(close_sets(one, other), "two different sets")
        e = Equilibrium(one)
        wanted = [h * (2 if change == "other heights" else 1) for h in heights]
        need(all(close(a, b) for a, b in zip([*e.positions(), *e.heights()], [*positions, *wanted], strict=True)), "positions and heights")


R_LIST = [([1.4, 0.2, -1.6], [-1.0, -0.2, 0.3, 1.0]), ([-1.7, 0.1, 1.9], [-1.0, 0.1, 0.5, 1.2]), ([5.2, 0.5, -4.3, -0.4], [-1.0, -0.6, 0.0, 1.0])]


def section_3(change: str = "") -> None:
    """Lemma 3 (b), (c), (d) and Lemma 4 for polynomials of degree 2 and 3 and sets of two intervals."""
    for r, inner in R_LIST:
        degree = len(r) - 1
        outer = inverse_image(r, inner)
        need(len(outer) == degree * len(inner), "number of end points")
        small, big = Equilibrium(inner), Equilibrium(outer)
        (s,), (height,) = small.positions(), small.heights()
        rises = np.polyval(r, outer[1]) > np.polyval(r, outer[0])
        wanted = {}
        for i in range(1, degree + 1):
            place = (i - 1 + s) / degree if rises == (i % 2 == 1) else (i - s) / degree
            wanted[place] = height / (degree if change != "height not divided" else 1)
        critical = sorted(np.roots(np.polyder(r)).real)
        for i, y in enumerate(critical, 1):
            wanted[i / degree] = float(small.green(np.polyval(r, y))[0]) / degree
        found = dict(zip(big.positions(), big.heights(), strict=True))
        need(len(found) == len(wanted), "number of gaps")
        for (x, h), (y, k) in zip(sorted(found.items()), sorted(wanted.items()), strict=True):
            need(close(x, y) and close(h, k), f"position {x} and height {h}, expected {y} and {k}")
        for i in range(1, degree):
            for x, h in found.items():
                if (i - 1) / degree + 1e-6 < x < i / degree - 1e-6:
                    mirror = 2 * i / degree - x if change != "shift" else x + 1 / degree
                    need(any(close(mirror, y) and close(h, k) for y, k in found.items()), "(d), mirror")
        for w in (0.15 + 0.4j, 3 - 2j, -0.05 + 0j):  # Lemma 4: the sum over the solutions of r(z) = w
            total = float(big.green(np.roots(np.polysub(r, [w]))).sum())
            need(close(total, float(small.green(w)[0])), "Lemma 4")


def section_4(change: str = "") -> None:
    """Lemma 5: sets with mirrored heights are inverse images under a polynomial of degree d, and a set without this symmetry is not."""

    def misfit(outer: Set, inner: Set, degree: int) -> float:
        """The end points of the outer set are mapped to those of the inner one, forwards and backwards in turn."""
        n = len(inner)
        images = [inner[i % n] if (i // n) % 2 == 0 else inner[n - 1 - i % n] for i in range(len(outer))]
        matrix = np.vander(outer, degree + 1)
        c = np.linalg.lstsq(matrix, np.array(images), rcond=None)[0]
        return float(np.abs(matrix @ c - images).max())

    for degree, s, h, between in ((2, 0.4, 0.35, [0.2]), (3, 0.3, 0.3, [0.12, 0.05])):
        gaps = {i / degree: between[i - 1] for i in range(1, degree)}
        for i in range(1, degree + 1):
            gaps[(i - 1 + s) / degree if i % 2 else (i - s) / degree] = h / degree
        if change == "one height changed":
            gaps[max(gaps)] = 0.3 * h
        items = sorted(gaps.items())
        outer = with_gaps([x for x, _ in items], [k for _, k in items])
        need(misfit(outer, with_gaps([s], [h]), degree) < 1e-6, f"no polynomial of degree {degree}")
    # The gaps at 1/9 and 1/3 have no mirror images under x -> 1 - x, so the set is not symmetric.
    ends = with_gaps([1 / 9, 1 / 3], [0.1, 0.3])
    need(max(abs(a + b) for a, b in zip(ends, reversed(ends), strict=True)) > 0.05, "a symmetric set")


def section_5(change: str = "") -> None:
    """(R_n) for the composition of three admissible polynomials of degrees 2, 3 and 2."""
    f = [[1.8, 0.0, -0.8 - 0.25], [4.6, 0.2, -3.6, -0.2], [2.3, 0.1, -1.4]]
    ends = [-1.0, 1.0]
    for p in reversed(f):
        ends = inverse_image(p, ends)
    e = Equilibrium(ends, 16)
    found = list(zip(e.positions(), e.heights(), strict=True))
    need(len(found) == 11 and all(close(x, i / 12) for i, (x, _) in enumerate(found, 1)), "positions")
    for n in (2, 6) if change != "degrees in the wrong order" else (3,):
        for j in range(1, n):
            for i in range(1, 12):
                if (j - 1) * 12 < i * n < j * 12:
                    need(close(found[i - 1][1], found[24 * j // n - i - 1][1]), f"(R) for {n}")


SECTIONS = {
    "Lemma 1": (section_1, ["half"]),
    "Lemma 2": (section_2, ["other heights"]),
    "Lemmas 3 and 4": (section_3, ["height not divided", "shift"]),
    "Lemma 5": (section_4, ["one height changed"]),
    "Theorem 2": (section_5, ["degrees in the wrong order"]),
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
                print(f"FAIL {name}: {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
