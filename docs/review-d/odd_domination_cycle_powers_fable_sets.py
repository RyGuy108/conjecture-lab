"""Lead reviewer's own check of problems/odd_domination_cycle_powers/PROOF.md (account D, 2026-12-28).

Nothing is imported from the repository and no record is read. Whole numbers only. For each graph all odd
dominating sets are found from the definition, as the solutions of |N[v] ∩ D| odd for every v (elimination
over the field with two elements, then every solution is listed), and the statements of Theorems A to D
are compared with what the list shows.
Exit code 1 if a check fails or a wrong variant is not noticed.
"""

from __future__ import annotations

import sys
import time
from math import gcd

checks = 0
failures: list[str] = []


def check(condition: bool, what: str) -> None:
    global checks
    checks += 1
    if not condition and len(failures) < 30:
        failures.append(what)


def solutions(closed: list[int], most: int = 1 << 20) -> list[int] | None:
    """All sets D (as numbers, bit v for vertex v) with |N[v] ∩ D| odd for all v; None if there are more than `most`."""
    n = len(closed)
    rows = [(closed[v], 1) for v in range(n)]  # (left side, right side)
    pivots: list[tuple[int, int, int]] = []  # (bit, left, right), fully reduced
    for left, right in rows:
        for bit, pl, pr in pivots:
            if left >> bit & 1:
                left, right = left ^ pl, right ^ pr
        if left == 0:
            if right:
                return []
            continue
        bit = left.bit_length() - 1
        pivots = [(b, pl ^ left, pr ^ right) if pl >> bit & 1 else (b, pl, pr) for b, pl, pr in pivots]
        pivots.append((bit, left, right))
    pivot_bits = {b for b, _, _ in pivots}
    free = [b for b in range(n) if b not in pivot_bits]
    if 1 << len(free) > most:
        return None
    out = []
    for choice in range(1 << len(free)):
        d = 0
        for i, b in enumerate(free):
            if choice >> i & 1:
                d |= 1 << b
        for b, left, right in pivots:
            if (bin(left & d).count("1") + right) & 1:  # left has bit b and free bits only
                d |= 1 << b
        out.append(d)
    return out


def connected(d: int, near: list[int]) -> bool:
    """Is the graph induced on the set d connected (near[v] = the neighbours of v, as a number)?"""
    if d == 0:
        return False
    seen = d & -d
    todo = seen
    while todo:
        v = todo.bit_length() - 1
        todo ^= 1 << v
        new = near[v] & d & ~seen
        seen |= new
        todo |= new
    return seen == d


def cycle_power_complement(n: int, k: int) -> list[int]:
    return [sum(1 << u for u in range(n) if k + 1 <= (u - v) % n <= n - k - 1) for v in range(n)]


def v2(m: int) -> int:
    return (m & -m).bit_length() - 1


def theorems_a_and_c(most_n: int, wrong: dict[str, int]) -> None:
    for n in range(4, most_n + 1):
        for k in range(1, (n - 2) // 2 + 1):  # n >= 2k + 2
            near = cycle_power_complement(n, k)
            sets = solutions([near[v] | 1 << v for v in range(n)])
            if sets is None:
                continue
            K, L = (k, k + 1) if k % 2 == 0 else (k + 1, k)
            e, d = gcd(n, K), gcd(n, L)
            least = min(bin(s).count("1") for s in sets)
            # the sets P + Q form a space of dimension d + e - 1; in case (i) half of them have odd size
            count = 2 ** (d + e - 2) if v2(n) <= v2(K) else 2 ** (d + e - 1)
            check(len(sets) == count, f"({n}, {k}): {len(sets)} sets, not {count}")
            if v2(n) <= v2(K):
                value = n // max(d, e) if n % 2 else n // e
                check(all(bin(s).count("1") % 2 for s in sets), f"({n}, {k}): a set of even size in case (i)")
            else:
                value = n // 2
                check(all(bin(s).count("1") == n // 2 for s in sets), f"({n}, {k}): a size other than n/2 in case (ii)")
                d0 = sum(1 << v for v in range(n) if v % (2 * e) < e)
                check(d0 in sets, f"({n}, {k}): D_0 is not odd dominating")
            check(least == value, f"({n}, {k}): least size {least}, Theorem A says {value}")
            wrong["g = n/max(d, e) also for even n"] += least != (n // max(d, e) if v2(n) <= v2(K) else n // 2)
            if n % 2:
                check(least >= max(n // (k + 1), n // gcd(n, k * (k + 1))), f"({n}, {k}): the Corollary")
            if n >= 2 * k + 3:
                has = any(connected(s, near) for s in sets)
                excepted = n % 8 == 0 and n >= 16 and k in (n // 2 - 2, n // 2 - 3) and (n, k) != (24, 9)
                check(has == (not excepted), f"({n}, {k}): a connected set exists: {has}; Theorem C says {not excepted}")
                wrong["Theorem C without the exception (24, 9)"] += has != (not (n % 8 == 0 and n >= 16 and k in (n // 2 - 2, n // 2 - 3)))
                wrong["Theorem C with k = n/2 - 2 only"] += has != (not (n % 8 == 0 and n >= 16 and k == n // 2 - 2))


def comb(cycle: int, x: int, y: int, c: int, r: int) -> list[set[int]]:
    """C_cycle with the edge xy replaced by the path x, s_1, ..., s_r, y; l_i joined to s_i; all s_i, l_i joined to c."""
    order = cycle + 2 * r
    near: list[set[int]] = [set() for _ in range(order)]

    def join(a: int, b: int) -> None:
        near[a].add(b)
        near[b].add(a)

    for i in range(cycle):
        if {i, (i + 1) % cycle} != {x, y}:
            join(i, (i + 1) % cycle)
    s = [cycle + i for i in range(r)]
    leaves = [cycle + r + i for i in range(r)]
    path = [x] + s + [y]
    if r == 0:
        join(x, y)
    for a, b in zip(path, path[1:]):
        if r:
            join(a, b)
    for a, b in zip(s, leaves):
        join(a, b)
        join(a, c)
        join(b, c)
    return near


def least_pair(near: list[set[int]]) -> tuple[int, int]:
    n = len(near)
    full = (1 << n) - 1
    masks = [sum(1 << u for u in near[v]) for v in range(n)]
    here = solutions([masks[v] | 1 << v for v in range(n)])
    there = solutions([(full ^ masks[v]) for v in range(n)])  # closed neighbourhood in the complement
    return min(bin(s).count("1") for s in here), min(bin(s).count("1") for s in there)


def theorem_b(most_r: int) -> None:
    for r in range(0, most_r + 1, 2):
        for cycle, x, y, c in ((5, 2, 3, 0), (7, 5, 6, 3)):
            near = comb(cycle, x, y, c, r)
            h = len(near)
            check(least_pair(near) == (h, h), f"order {h}: the sum is not 2h")
            twin = [set(a) for a in near] + [set(near[0]) | {0}]
            for v in twin[h]:
                twin[v].add(h)
            a, b = least_pair(twin)
            check((a, b) == (h, h - 1), f"order {h + 1}: the least sizes are {a} and {b}, not {h} and {h - 1}")
            check(a + b == 2 * (h + 1) - 3, f"order {h + 1}: the sum is not 2n - 3")
    # the bound 2n - 3 of the source fails as printed for n = 2 and n = 4
    check(sum(least_pair([{1}, {0}])) == 3, "K_2 and its complement")
    check(sum(least_pair([{1}, {0}, {3}, {2}])) == 6, "2 K_2 and C_4")


def theorem_d(most_k: int) -> None:
    for k in range(1, most_k + 1):
        width = 2 * k + 1
        state = (1,) + (0,) * (width - 1)
        first, steps = state, 0
        while True:
            state = state[1:] + ((state[0] + state[k] + state[k + 1]) % 2,)  # q(j+2k+1) = q(j) + q(j+k) + q(j+k+1)
            steps += 1
            if state == first:
                break
        check(steps == 2 * k * (k + 1), f"k = {k}: the period of 1, 0, ..., 0 is {steps}")
        # the sequence over one period is an odd dominating set of G(n, k) for n = 2k(k+1)
        n = 2 * k * (k + 1)
        q, state = [], first
        for _ in range(n):
            q.append(state[0])
            state = state[1:] + ((state[0] + state[k] + state[k + 1]) % 2,)
        near = cycle_power_complement(n, k)
        d = sum(1 << v for v in range(n) if q[v])
        check(all(bin((near[v] | 1 << v) & d).count("1") % 2 for v in range(n)), f"k = {k}: that sequence is an odd dominating set for n = {n}")
        if k <= 5:
            for start in range(1, 1 << width):
                first = tuple(start >> i & 1 for i in range(width))
                state, steps = first, 0
                while True:
                    state = state[1:] + ((state[0] + state[k] + state[k + 1]) % 2,)
                    steps += 1
                    if state == first:
                        break
                check((2 * k * (k + 1)) % steps == 0, f"k = {k}: a period {steps}")


def main() -> int:
    most_n = int(sys.argv[1]) if len(sys.argv) > 1 else 72
    start = time.time()
    wrong = {"g = n/max(d, e) also for even n": 0, "Theorem C without the exception (24, 9)": 0, "Theorem C with k = n/2 - 2 only": 0}
    theorems_a_and_c(most_n, wrong)
    theorem_b(30)
    theorem_d(14)
    for name, count in wrong.items():
        print(f"wrong variant '{name}': fails for {count} pairs (n, k)")
        check(count > 0, f"the wrong variant '{name}' was not noticed")
    for line in failures:
        print("FAILED:", line)
    print(f"checks {checks}, failures {len(failures)}, {round(time.time() - start)} s")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
