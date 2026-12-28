"""Test the steps of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/odd_domination_cycle_powers/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import random
import sys
from itertools import combinations
from math import gcd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.odd_domination_cycle_powers import search


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def solve(rows: list[int], right: int, n: int) -> tuple[int, list[int]] | None:
    """One solution x of (rows) x = (bits of right) over F_2, and a basis of the kernel; None if there is no solution."""
    pivots: dict[int, int] = {}  # position -> reduced row, with the right-hand side in bit n
    for i, row in enumerate(rows):
        r = row | (right >> i & 1) << n
        for p, q in pivots.items():
            if r >> p & 1:
                r ^= q
        low = r & (1 << n) - 1
        if not low:
            if r:
                return None
            continue
        p = low.bit_length() - 1
        for other in pivots:
            if pivots[other] >> p & 1:
                pivots[other] ^= r
        pivots[p] = r
    x = sum(1 << p for p, q in pivots.items() if q >> n & 1)
    kernel = [1 << f | sum(1 << p for p, q in pivots.items() if q >> f & 1) for f in range(n) if f not in pivots]
    return x, kernel


def span(basis: list[int]) -> set[int]:
    out = {0}
    for b in basis:
        out |= {x ^ b for x in out}
    return out


def rank(vectors: list[int]) -> int:
    top: dict[int, int] = {}
    for v in vectors:
        while v and v.bit_length() in top:
            v ^= top[v.bit_length()]
        if v:
            top[v.bit_length()] = v
    return len(top)


def shift(s: int, by: int, n: int) -> int:
    by %= n
    return (s << by | s >> n - by) & (1 << n) - 1


def product_mod(s: int, exponents: list[int], n: int) -> int:
    """The set s times the polynomial with these exponents, modulo x^n + 1."""
    out = 0
    for e in exponents:
        out ^= shift(s, e, n)
    return out


def quotient(exponents: list[int]) -> list[int]:
    """Exponents of (sum of x^e)/(1 + x) over F_2."""
    p = sum(1 << e for e in exponents)
    out = []
    while p > 1:
        e = p.bit_length() - 2
        out.append(e)
        p ^= 0b11 << e
    need(p == 0, "1 + x does not divide")
    return out


def power_complement(n: int, k: int) -> list[int]:
    """Neighbours in G(n, k)."""
    return [sum(1 << w for w in range(n) if min((v - w) % n, (w - v) % n) > k) for v in range(n)]


def closed(near: list[int]) -> list[int]:
    return [m | 1 << v for v, m in enumerate(near)]


def odd_dominating(near: list[int], d: int) -> bool:
    return all((m & d).bit_count() & 1 for m in closed(near))


def connected(near: list[int], d: int) -> bool:
    reached, new = 0, d & -d
    while new:
        reached |= new
        ahead = 0
        for v, m in enumerate(near):
            if new >> v & 1:
                ahead |= m
        new = ahead & d & ~reached
    return d > 0 and reached == d


def section_sets(change: str = "") -> None:
    """Sections 1 to 3: Theorem A."""
    for n in range(4, 33):
        whole = (1 << n) - 1
        for k in range(1, (n - 2) // 2 + 1):
            near = power_complement(n, k)
            even = search.even_one(k)
            odd = 2 * k + 1 - even
            d, e = gcd(n, odd), gcd(n, even)
            inner = quotient([0, k, k + 1, 2 * k + 1])
            for v in range(n):  # formula (1): the neighbourhood in the cycle power is x^(v-k) A(x)
                need(product_mod(1 << v, [i - k for i in inner], n) == whole ^ near[v] ^ 1 << v, "section 1, the neighbourhood")
            answer = solve(closed(near), whole, n)
            need(answer is not None, "every graph has an odd dominating set")
            first, kernel = answer
            periodic = [sum(1 << v for v in range(r, n, step)) for step in (d, e) for r in range(step)]
            killed = solve([whole ^ near[v] ^ 1 << v for v in range(n)], 0, n)[1]
            need(len(killed) == d + e - 1 == rank(periodic) == rank(periodic + killed), "section 2, the kernel of A")
            if len(kernel) > 11:
                continue
            sets = {first ^ x for x in span(kernel)}
            sums = span(periodic)
            sizes = {s.bit_count() for s in sets}
            if search.two(n) <= search.two(even):
                want = {s for s in sums if s.bit_count() % 2 or change == "any size"}
                need(sets == want, "Theorem A (i), the sets")
                smallest = n // e if n % 2 == 0 else n // max(d, e)
                need(min(sizes) == (smallest if change != "always e" else n // e), "Theorem A (i), the least size")
            else:
                blocks = sum(1 << v for v in range(n) if v % (2 * e) < e)
                need(sets == {blocks ^ s for s in sums}, "Theorem A (ii), the sets")
                need(sizes == {n // 2}, "Theorem A (ii), every set has n/2 elements")
                need(all(s ^ shift(s, d * e, n) == whole for s in sets), "section 3, a set and its shift by de")
            need(min(sizes) == search.least(n, k) or change == "always e", "the formula of search.py")
            if n % 2:
                need(min(sizes) >= max(n // (k + 1), n // gcd(n, k * (k + 1))), "Corollary, Conjecture 1")


def section_connected(change: str = "") -> None:
    """Section 4: Theorem C with the sets named in its proof, and all sets for small orders."""
    for n in range(5, 81):
        for k in range(1, (n - 3) // 2 + 1):
            near = power_complement(n, k)
            even = search.even_one(k)
            e = gcd(n, even)
            has = search.has_connected(n, k) or change == "no exception"
            if n % 2:
                chosen = (1 << n) - 1
            elif search.two(n) <= search.two(even):
                chosen = sum(1 << v for v in range(n) if v % e)
            elif n != 2 * even + 2 * e or n == 4 * e:
                chosen = sum(1 << v for v in range(n) if v % (2 * e) < e)
            elif e >= 4:
                chosen = sum(1 << v for v in range(n) if v % (2 * e) in {0, e + 1, *range(2, e)})
            elif (n, k) == (24, 9):
                chosen = sum(1 << v for v in range(n) if "010111101000"[v % 12] == "1")
            else:
                chosen = 0
            if chosen:
                need(odd_dominating(near, chosen) and connected(near, chosen), f"Theorem C, n = {n}, k = {k}: the set of the proof")
            need(bool(chosen) == has, f"Theorem C, n = {n}, k = {k}: is there a connected set")
            if not chosen or n <= 20:
                first, kernel = solve(closed(near), (1 << n) - 1, n)
                if len(kernel) <= 10:
                    found = any(connected(near, first ^ x) for x in span(kernel))
                    need(found == has, f"Theorem C, n = {n}, k = {k}: all sets")


def least_of(near: list[int]) -> int:
    n = len(near)
    first, kernel = solve(closed(near), (1 << n) - 1, n)
    return min((first ^ x).bit_count() for x in span(kernel))


def graph(n: int, edges: list[tuple[int, int]]) -> list[int]:
    near = [0] * n
    for v, w in edges:
        near[v] |= 1 << w
        near[w] |= 1 << v
    return near


def complement(near: list[int]) -> list[int]:
    return [(1 << len(near)) - 1 - m - (1 << v) for v, m in enumerate(near)]


def section_pairs(change: str = "") -> None:
    """Section 5: Lemmas 1 to 3, the families, and the known upper bound."""
    for h in range(5, 44, 2):
        n, edges = search.odd_order(h)
        near = graph(n, edges)
        need(n == h and all(m.bit_count() % 2 == 0 for m in near), "Lemma 3, order and degrees")
        need(solve(closed(near), 0, h)[1] == [], "Lemma 3, the closed matrix is nonsingular")
        need(solve(near, 0, h)[1] == [(1 << h) - 1], "Lemma 3, the kernel of A")
        need(least_of(near) == least_of(complement(near)) == h, "Lemma 1")
        n, more = search.with_twin(h, edges)
        near2 = graph(n, more)
        y = solve(near, (1 << h) - 1 ^ 1, h)[0]
        y = y if not y & 1 else y ^ (1 << h) - 1
        need(y == (1 << h) - 1 ^ (0b10011 if h % 4 == 1 else 0b11001), "section 5, the vector y")
        need((least_of(near2), least_of(complement(near2))) == (h, y.bit_count() + 2), "Lemma 2")
        need(h + y.bit_count() + 2 == 2 * n - (3 if change != "sum 2n - 4" else 4), "section 5, the sum for even orders")
    m_matrix = {5: 1, 7: 1, 9: 0}  # cycles: the closed matrix is singular if 3 divides the length
    for m, fine in m_matrix.items():
        near = graph(m, [(i, (i + 1) % m) for i in range(m)])
        need((solve(closed(near), 0, m)[1] == []) == bool(fine), "Lemma 3, cycles")
    rng = random.Random(3)
    for _ in range(4000):
        n = rng.choice((6, 8, 10)) if change != "odd orders too" else rng.choice((5, 7))
        chance = rng.random()
        near = graph(n, [e for e in combinations(range(n), 2) if rng.random() < chance])
        need(least_of(near) + least_of(complement(near)) <= 2 * n - 3, "the upper bound 2n - 3")


def section_periods(change: str = "") -> None:
    """Section 6: Theorem D."""
    for k in range(1, 16):
        full = 2 * k * (k + 1) // (2 if change == "half" else 1)
        rng = random.Random(k)
        for start in [1 << 0] + [rng.randrange(1, 1 << 2 * k + 1) for _ in range(10)]:
            state, back = start, []
            for step in range(1, 2 * k * (k + 1) + 1):
                new = (state ^ state >> k ^ state >> k + 1) & 1
                state = state >> 1 | new << 2 * k
                if state == start:
                    back.append(step)
            need(full in back, "Theorem D, the period divides 2k(k + 1)")
            if start == 1:
                need(back == [full], "Theorem D, the sequence 1, 0, ..., 0")


SECTIONS = {
    "Theorem A": (section_sets, ["any size", "always e"]),
    "Theorem C": (section_connected, ["no exception"]),
    "Theorem B": (section_pairs, ["sum 2n - 4", "odd orders too"]),
    "Theorem D": (section_periods, ["half"]),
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
