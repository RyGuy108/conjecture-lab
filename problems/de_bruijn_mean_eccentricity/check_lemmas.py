"""Test the numbered statements of PROOF.md on small cases computed from the definitions. Not a proof.

    uv run python problems/de_bruijn_mean_eccentricity/check_lemmas.py               # some seconds
    uv run python problems/de_bruijn_mean_eccentricity/check_lemmas.py --self-test   # wrong variants must be noticed

Sets of words are listed word by word, distances come from breadth-first search along the arcs of the definition, and probabilities are counts of
words. All arithmetic is exact (int and Fraction).
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction
from itertools import product

Word = tuple[int, ...]
Move = tuple[tuple[int, ...], dict[int, int]]  # (S, f)


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


# ---- definitions ---------------------------------------------------------------------------------------------------


def words(d: int, D: int) -> list[Word]:
    return list(product(range(d), repeat=D))


def made(x: Word, move: Move, d: int) -> set[Word]:
    """All words that the move makes from x."""
    places, f = move
    return {y for y in words(d, len(x)) if all(y[p] == x[f[p]] for p in places)}


def shifts(x: Word, d: int) -> set[Word]:
    return {(*x[1:], b) for b in range(d)} | {(b, *x[:-1]) for b in range(d)}


def layers(x: Word, near) -> dict[Word, int]:
    """Distances from x by breadth-first search; words that cannot be reached are left out."""
    dist = {x: 0}
    front = [x]
    while front:
        after = []
        for u in front:
            for y in near(u):
                if y not in dist:
                    dist[y] = dist[u] + 1
                    after.append(y)
        front = after
    return dist


def random_move(rng: random.Random, D: int, injective: bool = True) -> Move:
    places = tuple(p for p in range(D) if rng.random() < 0.7)
    targets = rng.sample(range(D), len(places)) if injective else [rng.randrange(D) for _ in places]
    return places, dict(zip(places, targets, strict=True))


# ---- section 1 -----------------------------------------------------------------------------------------------------


def lemma1(change: str = "") -> None:
    rng = random.Random(1)
    for _ in range(1500):
        d, D = rng.choice([(2, 2), (2, 3), (2, 4), (3, 2), (3, 3)])
        a = rng.randrange(d)
        weights = []
        for _ in range(D):
            mu = [Fraction(rng.randrange(0, 5)) for _ in range(d)]
            if change != "any letter":
                mu[a] = min(mu)
            weights.append(mu)
        family = []
        for _ in range(rng.randrange(1, 6)):
            places = [p for p in range(D) if rng.random() < 0.6]
            family.append({p: rng.randrange(d) for p in places})
        other = [{p: a for p in w} for w in family]
        if change == "a place fewer" and len(other[0]) > 0:
            other[0].popitem()

        def weight(sets: list[dict[int, int]], weights=weights, d=d, D=D) -> Fraction:
            total = Fraction(0)
            for y in words(d, D):
                if any(all(y[p] == c for p, c in w.items()) for w in sets):
                    term = Fraction(1)
                    for p in range(D):
                        term *= weights[p][y[p]]
                    total += term
            return total

        need(weight(family) >= weight(other), f"Lemma 1, d = {d}, D = {D}, {family}, a = {a}")


# ---- section 2 -----------------------------------------------------------------------------------------------------


def lemma2(change: str = "") -> None:
    """The words made by a sequence of moves are one set of prescribed letters, whose places and sources do not depend on x."""
    rng = random.Random(2)
    for _ in range(250):
        d, D = rng.choice([(2, 2), (2, 3), (2, 4), (3, 2), (3, 3)])
        moves = [random_move(rng, D, change != "map not injective") for _ in range(rng.randrange(0, 4))]
        places, h = tuple(range(D)), {p: p for p in range(D)}
        for target, g in moves:  # U' = {p in T : g(p) in U}, h' = h o g
            places, h = tuple(p for p in target if g[p] in places), {p: h[g[p]] for p in target if g[p] in places}
            if change == "maps in the other order":
                h = {p: h[p] if p in h else p for p in places}
                h = {p: g.get(h[p], h[p]) for p in places}
        need(len(set(h.values())) == len(h) or change == "map not injective", "Lemma 2: h is injective")
        for x in words(d, D):
            reached = {x}
            for move in moves:
                reached = set().union(*(made(u, move, d) for u in reached))
            need(reached == {y for y in words(d, D) if all(y[p] == x[h[p]] for p in places)}, f"Lemma 2, x = {x}, {moves}")


def theorem2(change: str = "") -> None:
    rng = random.Random(3)
    for _ in range(150):
        d, D = rng.choice([(2, 2), (2, 3), (2, 4), (3, 2), (3, 3)])
        moves = [random_move(rng, D) for _ in range(rng.randrange(0, 4))]
        law = [Fraction(rng.randrange(1, 6)) for _ in range(d)]
        law = [v / sum(law) for v in law]
        a = law.index(max(law) if change == "most probable letter" else min(law))

        def near(u: Word, moves=moves, d=d) -> set[Word]:
            return set().union(set(), *(made(u, move, d) for move in moves))

        def chance(x: Word, k: int, near=near, law=law) -> tuple[int, Fraction]:
            inside = [y for y, steps in layers(x, near).items() if steps <= k]
            total = Fraction(0)
            for y in inside:
                term = Fraction(1)
                for letter in y:
                    term *= law[letter]
                total += term
            return len(inside), total

        for k in range(4):
            count, weight = chance((a,) * D, k)
            for x in words(d, D):
                size, other = chance(x, k)
                need(size >= count and other >= weight, f"Theorem 2, d = {d}, D = {D}, k = {k}, x = {x}, {moves}")


# ---- section 3 -----------------------------------------------------------------------------------------------------


def section3(change: str = "") -> None:
    for d, D in ((2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (3, 2), (3, 3), (3, 4), (4, 2), (4, 3), (5, 2), (6, 2)):
        if D == 1 and change != "one place":
            continue
        n = d**D
        totals = {}
        for x in words(d, D):
            dist = layers(x, lambda u, d=d: shifts(u, d))
            need(len(dist) == n and max(dist.values()) <= D, "diameter at most D")
            ball = [sum(1 for s in dist.values() if s <= k) for k in range(D + 2)]
            totals[x] = sum(dist.values())
            last = D + 1 if change != "one term fewer" else D - 1
            need(totals[x] == sum(n - ball[k] for k in range(last)), f"equation (2), d = {d}, D = {D}, x = {x}")
            left, right = {(*x[1:], b) for b in range(d)}, {(b, *x[:-1]) for b in range(d)}
            if len(set(x)) == 1:
                need(ball[1] == 2 * d - 1 and left & right == {x}, f"|B_1| of a constant word, d = {d}, D = {D}")
            else:
                need(len(left & right) <= 1 and x not in left | right, f"the two families of {x}")
                need(ball[1] >= 2 * d + (change == "one more"), f"|B_1| >= 2d, d = {d}, D = {D}, x = {x}")
        best = max(totals.values())
        need({x for x in totals if totals[x] == best} == {(a,) * D for a in range(d)}, f"Theorem 1, d = {d}, D = {D}")
        need(D > 1 or any(len(set(x)) > 1 for x in totals), "D = 1 has words that are not constant")


# ---- section 4 -----------------------------------------------------------------------------------------------------


def lemmas3and4(change: str = "") -> None:
    for d, D in ((2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (2, 8), (2, 9), (3, 2), (3, 3), (3, 4), (3, 5), (4, 3)):
        dist = layers((0,) * D, lambda u, d=d: shifts(u, d))
        for y in words(d, D):
            for k in range(D):
                found = any(
                    alpha + gamma + (min(alpha, gamma) if change != "no way back" else 0) <= k and not any(y[alpha : D - gamma])
                    for alpha in range(k + 1)
                    for gamma in range(k + 1 - alpha)
                )
                need((dist[y] <= k) == found, f"Lemma 3, d = {d}, D = {D}, y = {y}, k = {k}")
            for r in range(1, D + 1):
                found = any(
                    not any(z[i : r + (2 * i if change != "length r" else i)])
                    for z in ((y, y[::-1]) if change != "one side" else (y,))
                    for i in range((D - r) // 2 + 1)
                )
                need((dist[y] <= D - r) == found, f"Lemma 4, d = {d}, D = {D}, y = {y}, r = {r}")


def enclosures(d: int, top: int, change: str = "") -> tuple[list[Fraction], list[Fraction]]:
    """Bounds for q_1, ..., q_top from (1) and 1 - d^(1-r)/(d-1) <= q_r <= 1."""
    step = 1 if change != "index r + j" else 0
    low = [Fraction(0)] + [max(Fraction(0), 1 - Fraction(d, d**r * (d - 1))) for r in range(1, 2 * top + 2)]
    high = [Fraction(1)] * len(low)
    for r in range(top, 0, -1):
        for q in (low, high):
            q[r] = sum(Fraction(d - 1, d ** (j + 1)) * q[r + j + step] for j in range(r))
    return low, high


def lemma5(change: str = "") -> None:
    for d, longest in ((2, 14), (3, 8), (4, 6)):
        low, high = enclosures(d, 30, change)
        need(all(high[r] - low[r] < Fraction(1, 10**8) for r in range(1, 31)), "the enclosures are narrow")
        for D in range(1, longest + 1):
            counts = [0] * (D + 1)  # words y with no i >= 0, r + 2i <= D, such that a is at all places i, ..., r + 2i - 1
            far = [0] * (D + 1)  # words at distance more than D - r
            dist = layers((0,) * D, lambda u, d=d: shifts(u, d))
            for y in words(d, D):
                for r in range(1, D + 1):
                    counts[r] += not any(not any(y[i : r + 2 * i]) for i in range((D - r) // 2 + 1))
                    far[r] += dist[y] > D - r
            n = d**D
            need(sum(dist.values()) == D * n - sum(n - far[r] for r in range(1, D + 1)), "the mean distance by the far words")
            for r in range(1, D + 1):
                # the events with r + 2i <= D against all events: q_r <= counts/n <= q_r + sum over the other i of d^(-(r+i))
                last = (D - r) // 2
                rest = Fraction(1, d ** (r + last) * (d - 1))
                need(low[r] - Fraction(1, 10**8) <= Fraction(counts[r], n) <= high[r] + rest, f"(1) against a count, d = {d}, D = {D}, r = {r}")
                need(1 - Fraction(far[r], n) <= Fraction(2 * d, d**r * (d - 1)), f"1 - p <= 2 d^(1-r)/(d-1), d = {d}, D = {D}, r = {r}")
                need(1 - high[r] <= Fraction(d, d**r * (d - 1)), f"1 - q_r, d = {d}, r = {r}")
                if 2 * r <= D:
                    spare = (D - 2 * r) // 4
                    h = Fraction(1, d ** (r + spare) * (d - 1))
                    p = Fraction(far[r], n)
                    if change == "one side only":
                        need(low[r] - 2 * h <= p <= high[r] + 2 * h, f"Lemma 5 with q_r, d = {d}, D = {D}, r = {r}")
                    else:
                        need(low[r] ** 2 - 2 * h <= p <= high[r] ** 2 + 2 * h, f"Lemma 5, d = {d}, D = {D}, r = {r}")


SECTIONS = {
    "Lemma 1": (lemma1, ["any letter", "a place fewer"]),
    "Lemma 2": (lemma2, ["map not injective", "maps in the other order"]),
    "Theorem 2": (theorem2, ["most probable letter"]),
    "section 3": (section3, ["one place", "one term fewer", "one more"]),
    "Lemmas 3 and 4": (lemmas3and4, ["no way back", "length r", "one side"]),
    "Lemma 5 and the recursion (1)": (lemma5, ["index r + j", "one side only"]),
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {str(error)[:150]}")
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
