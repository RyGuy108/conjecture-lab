"""Reviewer's check for problems/tournament_hall_exponent (account D, claude-fable-5-2).

Imports nothing from the repository. Everything is computed from the definitions:

- a tournament is a list of out-neighbour bit masks;
- the line digraph has the arcs as vertices, a -> b if b starts where a ends;
- "A^k has a non-zero permanent" is decided by a perfect matching in the 0/1 pattern of the k-th power
  of the adjacency matrix of the line digraph (boolean matrix product, augmenting paths);
- the sets R_i(W), S_i, New_i, p_i and the numbers O, In, f are computed as section 1 and 2 of PROOF.md define them.

Checked: statement (2); (a) to (f); Lemma A; Lemma B; Lemma C; (3); the sets of section 4 in T*_n; Theorem 1 on
random strong tournaments; Theorem 2 against the Hall exponent of LD(T*_n) from the definition; Theorem 3.
Whole numbers only.

Run: uv run python docs/review-d/tournament_hall_exponent_fable_check.py
"""

from __future__ import annotations

import random
import sys
from itertools import combinations

CHECKS = 0
FAILS: list[str] = []


def check(name: str, ok: bool) -> None:
    global CHECKS
    CHECKS += 1
    if not ok and len(FAILS) < 40:
        FAILS.append(name)


def c2(x: int) -> int:
    return x * (x - 1) // 2


# ---------------------------------------------------------------------------------------------------------------
# Tournaments


def t_star(n: int) -> list[int]:
    """v_i -> v_(i+1), and v_b -> v_a for b >= a + 2 (vertices 0, ..., n-1)."""
    out = [0] * n
    for a in range(n):
        for b in range(n):
            if b == a + 1 or a >= b + 2:
                out[a] |= 1 << b
    return out


def random_tournament(n: int, rng: random.Random) -> list[int]:
    out = [0] * n
    for a in range(n):
        for b in range(a + 1, n):
            if rng.random() < 0.5:
                out[a] |= 1 << b
            else:
                out[b] |= 1 << a
    return out


def step(out: list[int], mask: int) -> int:
    """The set of the ends of the arcs that start in the set."""
    res = 0
    v = 0
    while mask:
        if mask & 1:
            res |= out[v]
        mask >>= 1
        v += 1
    return res


def is_strong(out: list[int]) -> bool:
    n = len(out)
    full = (1 << n) - 1
    inn = [0] * n
    for a in range(n):
        for b in range(n):
            if out[a] >> b & 1:
                inn[b] |= 1 << a
    for nb in (out, inn):
        seen = 1
        frontier = 1
        while frontier:
            new = step(nb, frontier) & ~seen
            seen |= new
            frontier = new
        if seen != full:
            return False
    return True


def random_strong(n: int, rng: random.Random) -> list[int]:
    while True:
        t = random_tournament(n, rng)
        if is_strong(t):
            return t


# ---------------------------------------------------------------------------------------------------------------
# The line digraph and its powers, from the definition


def line_digraph(out: list[int]) -> tuple[list[tuple[int, int]], list[int]]:
    n = len(out)
    arcs = [(a, b) for a in range(n) for b in range(n) if out[a] >> b & 1]
    index = {arc: i for i, arc in enumerate(arcs)}
    rows = []
    for a, b in arcs:
        row = 0
        for c in range(n):
            if out[b] >> c & 1:
                row |= 1 << index[(b, c)]
        rows.append(row)
    return arcs, rows


def bool_product(x: list[int], y: list[int]) -> list[int]:
    res = []
    for row in x:
        acc = 0
        i = 0
        r = row
        while r:
            if r & 1:
                acc |= y[i]
            r >>= 1
            i += 1
        res.append(acc)
    return res


def has_perfect_matching(rows: list[int]) -> bool:
    size = len(rows)
    match = [-1] * size  # column -> row

    def augment(r: int, seen: list[bool]) -> bool:
        cols = rows[r]
        c = 0
        while cols:
            if cols & 1 and not seen[c]:
                seen[c] = True
                if match[c] < 0 or augment(match[c], seen):
                    match[c] = r
                    return True
            cols >>= 1
            c += 1
        return False

    for r in range(size):
        if not augment(r, [False] * size):
            return False
    return True


def permanent_pattern(out: list[int], top: int) -> list[bool]:
    """ok[k] for k = 1, ..., top: the k-th power of the adjacency matrix of LD has a non-zero permanent."""
    _, rows = line_digraph(out)
    ok = [False] * (top + 1)
    power = rows
    for k in range(1, top + 1):
        ok[k] = has_perfect_matching(power)
        power = bool_product(power, rows)
    return ok


def hall_exponent(out: list[int], top: int) -> int:
    ok = permanent_pattern(out, top)
    for k in range(1, top + 1):
        if ok[k]:
            return k
    return 0


# ---------------------------------------------------------------------------------------------------------------
# The objects of sections 1 and 2


def popcount(x: int) -> int:
    return bin(x).count("1")


def degrees(out: list[int]) -> tuple[list[int], list[int]]:
    n = len(out)
    od = [popcount(o) for o in out]
    return od, [n - 1 - d for d in od]


def weight(deg: list[int], mask: int) -> int:
    total = 0
    v = 0
    while mask:
        if mask & 1:
            total += deg[v]
        mask >>= 1
        v += 1
    return total


def leaving(out: list[int], mask: int) -> int:
    n = len(out)
    return sum(popcount(out[v] & ~mask) for v in range(n) if mask >> v & 1)


def psi1(n: int, j: int) -> int:
    return c2(j - 1) + 5 - n


def psi2(n: int, j: int) -> int:
    return c2(j + 1) + 7 - 2 * n


def phi(n: int, m: int, j: int) -> int:
    return m * m - m * (n - j) + c2(j) + 2


def mu(n: int, j: int) -> int:
    return min([psi1(n, j), psi2(n, j)] + [phi(n, m, j) for m in range(3, n - j)])


def lemmas_for(out: list[int], w: int, label: str, reversed_out: list[int]) -> None:
    """(a) to (f), Lemma A, B, C and (3) for one tournament and one set W, for every j with 3 <= j <= n - 4."""
    n = len(out)
    full = (1 << n) - 1
    od, ind = degrees(out)
    top = n + 2
    r = [w]
    for _ in range(top + n):
        r.append(step(out, r[-1]))
    s = [r[0]]
    for i in range(1, top + 1):
        s.append(s[-1] | r[i])
    m = popcount(w)

    # (a)
    for i in range(top):
        for p in range(3, n + 1):
            check(f"(a) {label}", r[i] & ~r[i + p] == 0)
    # (b), (e), (f)
    p_of: dict[int, int] = {}
    for i in range(top):
        diff = r[i] & ~r[i + 1]
        check(f"(b) {label}", popcount(diff) <= 1)
        if diff and popcount(diff) == 1:
            x = diff.bit_length() - 1
            p_of[i] = x
            check(f"(b) beats the rest {label}", (r[i] & ~(1 << x)) & ~out[x] == 0)
    for i, x in p_of.items():
        if i >= 1:
            ok = (i - 1) in p_of
            check(f"(e) exists {label}", ok)
            if ok:
                q = p_of[i - 1]
                check(f"(e) arc {label}", bool(out[q] >> x & 1))
                in_nb = [u for u in range(n) if r[i - 1] >> u & 1 and out[u] >> x & 1]
                check(f"(e) only {label}", in_nb == [q])
            first = min(a for a in range(top) if r[a] >> x & 1)
            check(f"(f) tau {label}", first in (i - 1, i))
    check(f"(f) different {label}", len(set(p_of.values())) == len(p_of))
    # (c)
    for i in range(top):
        if s[i] != full:
            prev = s[i - 1] if i else 0
            ok = True
            found = False
            for a in range(n):
                if s[i] >> a & 1:
                    ends = out[a] & ~s[i]
                    if ends:
                        found = True
                        if prev >> a & 1 or ends & ~s[i + 1]:
                            ok = False
            check(f"(c) {label}", ok and found and (s[i + 1] & ~s[i]) != 0)

    for j in range(3, n - 3):
        rj = r[j]
        size = popcount(rj)
        y = s[j] & ~rj
        allowed = 0
        for i in (j - 1, j - 2):
            if i in p_of:
                allowed |= 1 << p_of[i]
        check(f"(d) {label}", y & ~allowed == 0)
        f = weight(od, rj) - weight(ind, w)
        leave = leaving(out, rj)
        check(f"O = C + leaving {label}", weight(od, rj) == c2(size) + leave)
        if s[j - 1] != full:
            if m >= 3:
                check(f"Lemma A (i) {label} j={j}", size >= m + j)
            elif m == 2:
                check(f"Lemma A (ii) {label} j={j}", size >= j + 2 or (size == j + 1 and leave >= 3))
            else:
                check(f"Lemma A (iii) {label} j={j}", size >= j or (size == j - 1 and leave >= 3))
            if rj != full:
                if m >= 3:
                    check(f"Lemma B m>=3 {label} j={j}", 3 <= m <= n - 1 - j and f >= phi(n, m, j))
                elif m == 2:
                    check(f"Lemma B m=2 {label} j={j}", f >= psi2(n, j))
                else:
                    check(f"Lemma B m=1 {label} j={j}", f >= psi1(n, j))
        elif rj != full:
            check(f"Lemma C {label} j={j}", f >= min(psi1(n, j), psi2(n, j)))
            wp = full & ~rj
            check(f"Lemma C |W'| {label}", popcount(wp) in (1, 2))
            rp = wp
            for _ in range(j):
                rp = step(reversed_out, rp)
            check(f"Lemma C disjoint {label}", rp & w == 0)
            f_rev = weight(ind, rp) - weight(od, wp)  # out-degrees of T' are in-degrees of T
            check(f"Lemma C chain {label}", f >= f_rev)
        if rj == full:
            check(f"f >= 0 when R_j = V {label}", f >= 0)
        check(f"(3) {label} j={j}", f >= min(0, mu(n, j)))


def reverse(out: list[int]) -> list[int]:
    n = len(out)
    rev = [0] * n
    for a in range(n):
        for b in range(n):
            if out[a] >> b & 1:
                rev[b] |= 1 << a
    return rev


def statement_two(out: list[int], label: str, top: int) -> None:
    """(2): A^(j+1) has a non-zero permanent exactly if f_(T,j)(W) >= 0 for all W, for j = 0, ..., top - 1."""
    n = len(out)
    od, ind = degrees(out)
    ok = permanent_pattern(out, top)
    for j in range(top):
        good = True
        for w in range(1, 1 << n):
            rj = w
            for _ in range(j):
                rj = step(out, rj)
            if weight(od, rj) - weight(ind, w) < 0:
                good = False
                break
        check(f"(2) {label} j={j}", good == ok[j + 1])


def section_four(n: int) -> None:
    out = t_star(n)
    od, ind = degrees(out)
    for j in range(3, n - 3):
        def r_of(w: int) -> int:
            for _ in range(j):
                w = step(out, w)
            return w

        w = 1
        rj = r_of(w)
        expect = sum(1 << i for i in range(j - 2)) | 1 << j  # v_1, ..., v_(j-2), v_(j+1)
        check(f"section 4, W = v_1, n={n} j={j}", rj == expect and leaving(out, rj) == 3 and weight(ind, w) == n - 2
              and weight(od, rj) - weight(ind, w) == psi1(n, j))
        w = 3
        rj = r_of(w)
        expect = sum(1 << i for i in range(j - 1)) | 1 << j | 1 << (j + 1)
        check(f"section 4, W = v_1 v_2, n={n} j={j}", rj == expect and leaving(out, rj) == 3
              and weight(ind, w) == 2 * n - 4 and weight(od, rj) - weight(ind, w) == psi2(n, j))
        for m in range(3, n - j):
            w = (1 << m) - 1
            rj = r_of(w)
            check(f"section 4, W = v_1..v_m, n={n} j={j} m={m}", rj == (1 << (m + j)) - 1 and leaving(out, rj) == 1
                  and leaving(out, w) == 1 and weight(od, rj) - weight(ind, w) == phi(n, m, j))
    for j in range(3):
        w = 7
        rj = w
        for _ in range(j):
            rj = step(out, rj)
        f = weight(od, rj) - weight(ind, w)
        check(f"section 4, j={j} n={n}", rj == (1 << (3 + j)) - 1 and f == c2(3 + j) + 5 - 3 * (n - 1) and f < 0)


def j_zero(n: int) -> int:
    return next(j for j in range(3, n - 3) if mu(n, j) >= 0)


def j_one(n: int) -> int:
    return next(j for j in range(0, n + 1) if (n - j) ** 2 // 4 <= c2(j) + 2)


def main() -> int:
    rng = random.Random(20261228)

    # Theorem 2 against the definition, and its closed formula.
    small = {3: 1, 4: 3, 5: 4, 6: 4, 7: 5}
    star_h: dict[int, int] = {}
    for n in range(3, 27):
        h = hall_exponent(t_star(n), n + 2)
        star_h[n] = h
        if n in small:
            check(f"Theorem 2 small n={n}", h == small[n])
        else:
            check(f"Theorem 2 n={n}", h == 1 + j_zero(n))
        if n >= 13:
            check(f"Theorem 2 closed formula n={n}", h == 1 + j_one(n))
    print("Hall exponents of LD(T*_n), n = 3..26, from the definition:", [star_h[n] for n in range(3, 27)])
    for n in range(8, 401):
        mus = {j: mu(n, j) for j in range(3, n - 3)}
        j0 = next(j for j in range(3, n - 3) if mus[j] >= 0)
        check(f"j_zero, n={n}", j0 == j_zero(n))
        check(f"mu does not fall, n={n}", all(mus[j] <= mus[j + 1] for j in range(3, n - 4)))
        check(f"j_0 <= n - 4, n={n}", j0 <= n - 4)
        if n >= 11:
            check(f"j_0 <= n - 6, n={n}", j0 <= n - 6 and mus[n - 6] >= 0)
        if n >= 13:
            check(f"j_0 = j_1, n={n}", j0 == j_one(n))
            # the least value of phi_m(j) over all whole m, and where it is taken
            for j in range(3, n - 5):
                low = min(phi(n, m, j) for m in range(-2, n + 3))
                mid = (n - j) // 2
                check(f"least phi, n={n} j={j}", low == c2(j) + 2 - (n - j) ** 2 // 4 == phi(n, mid, j) and 3 <= mid <= n - 1 - j)
    # for n = 8, ..., 12 the closed formula is not claimed; say where it differs
    print("n = 8..12: 1 + j_0 =", [1 + j_zero(n) for n in range(8, 13)], "; 1 + j_1 =", [1 + j_one(n) for n in range(8, 13)])

    for n in range(7, 15):
        section_four(n)

    # the lemmas on T*_n and on random strong tournaments, all sets W
    for n, count in ((7, 60), (8, 40), (9, 20), (10, 8), (11, 3)):
        tours = [("T*", t_star(n))] + [(f"random {i}", random_strong(n, rng)) for i in range(count)]
        for name, out in tours:
            rev = reverse(out)
            for w in range(1, 1 << n):
                lemmas_for(out, w, f"n={n} {name}", rev)
    # near T*_n: one arc turned, still strong
    turned = 0
    for n in (8, 9):
        base = t_star(n)
        for a, b in combinations(range(n), 2):
            out = list(base)
            if out[a] >> b & 1:
                out[a] &= ~(1 << b)
                out[b] |= 1 << a
            else:
                out[b] &= ~(1 << a)
                out[a] |= 1 << b
            if is_strong(out):
                turned += 1
                rev = reverse(out)
                for w in range(1, 1 << n):
                    lemmas_for(out, w, f"n={n} T* with {a},{b} turned", rev)
    print("lemmas: 136 tournaments with 7 to 11 vertices (5 of them T*_n) and", turned, "strong ones that differ from T*_8 or T*_9 in one arc")

    # (2) from the definition
    for n, count in ((4, 6), (5, 8), (6, 6), (7, 4), (8, 2)):
        for i in range(count):
            statement_two(random_strong(n, rng), f"n={n} random {i}", n + 2)
        statement_two(t_star(n), f"n={n} T*", n + 2)

    # Theorem 1 and Theorem 3 on random strong tournaments and on all one-arc changes of T*_n
    equal = tried_one = tried_three = 0
    for n, count in ((8, 150), (9, 80), (10, 40), (11, 25), (12, 12), (13, 6)):
        tours = [random_strong(n, rng) for _ in range(count)]
        base = t_star(n)
        for a, b in combinations(range(n), 2):
            out = list(base)
            if out[a] >> b & 1:
                out[a] &= ~(1 << b)
                out[b] |= 1 << a
            else:
                out[b] &= ~(1 << a)
                out[a] |= 1 << b
            if is_strong(out):
                tours.append(out)
        for out in tours:
            ok = permanent_pattern(out, 2 * n + 4)
            h = next(k for k in range(1, 2 * n + 5) if ok[k])
            check(f"Theorem 1 n={n}", h <= star_h[n])
            equal += h == star_h[n]
            tried_one += 1
            tried_three += n >= 11
            if n >= 11:
                hstar = max([k for k in range(1, 2 * n + 5) if not ok[k]], default=0) + 1
                check(f"Theorem 3 n={n}", hstar <= star_h[n])
    print("Theorem 1:", tried_one, "tournaments with 8 to 13 vertices (313 random, the others one arc from T*_n); Theorem 3:", tried_three, "of them, with 11 to 13 vertices")
    print("tournaments other than T*_n with the same Hall exponent among those tried:", equal)
    for n in range(11, 20):
        ok = permanent_pattern(t_star(n), 2 * n + 4)
        check(f"Theorem 3 for T*_n, n={n}", all(ok[k] for k in range(star_h[n], 2 * n + 5)))

    print(f"{CHECKS} checks, failures {len(FAILS)}")
    for name in FAILS:
        print("  failed:", name)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
