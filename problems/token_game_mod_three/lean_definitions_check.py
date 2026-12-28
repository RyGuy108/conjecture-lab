"""Test of the definitions in ConjectureLab/Challenges/TokenGameModThree.lean, before any Lean proof.

The Lean definitions (Step, Win, Lose, and the hypotheses of Claim) are written out again here in Python, as
literally as possible, and what they give is compared with

- a second program for the game as the sources word it (piles of positive size, empty piles dropped, one token
  from one pile or one token from each of two different piles, the last player to move wins);
- facts printed in the sources: Lemma 1.1, Corollary 1.1, Lemma 3.1, Lemma 3.3 with its lists of exceptions and
  Lemma 3.4 of A. Danai, P. Ellis, T. A. Thanatipanonda, "Generalizing OOOOOOB", arXiv:2605.23213v1, and Remark 1.2
  of J. McBee, hexagonmath.org/2612.01254v1.

This is a test of the definitions on small cases, not a proof of anything. It uses nothing else from this folder.
Integers only.

Run: uv run python problems/token_game_mod_three/lean_definitions_check.py
"""

from __future__ import annotations

import sys
from functools import cache
from itertools import combinations_with_replacement

Position = tuple[int, ...]  # a multiset of pile sizes, sorted; 0 is an empty pile

MUTANT = ""

# ---------------------------------------------------------------------------------------------------------------
# The Lean definitions, written out.


def steps(p: Position) -> set[Position]:
    """Lean: Step p q. Either p = (s + 1) ::ₘ r and q = s ::ₘ r, or p = (s + 1) ::ₘ (s' + 1) ::ₘ r and
    q = s ::ₘ s' ::ₘ r."""
    out: set[Position] = set()
    for i, a in enumerate(p):
        if a == 0:
            continue
        r = p[:i] + p[i + 1 :]
        out.add(tuple(sorted((a - 1, *r))))
        if MUTANT == "one-only":
            continue
        for j, b in enumerate(r):
            if b == 0:
                continue
            if MUTANT == "different-sizes" and a == b:
                continue
            r2 = r[:j] + r[j + 1 :]
            out.add(tuple(sorted((a - 1, b - 1, *r2))))
    return out


@cache
def lose(p: Position) -> bool:
    """Lean: Lose p holds if every q with Step p q has Win q, and Win p if some q with Step p q has Lose q. The
    number of tokens falls with every step, so each position is of exactly one kind."""
    if MUTANT == "misere" and sum(p) == 0:
        return False
    return all(not lose(q) for q in steps(p))


def hypotheses(n: int, threshold: int, p: Position) -> bool:
    """Lean: the hypotheses of Claim for f n = threshold: every x in p is at most n, and p.count i is at least
    the threshold for every i with 1 <= i <= n."""
    return all(x <= n for x in p) and all(p.count(i) >= threshold for i in range(1, n + 1))


# ---------------------------------------------------------------------------------------------------------------
# A second program: the game as the sources word it, on counts (a_1, ..., a_n).


@cache
def p_position(a: tuple[int, ...]) -> bool:
    """a[i] is the number of piles with i + 1 tokens. A pile that loses its last token is dropped."""
    n = len(a)
    options: list[tuple[int, ...]] = []
    for i in range(n):
        if a[i] == 0:
            continue
        one = list(a)
        one[i] -= 1
        if i > 0:
            one[i - 1] += 1
        options.append(tuple(one))
        for k in range(i, n):
            if a[k] == 0 or (k == i and a[i] < 2):
                continue
            two = list(one)
            two[k] -= 1
            if k > 0:
                two[k - 1] += 1
            options.append(tuple(two))
    return not any(p_position(q) for q in options)


def position(a: tuple[int, ...], empty: int = 0) -> Position:
    """The multiset with a[i] piles of size i + 1, and some empty piles."""
    return tuple(sorted([0] * empty + [i + 1 for i, count in enumerate(a) for _ in range(count)]))


def tokens(a: tuple[int, ...]) -> int:
    return sum((i + 1) * count for i, count in enumerate(a))


def lemma_3_3(a: tuple[int, int, int]) -> bool:
    """Lemma 3.3 of Danai, Ellis and Thanatipanonda: the P-positions with piles of at most 3 tokens."""
    a1, a2, a3 = a
    if a1 == 0 and a3 == 0:
        return True
    if a in {(0, 1, 3), (0, 2, 3), (1, 0, 2), (1, 0, 5), (2, 0, 1)}:
        return True
    if (a1 + 2 * a2) % 3 != 0:
        return False
    if a1 == 0 and a2 % 3 == 0 and a3 in (1, 2):
        return False
    if a1 == 1 and a2 % 3 == 1 and a3 in (0, 1):
        return False
    if a1 == 2 and a2 % 3 == 2 and a3 == 0:
        return False
    dagger = {(0, 0, 4), (0, 0, 5), (1, 1, 2), (1, 1, 3), (1, 1, 4), (1, 1, 5), (2, 2, 3), (3, 0, 1), (3, 0, 2), (3, 0, 5)}
    return a not in dagger


def parities_lemma_3_1(piles: tuple[int, ...]) -> bool:
    """Lemma 3.1 of Danai, Ellis and Thanatipanonda: the P-positions with 3, 4 or 5 piles, by the parities of the
    piles in non-decreasing order (empty piles allowed, as in its proof)."""
    word = "".join("eo"[x % 2] for x in piles)
    return word in {"eee", "ooo", "eeee", "eooo", "eeeee", "eeooo", "ooeeo", "ooooe"}


def compare(mutant: str = "") -> int:
    global MUTANT
    MUTANT = mutant
    lose.cache_clear()
    done = 0
    failures: list[str] = []

    def check(name: str, ok: bool) -> None:
        nonlocal done
        done += 1
        if not ok:
            failures.append(name)

    # 1. The Lean wording against the second program: all (a1, a2, a3, a4) with at most 14 tokens, with 0 and with
    #    2 empty piles added to the multiset.
    count = 0
    agree = True
    for a1 in range(15):
        for a2 in range(8):
            for a3 in range(5):
                for a4 in range(4):
                    a = (a1, a2, a3, a4)
                    if tokens(a) > 14:
                        continue
                    count += 1
                    expected = p_position(a)
                    if lose(position(a)) != expected or lose(position(a, 2)) != expected:
                        agree = False
    check(f"second program, {count} positions with piles up to 4", agree)

    # 2. Lemma 1.1 and Corollary 1.1: all piles even gives P; exactly one or two odd piles give N.
    even_ok = True
    odd_ok = True
    for size in range(1, 6):
        for piles in combinations_with_replacement(range(1, 7), size):
            if sum(piles) > 16:
                continue
            odd = sum(1 for x in piles if x % 2 == 1)
            if odd == 0 and not lose(piles):
                even_ok = False
            if odd in (1, 2) and lose(piles):
                odd_ok = False
    check("Lemma 1.1: all piles even", even_ok)
    check("Corollary 1.1: one or two odd piles", odd_ok)

    # 3. Lemma 3.1: three, four or five piles, sizes 0 to 5.
    for size in (3, 4, 5):
        ok = all(
            lose(piles) == parities_lemma_3_1(piles) for piles in combinations_with_replacement(range(6), size)
        )
        check(f"Lemma 3.1 with {size} piles", ok)

    # 4. Lemma 3.3: piles of at most 3 tokens, a1, a2 <= 6 and a3 <= 5 as in Figure 3.1, and all with T <= 24.
    figure = all(
        lose(position((a1, a2, a3))) == lemma_3_3((a1, a2, a3))
        for a1 in range(7)
        for a2 in range(7)
        for a3 in range(6)
    )
    check("Lemma 3.3 on the range of Figure 3.1", figure)
    upto = all(
        lose(position((a1, a2, a3))) == lemma_3_3((a1, a2, a3))
        for a1 in range(25)
        for a2 in range(13)
        for a3 in range(9)
        if a1 + 2 * a2 + 3 * a3 <= 24
    )
    check("Lemma 3.3 for all positions with at most 24 tokens", upto)

    # 5. Lemma 3.4: k piles of size 1 and one pile of size n.
    ok = True
    for n in range(1, 7):
        for k in range(13):
            expected = (k + n) % 3 == 0 if k >= 2 * n else (k + 2 * n) % 4 == 0
            if lose(tuple(sorted([1] * k + [n]))) != expected:
                ok = False
    check("Lemma 3.4", ok)

    # 6. McBee, Remark 1.2: (2, 2) and (2, 5) are N-positions with 6 and 12 tokens.
    check("Remark 1.2: (2, 2)", not lose(position((2, 2))) and tokens((2, 2)) == 6)
    check("Remark 1.2: (2, 5)", not lose(position((2, 5))) and tokens((2, 5)) == 12)

    # 7. The hypotheses of Claim: with threshold 2 and n = 3 they pick out the positions of Conjecture 3.1, on
    #    which the rule fails exactly at (2, 2, 3) for a_i <= 5 (Lemma 3.3).
    wrong = []
    for a1 in range(6):
        for a2 in range(6):
            for a3 in range(6):
                p = position((a1, a2, a3))
                if hypotheses(3, 2, p) != (min(a1, a2, a3) >= 2):
                    failures.append(f"hypotheses {a1} {a2} {a3}")
                if hypotheses(3, 2, p) and lose(p) != (sum(p) % 3 == 0):
                    wrong.append((a1, a2, a3))
    check("threshold 2, n = 3: the rule fails exactly at (2, 2, 3)", wrong == [(2, 2, 3)])
    check("a pile above n is refused", not hypotheses(3, 2, position((2, 2, 2, 1))))

    print(f"{done} comparisons, failures {len(failures)}")
    for name in failures[:20]:
        print("  failed:", name)
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    global MUTANT
    args = sys.argv[1:] if argv is None else argv
    try:
        return compare(args[0].removeprefix("--mutant=") if args else "")
    finally:
        MUTANT = ""
        lose.cache_clear()


if __name__ == "__main__":
    sys.exit(main())
