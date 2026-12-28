"""Test of the definitions in ConjectureLab/Challenges/RookTotalDomination.lean, before any Lean proof.

The Lean definitions (IsTotalDominating, gammaT, rook, Admissible, fPart, f) are written out again here in Python,
as literally as possible, and what they give is compared with

- facts printed in the source (W. Carballosa, J. Wisby, "Total k-domination in Cartesian product of complete
  graphs", arXiv:2001.07850v4): the values on p. 6 and in Propositions 2.9 and 3.1 and in (19), the bounds of
  Lemma 2.1, Theorem 2.6, Theorem 2.7 and Proposition 4.1, and the rook wording of Problem 1 on p. 2;
- for the formula f, which is the problem record's and not the source's, a second program written in another way,
  and the four values that PROOF.md prints.

This is a test of the definitions on small cases, not a proof of anything. It uses nothing else from this folder.
Integers only.

Run: uv run python problems/rook_total_domination/lean_definitions_check.py
"""

from __future__ import annotations

import sys
from itertools import combinations, product

Cell = tuple[int, int]

# ---------------------------------------------------------------------------------------------------------------
# The Lean definitions, written out.


def complete_adj(u: int, v: int) -> bool:
    """Mathlib: completeGraph is the top graph: u and v are adjacent exactly if they differ."""
    return u != v


def rook_adj(x: Cell, y: Cell) -> bool:
    """Lean: rook n m = completeGraph (Fin n) □ completeGraph (Fin m), and Mathlib's boxProd_adj:
    (G □ H).Adj x y ↔ G.Adj x.1 y.1 ∧ x.2 = y.2 ∨ x.1 = y.1 ∧ H.Adj x.2 y.2."""
    return (complete_adj(x[0], y[0]) and x[1] == y[1]) or (x[0] == y[0] and complete_adj(x[1], y[1]))


def cells(n: int, m: int) -> list[Cell]:
    return [(i, j) for i in range(n) for j in range(m)]


def is_total_dominating(n: int, m: int, k: int, s: frozenset[Cell]) -> bool:
    """Lean: IsTotalDominating G k S: for every v, k ≤ the number of w with w ∈ S ∧ G.Adj v w."""
    return all(k <= sum(1 for w in cells(n, m) if w in s and rook_adj(v, w)) for v in cells(n, m))


def gamma_t(n: int, m: int, k: int) -> int:
    """Lean: gammaT G k = sInf {t | ∃ S, S.card = t ∧ IsTotalDominating G k S}; the infimum of the empty set is 0."""
    board = cells(n, m)
    for t in range(len(board) + 1):
        for chosen in combinations(board, t):
            if is_total_dominating(n, m, k, frozenset(chosen)):
                return t
    return 0


def exists_set(n: int, m: int, k: int) -> bool:
    """Whether a total k-dominating set exists. The whole board is one if any set is."""
    return is_total_dominating(n, m, k, frozenset(cells(n, m)))


def monus(x: int, y: int) -> int:
    """Subtraction of natural numbers in Lean: 0 if y > x."""
    return x - y if x >= y else 0


def admissible(n: int, m: int, a: int, b: int, t: int) -> bool:
    """Lean: Admissible n m a b T."""
    return (
        a * n <= t
        and b * m <= t
        and a * n + b * m <= t + a * (monus(t, a * n) // 2) + b * (monus(t, b * m) // 2)
    )


def f_part(n: int, m: int, k: int, a: int) -> int:
    """Lean: fPart n m k a = sInf {T | Admissible n m a (k - a) T}."""
    t = 0
    while not admissible(n, m, a, monus(k, a), t):
        t += 1
    return t


def f(n: int, m: int, k: int) -> int:
    """Lean: f n m k = the infimum of fPart n m k a over a : Fin (k + 1)."""
    return min(f_part(n, m, k, a) for a in range(k + 1))


# ---------------------------------------------------------------------------------------------------------------
# Separate programs to compare with.


def rooks_attack(n: int, m: int, k: int, rows: tuple[int, ...]) -> bool:
    """Problem 1 of the source, p. 2: rooks on distinct squares, 'each cell is dominated by at least k rooks
    considering that no rook dominated the square where it is placed and no rook obstructs other rooks'. rows[i] is
    the set of columns with a rook in row i, as a bit mask."""
    column = [sum((rows[i] >> j) & 1 for i in range(n)) for j in range(m)]
    for i in range(n):
        in_row = bin(rows[i]).count("1")
        for j in range(m):
            here = (rows[i] >> j) & 1
            if in_row + column[j] - 2 * here < k:
                return False
    return True


def fewest_rooks(n: int, m: int, k: int) -> int | None:
    """The least number of rooks in Problem 1, by trying every placement; None if no placement works."""
    best: int | None = None
    for rows in product(range(1 << m), repeat=n):
        count = sum(bin(r).count("1") for r in rows)
        if (best is None or count < best) and rooks_attack(n, m, k, rows):
            best = count
    return best


def f_second(n: int, m: int, k: int) -> int:
    """The formula of STATEMENT.md again, from the top down: every T from an + bm downwards is tried, with ordinary
    integers, and the least T that passes is kept."""
    best: int | None = None
    for a in range(k + 1):
        b = k - a
        least = None
        for t in range(a * n + b * m, -1, -1):
            if t >= a * n and t >= b * m and t + a * ((t - a * n) // 2) + b * ((t - b * m) // 2) >= a * n + b * m:
                least = t
        assert least is not None
        if best is None or least < best:
            best = least
    assert best is not None
    return best


# ---------------------------------------------------------------------------------------------------------------


def ceil_half(k: int) -> int:
    return (k + 1) // 2


def run(mutant: str = "") -> int:
    """All comparisons; with a mutant, one definition is replaced for this run and put back afterwards."""
    global rook_adj, admissible
    kept = (rook_adj, admissible)
    try:
        return compare(mutant)
    finally:
        rook_adj, admissible = kept


def compare(mutant: str) -> int:
    global rook_adj, admissible  # the mutants replace one definition
    if mutant == "closed":  # a cell counts for itself
        original = rook_adj
        rook_adj = lambda x, y: x == y or original(x, y)  # noqa: E731
    if mutant == "king":  # rows only
        rook_adj = lambda x, y: x[0] == y[0] and x[1] != y[1]  # noqa: E731
    if mutant == "ceil":  # rounding up in the third condition

        def admissible(n: int, m: int, a: int, b: int, t: int) -> bool:
            return (
                a * n <= t
                and b * m <= t
                and a * n + b * m <= t + a * ((monus(t, a * n) + 1) // 2) + b * ((monus(t, b * m) + 1) // 2)
            )

    done = 0
    failures: list[str] = []

    def check(name: str, ok: bool) -> None:
        nonlocal done
        done += 1
        if not ok:
            failures.append(name)

    small = [(n, m) for n in range(1, 5) for m in range(n, 5)] + [(2, 5), (2, 6), (3, 5)]

    # 1. The Lean wording against the rook wording of the source, on every board of the list and k = 1, ..., 4.
    values: dict[tuple[int, int, int], int] = {}
    for n, m in small:
        for k in range(1, 5):
            lean = gamma_t(n, m, k)
            values[(n, m, k)] = lean
            rooks = fewest_rooks(n, m, k)
            check(f"rooks {n}x{m} k={k}", (rooks is None and lean == 0 and not exists_set(n, m, k)) or rooks == lean)

    # 2. Values printed in the source.
    check("p. 6: gamma_2t(K4 [] K4) = 6", values[(4, 4, 2)] == 6)
    check("p. 6 and (19): gamma_3t(K4 [] K4) = 10", values[(4, 4, 3)] == 10)
    for m in range(2, 7):
        check(f"Proposition 3.1: gamma_2t(K2 [] K{m}) = 4", values[(2, m, 2)] == 4)
    check("Proposition 2.9, k = 2", values[(4, 4, 2)] == 2 * ceil_half(2) * (2 + 2 - ceil_half(2)))

    # 3. Bounds of the source on the boards of the list.
    for (n, m, k), value in values.items():
        if 2 <= k <= n <= m:
            check(f"Lemma 2.1 {n}x{m} k={k}", (k * (n + 1)) // 2 + 1 <= value <= k * n)
        if 2 <= k < n <= m:
            check(f"Theorem 2.7 {n}x{m} k={k}", value <= ceil_half(k) * (n + m - 2 * ceil_half(k) + 2) - 1)
        if k == 3 and 3 <= n <= m and exists_set(n, m, k):
            check(f"Proposition 4.1 {n}x{m}", value >= 2 * n + 2)
        if 2 <= k <= n and k <= m and (n, m, k + 1) in values:
            check(f"Theorem 2.6 {n}x{m} k={k}", values[(n, m, k + 1)] <= value + n)

    # 4. No set at all: the value is Lean's 0, and the board has too few neighbours.
    check("1x1, k = 1: no set, value 0", not exists_set(1, 1, 1) and values[(1, 1, 1)] == 0)
    check("2x2, k = 3: no set, value 0", not exists_set(2, 2, 3) and values[(2, 2, 3)] == 0)

    # 5. The formula f: against the second program, and the values printed in PROOF.md.
    for n in range(0, 14):
        for m in range(0, 14):
            for k in range(0, 7):
                if f(n, m, k) != f_second(n, m, k):
                    failures.append(f"f {n} {m} {k}")
    done += 1
    check("f(3, 3, 3) = 7 (PROOF.md, section 5)", f(3, 3, 3) == 7)
    check("f(9, 9, 3) = 20 (PROOF.md, section 4)", f(9, 9, 3) == 20)
    check("f(12, 12, 3) = 27 (PROOF.md, section 4)", f(12, 12, 3) == 27)
    check("f(5, 10, 3) = 14 (PROOF.md, section 4)", f(5, 10, 3) == 14)

    # 6. The two parts of Claim on the boards of the list (a test of the statement, not a proof).
    for (n, m, k), value in values.items():
        if exists_set(n, m, k):
            check(f"Claim, first part {n}x{m} k={k}", f(n, m, k) <= value)
        if n >= 2 and k <= m and (2 * k + 1) * n <= 3 * m:
            check(f"Claim, second part {n}x{m} k={k}", value == k * n and f(n, m, k) == k * n)
    check("3x3, k = 3: f = 7 but the value is larger (PROOF.md, section 5)", values[(3, 3, 3)] > 7)

    print(f"{done} comparisons, failures {len(failures)}")
    for name in failures[:20]:
        print("  failed:", name)
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    return run(args[0].removeprefix("--mutant=") if args else "")


if __name__ == "__main__":
    sys.exit(main())
