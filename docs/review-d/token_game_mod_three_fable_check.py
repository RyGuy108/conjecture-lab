"""Review check for problems/token_game_mod_three, written by the reviewer (account D). Imports nothing from the folder.

Run from the repo root:
    uv run python docs/review-d/token_game_mod_three_fable_check.py          # n <= 5, about 1 minute
    uv run python docs/review-d/token_game_mod_three_fable_check.py --six    # also n = 6 up to 108 tokens, some minutes

Game: take one token from one pile, or one from each of two different piles; who takes the last token wins.
A position is a tuple a = (a_1, ..., a_n): a_i piles of i tokens. All outcomes are computed from the rules,
in order of the number of tokens T. Integers only.

Checked against PROOF.md (commit named in the Review section of RESULT.md):
  - Theorem 1 (i), (ii) on every computed position;
  - the table of section 3: number of exceptions, largest total, and the two empty layers J, J + 1;
  - statement (1) and inequality (2) of section 3 on the computed range;
  - Lemma 1 (a) to (e) with the least t for which the hypothesis of the lemma holds, with the thresholds printed there;
  - Lemma 2 on the computed range;
  - the numbers of Lemma 3 and the inequalities in its proof, for n up to 5000;
  - three outcomes for n = 7 that the source (hexagon:2612.01254v1, Theorem 1.3) states, by a second solver;
  - the 15 exceptions for n = 3 against Lemma 3.3 of arXiv:2605.23213v1.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from functools import lru_cache

FAIL: list[str] = []
DONE: dict[str, int] = {}


def case(name: str, ok: bool, detail: str = "") -> None:
    DONE[name] = DONE.get(name, 0) + 1
    if not ok and len(FAIL) < 30:
        FAIL.append(f"{name}: {detail}")


def positions(n: int, bound: int):
    """All a with sum i a_i <= bound, grouped by the sum."""
    groups: list[list[tuple[int, ...]]] = [[] for _ in range(bound + 1)]
    a = [0] * n

    def go(i: int, total: int) -> None:
        if i < 0:
            groups[total].append(tuple(a))
            return
        for count in range((bound - total) // (i + 1) + 1):
            a[i] = count
            go(i - 1, total + count * (i + 1))
        a[i] = 0

    go(n - 1, 0)
    return groups


def options(a: tuple[int, ...]):
    """All positions one move away. Index i holds the piles of i + 1 tokens."""
    n = len(a)
    present = [i for i in range(n) if a[i]]
    singles = []
    for i in present:
        b = list(a)
        b[i] -= 1
        if i:
            b[i - 1] += 1
        singles.append((i, b))
        yield tuple(b)
    for i, b in singles:  # a second token, from a pile that was there before the first one was taken
        for j in present:
            if j < i or (j == i and a[i] < 2):
                continue
            c = list(b)
            c[j] -= 1
            if j:
                c[j - 1] += 1
            yield tuple(c)


def solve(n: int, bound: int):
    """lost[T] = set of positions with T tokens that are lost for the player to move."""
    groups = positions(n, bound)
    lost: list[set] = [set() for _ in range(bound + 1)]
    for total in range(bound + 1):
        for a in groups[total]:
            tokens = lambda b: sum((i + 1) * x for i, x in enumerate(b))
            if not any(b in lost[tokens(b)] for b in options(a)):
                lost[total].add(a)
    return groups, lost


def odd_piles(a: tuple[int, ...]) -> int:
    return sum(a[0::2])


def study(n: int, bound: int, largest_before: int, expect: tuple[int, int] | None):
    groups, lost = solve(n, bound)
    exceptions = []
    for total in range(bound + 1):
        for a in groups[total]:
            is_lost = a in lost[total]
            o = odd_piles(a)
            if o == 0:
                case("Theorem 1 (i): all piles even, lost", is_lost, str(a))
            elif o <= 2:
                case("Theorem 1 (ii): one or two odd piles, won", not is_lost, str(a))
            elif is_lost != (total % 3 == 0):
                exceptions.append((total, a))
    top = max((t for t, _ in exceptions), default=0)
    print(f"n = {n}, all positions up to {bound} tokens ({sum(map(len, groups))} positions): {len(exceptions)} exceptions, largest total {top}", flush=True)
    if expect is not None:
        case("section 3, table: number of exceptions and largest total", (len(exceptions), top) == expect, f"n={n}: {(len(exceptions), top)}")
    if n <= 2:
        case("n = 1, 2: no exception", not exceptions, f"n={n}")
        return top
    if n == 3:
        # Lemma 3.3 of arXiv:2605.23213v1: the positions with a_1 + a_3 >= 3 that it lists as lost with T not divisible by 3,
        # and (marked with a dagger there) as won with T divisible by 3
        lost_there = {(0, 1, 3), (0, 2, 3), (1, 0, 2), (1, 0, 5), (2, 0, 1)}
        won_there = {(0, 0, 4), (0, 0, 5), (1, 1, 2), (1, 1, 3), (1, 1, 4), (1, 1, 5), (2, 2, 3), (3, 0, 1), (3, 0, 2), (3, 0, 5)}
        case("n = 3: the 15 exceptions are those of Lemma 3.3 of arXiv:2605.23213v1", {a for _, a in exceptions} == lost_there | won_there, str(exceptions))
        case("n = 3: (2, 2, 3) is the only exception with all a_i >= 2 (RESULT.md)", [a for _, a in exceptions if min(a) >= 2] == [(2, 2, 3)])
    base = max(largest_before, 4 * n)
    c = 3 if n % 2 == 0 else 6
    layer_top: dict[int, int] = {}
    for t, a in exceptions:
        layer_top[a[-1]] = max(layer_top.get(a[-1], 0), t)
    most_layer = bound // n
    # (1): in layer j there is no exception with T > base + c j
    for j, t in layer_top.items():
        case("section 3, (1): no exception with T > B + c j in layer j", t <= base + c * j, f"n={n} layer {j}: exception with T={t}, B + c j = {base + c * j}")
    if c < n:
        case("section 3, (2): A_n <= max(A_(n-1), 4n) n/(n - c), and the range computed reaches that bound",
             top * (n - c) <= base * n and bound * (n - c) >= base * n, f"n={n}: top={top}, bound={bound}, B n/(n-c)={Fraction(base * n, n - c)}")
    else:
        empty = [j for j in range(3, most_layer) if j not in layer_top and j + 1 not in layer_top]
        first = empty[0]
        print(f"   first two layers J, J + 1 with J >= 3 and no exception: {first}, {first + 1}; B + 6 (J + 1) = {base + 6 * (first + 1)}")
        case("section 3, stopping rule for n = 3 and n = 5: the range computed reaches B + 6 (J + 1)", bound >= base + 6 * (first + 1), f"n={n}")
        case("section 3: every exception is in a layer below J", all(j < first for j in layer_top), f"n={n}")
    # Lemma 2 on the range: after two layers without exception (j >= 5, or n even) no later layer has one
    start = 3 if n % 2 else 0
    clear = next((j for j in range(start, most_layer) if j not in layer_top and j + 1 not in layer_top), None)
    if clear is not None:
        case("Lemma 2 on the range: no exception after two layers without one", all(j < clear for j in layer_top), f"n={n}")

    # Lemma 1 (a) to (e), with the least t >= 4n for which its hypothesis holds on the range
    worst_below = 0
    for j in range(1, most_layer + 1):
        worst_below = max(worst_below, layer_top.get(j - 1, 0))
        t = max(4 * n, worst_below)  # all positions with o >= 3 and T > t in layers < j are regular (on the range)
        for total in range(t + 1, bound + 1):
            for a in groups[total]:
                if a[-1] != j or odd_piles(a) < 3:
                    continue
                o, is_lost, r = odd_piles(a), a in lost[total], total % 3
                if r == 2 and total > t + 2:
                    case("Lemma 1 (a)", not is_lost, f"n={n} {a}")
                if r == 1 and total > t + 1 and (n % 2 == 0 or o >= 4):
                    case("Lemma 1 (b)", not is_lost, f"n={n} {a}")
                if n % 2 and r == 0 and o == 4 and total > t + 3:
                    case("Lemma 1 (c)", is_lost, f"n={n} {a}")
                if n % 2 and r == 1 and o == 3 and total > t + 4:
                    case("Lemma 1 (d)", not is_lost, f"n={n} {a}")
                if r == 0 and total > t + c:
                    case("Lemma 1 (e)", is_lost, f"n={n} {a}")
                if total > t + c:
                    case("Lemma 1: regular for T > t + c", is_lost == (r == 0), f"n={n} {a}")
    return top


@lru_cache(maxsize=None)
def lost_piles(piles: tuple[int, ...]) -> bool:
    """A second solver: a position is a sorted tuple of pile sizes. Lost if no move leads to a lost position."""
    k = len(piles)
    for i in range(k):
        if i and piles[i] == piles[i - 1]:
            continue
        one = list(piles)
        one[i] -= 1
        rest = tuple(sorted(x for x in one if x))
        if lost_piles(rest):
            return False
        for j in range(i + 1, k):
            if j > i + 1 and piles[j] == piles[j - 1]:
                continue
            two = list(one)
            two[j] -= 1
            if lost_piles(tuple(sorted(x for x in two if x))):
                return False
    return True


def piles_of(a: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(sorted(size for size, count in enumerate(a, 1) for _ in range(count)))


def main() -> int:
    six = "--six" in sys.argv[1:]
    a1 = study(1, 60, 0, (0, 0))
    a2 = study(2, 60, a1, (0, 0))
    a3 = study(3, 54, a2, (15, 18))
    a4 = study(4, 72, a3, (49, 24))
    a5 = study(5, 96, a4, (557, 54))
    case("section 3, table: B = 12, 18, 24", (max(a2, 12), max(a3, 16), max(a4, 20)) == (12, 18, 24))
    if six:
        a6 = study(6, 108, a5, None)
        case("Lemma 3: A_6 <= 108", a6 <= 108, str(a6))

    # the two solvers agree (n <= 4, up to 30 tokens)
    sys.setrecursionlimit(100000)
    groups, lost = solve(4, 30)
    for total in range(31):
        for a in groups[total]:
            case("the two solvers agree", lost_piles(piles_of(a)) == (a in lost[total]), str(a))
    # outcomes stated in Theorem 1.3 of the source for n = 7
    case("source, Theorem 1.3: (2,2,2,2,2,2,3) is won (63 tokens)", not lost_piles(piles_of((2, 2, 2, 2, 2, 2, 3))))
    case("source, Theorem 1.3: (0,2,2,2,2,2,3) is lost (61 tokens)", lost_piles(piles_of((0, 2, 2, 2, 2, 2, 3))))
    case("source, Theorem 1.3: (2,2,2,2,2,2,4) is lost (70 tokens)", lost_piles(piles_of((2, 2, 2, 2, 2, 2, 4))))
    case("source: (1,1,2,2,3,3,3) of Conjecture 3.1 breaks the rule", lost_piles((1, 1, 2, 2, 3, 3, 3)) != (15 % 3 == 0))

    # Lemma 3
    bound = {1: 0, 2: 0, 3: 18, 4: 24, 5: 54}
    for n in range(6, 12):
        c = 3 if n % 2 == 0 else 6
        bound[n] = (max(bound[n - 1], 4 * n) * n) // (n - c)  # A_n is an integer, so the floor is a bound
    case("Lemma 3: the numbers 108, 756, 1209, 3627, 5181, 11398", [bound[n] for n in range(6, 12)] == [108, 756, 1209, 3627, 5181, 11398], str(bound))
    for n in range(1, 12):
        case("Lemma 3: A_n <= 8 n^12 for n <= 11", bound[n] <= 8 * n**12)
    for n in range(12, 5001):
        case("Lemma 3: 4n n/(n - 6) <= 8n for n >= 12", Fraction(4 * n * n, n - 6) <= 8 * n)
        case("Lemma 3: 8 (n-1)^12 n/(n - 6) <= 8 n^12 for n >= 12", 8 * (n - 1) ** 12 * n <= 8 * n**12 * (n - 6))
        case("Lemma 3: n/(n - 3) <= n/(n - 6), so c <= 6 may be used", Fraction(n, n - 3) <= Fraction(n, n - 6))
    for n in range(1, 5001):
        f = 16 * n**10 + 3
        case("Theorem 2: f(n) n (n + 1)/2 > 8 n^12 and f(n) >= 3", f * n * (n + 1) > 16 * n**12 and f >= 3)

    for name in sorted(DONE):
        print(f"{DONE[name]:9d}  {name}")
    print(f"{sum(DONE.values())} cases, {len(FAIL)} failures")
    for line in FAIL:
        print("FAILED", line)
    return 1 if FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
