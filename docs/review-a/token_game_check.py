"""Reviewer's check of the frozen Lean statement ConjectureLab/Challenges/TokenGameModThree.lean against its sources (account A).

    python3 docs/review-a/token_game_check.py            # 12 seconds; uses g++ for part 3
    python3 docs/review-a/token_game_check.py --more     # 3.5 minutes and 200 MB: two larger tables of McBee
    python3 docs/review-a/token_game_check.py --wrong    # four wrong variants of the definitions; each must be noticed

Lean is not needed; standard library only. Sources: J. McBee, hexagonmath.org/2612.01254v1; A. Danai, P. Ellis, T. A. Thanatipanonda, arXiv:2605.23213v1.

1. Step as the file has it, by trying every s, s' and r, against McBee's section 2.1 (a list of piles, one entry above 0 lowered, or two
   entries above 0 at different places). Win and Lose as the least pair of sets closed under the two rules, built up from nothing: each
   position gets exactly one of them, and an empty pile changes nothing.
2. Lemma 3.2 of Danai, Ellis and Thanatipanonda (six piles, two of them of size 1), which the author's test does not use. It is right after two
   changes to the printed text; one of the two is forced by Lemma 3.3 of the same paper, by which 1, 1, 2, 2, 3, 3 is a P-position.
3. Outcomes from the C++ program token_game_outcomes.cpp (positions with empty piles, larger totals) against McBee: Table 1, Table 2 and
   Theorem 1.4 (a) and (c) as far as n = 8; with --more also n = 9 and the counts in Theorem 1.4 (b) and Theorem 1.5.
4. The two hypotheses of Claim.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
WRONG = ""
bad: list[str] = []
Piles = tuple[int, ...]


def report(ok: bool, text: str) -> None:
    if not ok:
        bad.append(text)
    if not WRONG:
        print(("ok   " if ok else "FAIL ") + text, flush=True)


# ---- the definitions of the file ----


def cons(*x: int, r: Piles) -> Piles:
    return tuple(sorted((*x, *r)))


def step(p: Piles) -> set[Piles]:
    """All q with Step p q: p = (s + 1) :: r and q = s :: r, or p = (s + 1) :: (s' + 1) :: r and q = s :: s' :: r. The r are found by trying
    all multisets contained in p of the right size."""
    parts = lambda k: {r for r in combinations_with_replacement(sorted(set(p)), len(p) - k)} if len(p) >= k else set()
    top = max(p, default=0)
    out = {cons(s, r=r) for r in parts(1) for s in range(top) if cons(s + 1, r=r) == p}
    if WRONG == "one pile":
        return out
    for r in parts(2):
        for s, t in combinations_with_replacement(range(top), 2):
            if WRONG == "different sizes" and s == t:
                continue
            if cons(s + 1, t + 1, r=r) == p:
                out.add(cons(s, t, r=r))
    return out


def outcomes(positions: list[Piles]) -> tuple[set[Piles], set[Piles]]:
    """The least sets Win and Lose with: Win p if some q with Step p q is in Lose; Lose p if all q with Step p q are in Win."""
    options = {p: step(p) for p in positions}
    assert all(q in options for p in positions for q in options[p])
    win: set[Piles] = set()
    lose: set[Piles] = set()
    while True:
        more_win = {p for p in positions if options[p] & lose}
        more_lose = {p for p in positions if options[p] <= win and not (WRONG == "last loses" and not options[p])}
        if WRONG == "last loses":
            more_win |= {p for p in positions if not options[p]}
        if more_win == win and more_lose == lose:
            return win, lose
        win, lose = more_win, more_lose


# ---- the sources' own words, and a quick program ----


def list_moves(p: Piles) -> set[Piles]:
    """McBee, section 2.1: Step.one lowers one entry above 0; Step.two lowers two entries above 0 at different places."""
    out = set()
    for i, a in enumerate(p):
        if a > 0:
            one = [*p[:i], a - 1, *p[i + 1 :]]
            out.add(tuple(sorted(one)))
            for j in range(i + 1, len(p)):
                if p[j] > 0:
                    out.add(tuple(sorted([*one[:j], p[j] - 1, *one[j + 1 :]])))
    return out


@cache
def lost(p: Piles) -> bool:
    """P-position, for a sorted list of positive piles."""
    return not any(lost(tuple(x for x in q if x)) for q in list_moves(p))


def lemma_3_2(p: Piles, printed: bool) -> bool:
    """Lemma 3.2: the P-positions with six piles, at least two of them of size 1, in non-decreasing order 1, 1, a, b, c, d. Two changes to the
    printed text: "1, 1, 1, x, y, y with x and y of the same parity" needs x > 1, and "1, 1, e, e, o, o, last two not equal" also holds
    with the last two equal if the two even piles are equal."""
    a, b, c, d = p[2:]
    odd = [x % 2 == 1 for x in p]
    return (
        p == (1,) * 6
        or ((a, b) == (1, 1) and not odd[4] and odd[5])
        or (a == 1 and c == d and odd[3] == odd[4] and (printed or b > 1))
        or (not odd[2] and not odd[3] and odd[4] and odd[5] and (c != d or (a == b and not printed)))
        or (a == b and odd[2] and not odd[4] and d == c + 1)
        or (not odd[2] and odd[3] and not odd[4] and not odd[5] and c != d)
        or (odd[2] and a != b and c == d and odd[3] == odd[4])
    )


def program(lines: list[Piles]) -> dict[Piles, tuple[int, bool]]:
    """The C++ program: (a_1, ..., a_n) to the number of tokens and 'P-position'."""
    with tempfile.TemporaryDirectory() as folder:
        exe = Path(folder) / "outcomes"
        subprocess.run(["g++", "-std=c++17", "-O2", "-o", str(exe), str(HERE / "token_game_outcomes.cpp")], check=True)
        text = "".join(f"{len(a)} {' '.join(map(str, a))}\n" for a in lines)
        out = subprocess.run([str(exe)], input=text, capture_output=True, text=True, check=True).stdout
    found = {}
    for line in out.splitlines():
        head, tail = line.split(" T=")
        total, kind = tail.split()
        found[tuple(map(int, head.split()[1:]))] = (int(total), kind == "P")
    return found


def piles(a: Piles) -> Piles:
    return tuple(i + 1 for i, k in enumerate(a) for _ in range(k))


# ---- checks ----


def part1(tokens: int, most: int) -> None:
    space = [p for k in range(most + 1) for p in combinations_with_replacement(range(tokens + 1), k) if sum(p) <= tokens]
    report(all(step(p) == list_moves(p) for p in space), f"Step is the source's move on all {len(space)} multisets of at most {most} piles (0 allowed) with at most {tokens} tokens")
    win, lose = outcomes(space)
    report(not win & lose and win | lose == set(space), "Win and Lose, built up from nothing: every position is of exactly one kind")
    report(all((p in lose) == lost(tuple(x for x in p if x)) for p in space), "Lose is 'P-position' of the game without empty piles; empty piles change nothing")
    report(() in lose and (0, 0) in lose and (1,) in win, "no move left: lost for the player to move (the last player to move wins)")


def part2(size: int) -> None:
    six = [(1, 1, *rest) for rest in combinations_with_replacement(range(1, size + 1), 4)]
    report(all(lost(p) == lemma_3_2(p, False) for p in six), f"Lemma 3.2 of arXiv:2605.23213v1, with two changes, on {len(six)} positions 1, 1, a, b, c, d with piles up to {size}")
    off = [p for p in six if lost(p) != lemma_3_2(p, True)]
    report(all(p[4] == p[5] and p[2] == p[3] for p in off) and (1, 1, 2, 2, 3, 3) in off, f"     as printed it differs on {len(off)} of them, all of the forms 1, 1, 1, 1, y, y and 1, 1, e, e, o, o")


def rule(found: dict[Piles, tuple[int, bool]], a: Piles) -> bool:
    total, p = found[a]
    return p == (total % 3 == 0)


def part3(more: bool) -> None:
    two = (2,) * 6
    row = [(*two, b) for b in range(2, 29)]
    table2 = {(2, 2): (6, False), (2, 5): (12, False), (*two, 3): (63, False), (0, *two[1:], 3): (61, True), (*two, 4): (70, True), (2,) * 8: (72, False), (*two, 2, 4): (88, True), (3,) * 8: (108, True)}
    found = program([*row, *table2])
    report([b for b, a in zip(range(2, 29), row, strict=True) if not rule(found, a)] == [3, 4, 6, 7, 9, 10, 12, 13, 15], "McBee, Table 1: (2, 2, 2, 2, 2, 2, b), 2 <= b <= 28, breaks the rule exactly for b = 3, 4, 6, 7, 9, 10, 12, 13, 15")
    report(all(found[a] == v for a, v in table2.items()), "McBee, Table 2: the eight positions with n <= 8")
    for n, top in (3, 12), (4, 10), (5, 8):
        box = list(product(range(2, top + 1), repeat=n))
        found = program(box)
        report([a for a in box if not rule(found, a)] == [(2, 2, 3)][: n == 3], f"McBee, Theorem 1.4 (a): n = {n}, 2 <= a_i <= {top}: no position breaks the rule" + (" but (2, 2, 3)" if n == 3 else ""))
    small = [a for a in product(range(4), repeat=4) if any(a)]
    check = program(small)
    report(all(v == (sum(piles(a)), lost(piles(a))) for a, v in check.items()), f"the C++ program agrees with the Python one on {len(small)} positions")
    if more:
        nine = {(2,) * 9: (90, False), (*(2,) * 8, 3): (99, False), (*(2,) * 8, 4): (108, False), (3,) * 9: (135, False), (1, *(3,) * 8): (133, True), (4, *(3,) * 7, 4): (145, True)}
        near = [tuple(3 + x for x in e) for e in product(range(4), repeat=9) if sum(e) <= 3]
        found = program([*nine, *near])
        report(all(found[a] == v for a, v in nine.items()), "McBee, Theorem 1.4 (c) and Table 2: the six positions with n = 9")
        report(len(near) == 220 and sum(not rule(found, a) for a in near) == 25, "McBee, Theorem 1.5: 25 of the 220 positions with n = 9, a_i >= 3 and at most 30 piles break the rule")
        box = list(product(range(2, 10), repeat=7))
        found = program(box)
        broken = [a for a in box if not rule(found, a)]
        report(len(broken) == 224 and min(min(a) for a in broken) == 2 == max(min(a) for a in broken), "McBee, Theorem 1.4 (b): 224 of the 2,097,152 positions with n = 7 and 2 <= a_i <= 9 break the rule; none of them has all a_i >= 3")


def part4() -> None:
    def meets(n: int, f: int, p: Piles) -> bool:
        """The hypotheses of Claim: every x in p is at most n; for 1 <= i <= n the count of i in p is at least f."""
        small = all(x <= n for x in p) or WRONG == "larger piles"
        return small and all(p.count(i) >= f for i in range(1, n + 1))

    ok = all(meets(n, f, p) == (max(p, default=0) <= n and min(Counter(p)[i] for i in range(1, n + 1)) >= f) for n in (1, 2, 3) for f in (0, 1, 2) for k in range(8) for p in combinations_with_replacement(range(5), k))
    report(ok, "the hypotheses of Claim pick out 'largest pile at most n and a_i >= f(n) for i = 1, ..., n'")


def main() -> int:
    global WRONG
    if "--wrong" in sys.argv:
        missed = 0
        for WRONG in ("one pile", "different sizes", "last loses", "larger piles"):
            bad.clear()
            part1(6, 4)
            if WRONG == "larger piles":
                part4()
            print(f"{'ok   noticed' if bad else 'FAIL not noticed'}: {WRONG}")
            missed += not bad
        return 1 if missed else 0
    part1(9, 6)
    part2(9)
    part3("--more" in sys.argv)
    part4()
    print("failures:", len(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
