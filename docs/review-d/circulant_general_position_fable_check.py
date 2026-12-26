"""Reviewer's checks for problems/circulant_general_position (account D, model claude-fable-5-2, 2026-12-26).

    uv run python docs/review-d/circulant_general_position_fable_check.py              # about 20 seconds
    uv run python docs/review-d/circulant_general_position_fable_check.py --more       # about 1 minute: every set up to n = 22, all of n <= 50, d <= 15
    uv run python docs/review-d/circulant_general_position_fable_check.py --self-test  # wrong formulas are noticed

Nothing is imported from problems/. The digraph Circ(n, {1, ..., d}) is built arc by arc, distances come from
breadth-first search, and a vertex y is taken to lie on a shortest path from x to z when d(x,y) + d(y,z) = d(x,z);
part A compares this with the shortest paths themselves, listed one by one, for n <= 10.

  A  Lemma 1 for d < n <= 40. The paths for n <= 10.
  B  Lemmas 2 and 3 on every triple, d < n <= 30.
  C  Theorem 1 on every set of at least two vertices, d < n <= 13: in general position (tested pair by pair from the
     definition) if and only if 2, if and only if 3; and the step of the induction (the residue of a sum of at most
     s - 1 neighbouring gaps is the sum of their residues).
  D  Theorems 2, 3, 4 for d < n <= 18 (22 with --more): all sets in general position are listed by adding one vertex
     at a time (every set, not only those through 0), counted by size, and tested for being maximal. For n <= 13
     the counts are compared with those of part C. The two sets of section 3 are in general position.
  E  The same for pairs with larger n, among them all of n <= 50, d <= 15 (the range of the source's computation)
     that have at most 150,000 sets by Theorem 3 (with --more all of them; the largest has 7,159,809 sets), and
     (n, d) = (55, 44) of the Remark.
  F  The Remark: by the formula of Theorem 3 the numbers a_s are unimodal for every d < n <= 54.
"""
from __future__ import annotations

import sys
import time
from collections import deque
from itertools import combinations
from math import comb


class Failed(Exception):
    pass


def need(ok: bool, message: str) -> None:
    if not ok:
        raise Failed(message)


# ---------------------------------------------------------------- the digraph, from the definition

def distances(n: int, d: int) -> list[list[int]]:
    table = []
    for start in range(n):
        dist = [None] * n
        dist[start] = 0
        queue = deque([start])
        while queue:
            x = queue.popleft()
            for c in range(1, d + 1):
                y = (x + c) % n
                if dist[y] is None:
                    dist[y] = dist[x] + 1
                    queue.append(y)
        need(all(v is not None for v in dist), "a vertex cannot be reached")
        table.append(dist)
    return table


def between(n: int, dist: list[list[int]]) -> list[list[int]]:
    """between[x][z]: the vertices other than x and z on a shortest path from x to z, as a bit mask."""
    out = [[0] * n for _ in range(n)]
    for x in range(n):
        for z in range(n):
            if x != z:
                out[x][z] = sum(1 << y for y in range(n) if y != x and y != z and dist[x][y] + dist[y][z] == dist[x][z])
    return out


def between_by_paths(n: int, d: int, dist: list[list[int]]) -> list[list[int]]:
    """The same, from the shortest paths themselves."""
    out = [[0] * n for _ in range(n)]
    for x in range(n):
        for z in range(n):
            if x == z:
                continue
            length = dist[x][z]
            stack = [(x, 0, 0)]
            while stack:
                v, steps, inner = stack.pop()
                if steps == length:
                    if v == z:
                        out[x][z] |= inner & ~(1 << z)
                    continue
                for c in range(1, d + 1):
                    w = (v + c) % n
                    stack.append((w, steps + 1, inner | 1 << w))
    return out


def general_position(vertices: tuple[int, ...], mid: list[list[int]]) -> bool:
    mask = sum(1 << v for v in vertices)
    return all(not mid[x][z] & mask for x in vertices for z in vertices if x != z)


# ---------------------------------------------------------------- the quantities of PROOF.md

def split(n: int, d: int) -> tuple[int, int]:
    r = (n - 1) % d + 1
    return (n - r) // d, r


def rho(g: int, d: int) -> int:
    return (g - 1) % d + 1


def ceil_div(a: int, b: int) -> int:
    return -(-a // b)


def formulas(n: int, d: int, wrong: str = "") -> tuple[int, list[int], list[int], int]:
    """gp, the numbers a_0, ..., a_gp, the sizes of the maximal sets and the lower number, as PROOF.md states them."""
    q, r = split(n, d)
    gp = max(r, d // r + 1)
    if wrong == "gp":
        gp = max(r, ceil_div(d, r))
    counts = [1, n]
    for s in range(2, gp + 1):
        total = comb(r - 1, s - 1) * comb(q + s - 1, s - 1)
        if s * r <= d + r and wrong != "one term":
            total += comb(d + r - s * r + s - 1, s - 1) * comb(q + s - 2, s - 1)
        need(n * total % s == 0, "Theorem 3 does not give an integer")
        counts.append(n * total // s)
    if r == 1:
        return gp, counts, [d + 1], d + 1
    top = 2 * r if wrong == "range" else 2 * r - 1
    sizes = sorted({r} | {s for s in range(2, d + 2) if s * r <= r + d <= s * top})
    return gp, counts, sizes, min(r, ceil_div(r + d, 2 * r - 1))


# ---------------------------------------------------------------- A, B

def part_a(top: int, top_paths: int) -> str:
    pairs = 0
    for n in range(2, top + 1):
        for d in range(1, n):
            dist = distances(n, d)
            for x in range(n):
                for g in range(1, n):
                    need(dist[x][(x + g) % n] == ceil_div(g, d), f"Lemma 1 at n={n} d={d} g={g}")
            if n <= top_paths:
                need(between(n, dist) == between_by_paths(n, d, dist), f"the shortest paths at n={n} d={d}")
            pairs += 1
    return f"A  Lemma 1: {pairs} pairs d < n <= {top}; the shortest paths themselves for n <= {top_paths}"


def part_b(top: int) -> str:
    triples = 0
    for n in range(3, top + 1):
        for d in range(1, n):
            dist = distances(n, d)
            for a in range(1, n):
                for b in range(1, n - a):
                    on_path = dist[0][a] + dist[a][a + b] == dist[0][a + b]
                    need(on_path == (rho(a, d) + rho(b, d) > d), f"Lemma 2.1 at n={n} d={d} a={a} b={b}")
                    if not on_path:
                        need(rho(a + b, d) == rho(a, d) + rho(b, d), f"Lemma 2.2 at n={n} d={d} a={a} b={b}")
                    # Lemma 3: x = 0, z = a, y = a + b, so that z comes first going up from x
                    need(dist[0][a + b] + dist[a + b][a] > dist[0][a], f"Lemma 3 at n={n} d={d}")
                    triples += 1
    return f"B  Lemmas 2 and 3: {triples} triples, d < n <= {top}"


# ---------------------------------------------------------------- C

def part_c(top: int, wrong: str = "") -> tuple[str, dict]:
    sets = 0
    found = {}
    for n in range(2, top + 1):
        for d in range(1, n):
            q, r = split(n, d)
            mid = between(n, distances(n, d))
            counts = [1, n] + [0] * (n - 1)
            for s in range(2, n + 1):
                for chosen in combinations(range(n), s):
                    gaps = [chosen[(j + 1) % s] - chosen[j] if j + 1 < s else n - chosen[-1] + chosen[0] for j in range(s)]
                    res = [rho(g, d) for g in gaps]
                    total = sum(res)
                    in_gp = general_position(chosen, mid)
                    two = all(total - x <= d for x in res)
                    if wrong == "strict":
                        two = all(total - x < d for x in res)
                    three = total == r or (total == r + d and min(res) >= r)
                    need(in_gp == two == three, f"Theorem 1 at n={n} d={d} set {chosen}: {in_gp} {two} {three}")
                    if in_gp:
                        counts[s] += 1
                        for k in range(1, s):
                            for first in range(s):
                                run = [(first + t) % s for t in range(k)]
                                need(
                                    rho(sum(gaps[j] for j in run), d) == sum(res[j] for j in run),
                                    f"the induction of Theorem 1 at n={n} d={d} set {chosen}",
                                )
                    sets += 1
            while counts[-1] == 0:
                counts.pop()
            found[n, d] = counts
    return f"C  Theorem 1: {sets} sets of at least two vertices, d < n <= {top}", found


# ---------------------------------------------------------------- D, E

def census(n: int, d: int) -> tuple[list[int], list[int]]:
    """The number of sets in general position of each size, and the sizes of the maximal ones. Every set is visited."""
    mid = between(n, distances(n, d))
    # spoils[x][v]: the vertices z such that x, v, z are not in general position
    spoils = [[0] * n for _ in range(n)]
    for x in range(n):
        for v in range(n):
            if x != v:
                mask = mid[x][v] | mid[v][x]
                for z in range(n):
                    if z != x and z != v and ((mid[x][z] | mid[z][x]) >> v & 1 or (mid[v][z] | mid[z][v]) >> x & 1):
                        mask |= 1 << z
                spoils[x][v] = mask
    counts = [1] + [0] * n
    maximal = [False] * (n + 1)
    everything = (1 << n) - 1

    def grow(chosen: list[int], free: int) -> None:
        # free: the vertices outside the set that can be added to it
        counts[len(chosen)] += 1
        if not free:
            maximal[len(chosen)] = True
        later = free >> (chosen[-1] + 1) << (chosen[-1] + 1)
        while later:
            bit = later & -later
            later ^= bit
            v = bit.bit_length() - 1
            left = free & ~bit
            for x in chosen:
                left &= ~spoils[x][v]
            chosen.append(v)
            grow(chosen, left)
            chosen.pop()

    for first in range(n):
        grow([first], everything & ~(1 << first))
    while counts[-1] == 0:
        counts.pop()
    return counts, [s for s in range(n + 1) if maximal[s]]


def compare(n: int, d: int, wrong: str = "") -> int:
    counts, maximal = census(n, d)
    gp, by_formula, sizes, lower = formulas(n, d, wrong)
    need(len(counts) - 1 == gp, f"Theorem 2 at n={n} d={d}: the largest set has {len(counts) - 1} vertices, the formula says {gp}")
    need(counts == by_formula, f"Theorem 3 at n={n} d={d}: {counts} against {by_formula}")
    need(maximal == sizes and min(maximal) == lower, f"Theorem 4 at n={n} d={d}: {maximal} against {sizes}, lower number {lower}")
    q, r = split(n, d)
    mid = between(n, distances(n, d))
    if r >= 2:
        need(general_position(tuple(range(r)), mid), f"the set 0..r-1 at n={n} d={d}")
    need(general_position(tuple(j * r for j in range(d // r + 1)), mid), f"the set 0, r, 2r, ... at n={n} d={d}")
    return sum(counts)


def part_d(top: int, exhaustive: dict) -> str:
    sets = pairs = 0
    for n in range(2, top + 1):
        for d in range(1, n):
            sets += compare(n, d)
            if (n, d) in exhaustive:
                need(census(n, d)[0] == exhaustive[n, d], f"two ways of counting differ at n={n} d={d}")
            pairs += 1
    return f"D  Theorems 2, 3, 4: {pairs} pairs d < n <= {top}, {sets} sets in general position listed"


def part_e(start: int, bound: int) -> str:
    done = skipped = sets = 0
    for n in range(start, 51):
        for d in range(1, min(n, 16)):
            if sum(formulas(n, d)[1]) <= bound:
                sets += compare(n, d)
                done += 1
            else:
                skipped += 1
    counts, _ = census(55, 44)
    need(counts == [1, 55, 1485, 7535, 11605, 11561, 13860, 11550, 6600, 2475, 550, 55], f"the numbers of the Remark: {counts}")
    need(counts[4] > counts[5] < counts[6], "the numbers of the Remark are unimodal")
    compare(55, 44)
    return (
        f"E  Theorems 2, 3, 4 from the definition: {done} of the {done + skipped} pairs with {start} <= n <= 50, d <= 15 (those with at most "
        f"{bound} sets), {sets} sets listed; (55, 44): the twelve numbers of the Remark, from the definition, are not unimodal"
    )


def part_f() -> str:
    pairs = 0
    for n in range(2, 55):
        for d in range(1, n):
            a = formulas(n, d)[1]
            peak = a.index(max(a))
            need(all(a[j] <= a[j + 1] for j in range(peak)) and all(a[j] >= a[j + 1] for j in range(peak, len(a) - 1)), f"not unimodal: n={n} d={d}")
            pairs += 1
    return f"F  the numbers of Theorem 3 are unimodal for all {pairs} pairs d < n <= 54 (by the formula)"


def run(more: bool) -> None:
    start = time.time()
    print(part_a(40, 10), flush=True)
    print(part_b(30), flush=True)
    text, exhaustive = part_c(13)
    print(text, flush=True)
    top = 22 if more else 18
    print(part_d(top, exhaustive), flush=True)
    print(part_e(top + 1, 10_000_000 if more else 150_000), flush=True)
    print(part_f(), flush=True)
    print(f"ALL CHECKS PASSED in {time.time() - start:.0f} s")


def self_test() -> None:
    count = 0

    def expect_failure(name, action):
        nonlocal count
        try:
            action()
        except Failed as error:
            print(f"rejected as it should be: {name} ({str(error)[:70]})")
            count += 1
        else:
            raise Failed(f"self-test: {name} was accepted")

    expect_failure("gp = max(r, ceil(d/r))", lambda: [compare(n, d, "gp") for n in range(2, 11) for d in range(1, n)])
    expect_failure("Theorem 3 without its second product", lambda: [compare(n, d, "one term") for n in range(2, 11) for d in range(1, n)])
    expect_failure("Theorem 4 with 2r in place of 2r - 1", lambda: [compare(n, d, "range") for n in range(2, 13) for d in range(1, n)])
    expect_failure("Theorem 1 with G - rho_i < d", lambda: part_c(8, "strict"))
    expect_failure("the residue of n mod d taken in 0..d-1", lambda: need(all(split(n, d)[1] == n % d for n in range(2, 9) for d in range(1, n)), "r = n mod d"))
    # the test of general position can fail: three vertices in a row on a directed cycle
    need(not general_position((0, 1, 2), between(5, distances(5, 1))), "three vertices of a directed cycle")
    need(general_position((0, 1, 2), between(3, distances(3, 2))), "the complete digraph on three vertices")
    count += 2
    print(f"SELF-TEST PASSED: {count} cases")


if __name__ == "__main__":
    try:
        if "--self-test" in sys.argv[1:]:
            self_test()
        else:
            run("--more" in sys.argv[1:])
    except Failed as error:
        print(f"FAILED: {error}")
        sys.exit(1)
