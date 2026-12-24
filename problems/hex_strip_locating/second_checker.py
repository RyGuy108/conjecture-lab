"""A second program for the lower bound for all k, by another author than verify_all_k.py.

Run from the repo root:
    uv run python problems/hex_strip_locating/second_checker.py            # Lemma 12, about 1 s
    uv run python problems/hex_strip_locating/second_checker.py --exact 20 # and Lemma 13 without the certificate, k <= 20

Written by a second agent of the same model family while it checked this record, from the text of
PROOF.md, sections 3 and 5, without reading verify_all_k.py; tidied up for this folder. This is a
cross-check, not a claim: `conjecture-lab check` runs verify_all_k.py only.

1. Lemma 12 for certificate.json, by shortest paths. The label rules are generated from what S does
   around a vertex, not from the list in PROOF.md, and defects are not cut off at 2.
2. --exact K: Lemma 13 for each k <= K not divisible by 3, without the certificate. For the
   rows 0..i of the trapezoid the exact least number of defects (values above 2 count as 2), as a function of the word of labels
   below row i, is a finite automaton; it is computed row after row and minimised. Also: the
   certificate never exceeds the exact value, and a trapezoid one A narrower can have fewer than 2 defects.
"""

from __future__ import annotations

import heapq
import json
import sys
from itertools import product
from pathlib import Path

CERTIFICATE = Path(__file__).with_name("certificate.json")
FLIP = {0: 0, 1: 1, 2: 4, 3: 5, 4: 2, 5: 3}
CAP = 2


def sites(degree: int) -> dict[tuple[int, ...], int]:
    """Possible labels of the edges of a vertex, seen from it -> its defects."""
    out = {}
    # in S: each neighbour is in S (label 0), private (2), or outside S and not private (3)
    for seen in product((0, 2, 3), repeat=degree):
        if seen.count(2) <= 1:
            out[seen] = (1 - seen.count(2)) + (3 - degree) + seen.count(0)
    # outside S: each neighbour is in S or not, and at least one is
    for inside in product((False, True), repeat=degree):
        number = sum(inside)
        if number:
            label = 4 if number == 1 else 5
            out[tuple(label if b else 1 for b in inside)] = int(number == 3)
    return out


TWO, THREE = sites(2), sites(3)  # labels in the order left, right, vertical


# 1. Lemma 12 for the certificate -------------------------------------------------------------


def slack(up: dict | None, down: dict | None, tops: int | None = None) -> int:
    """Least value of up(upper word) + defects - down(lower word) over all possible rows (down = None: - 2).

    A node is (label of the last horizontal edge, state of up, state of down, number of A's); by
    monotonicity only its least cost matters."""
    done = set()
    heap = [(0, label, 0, 0, 0) for label in range(6)]
    least = None
    while heap:
        cost, left, p, q, number = heapq.heappop(heap)
        if (left, p, q, number) in done:
            continue
        done.add((left, p, q, number))
        for seen, extra in (THREE if up else TWO).items():  # a site B
            if seen[0] != FLIP[left]:
                continue
            p2 = up["next"][p][FLIP[seen[2]]] if up else 0
            if number and tops in (None, number):  # it may be the right side site
                have = cost + (up["output"][p2] if up else 0)
                gap = have - (down["output"][q] if down else 2)
                least = gap if least is None else min(least, gap)
            if number == tops:
                continue
            here = cost + (extra if number else 0)
            for below, more in (THREE if down else TWO).items():  # a site A
                if below[0] == FLIP[seen[1]]:
                    q2 = down["next"][q][below[2]] if down else 0
                    count = 1 if tops is None else number + 1
                    heapq.heappush(heap, (here + more, below[1], p2, q2, count))
    assert least is not None
    return least


def lemma_12(automata: list[dict]) -> dict[str, int]:
    """The slack in each of the inequalities (a) to (e); they hold if none is negative."""
    v = automata
    out = {"a": slack(None, v[1])}
    for j in range(3):
        out[f"b{j}"] = slack(v[j], v[(j + 1) % 3])
    out["c"] = slack(None, None, 3)
    out["d"] = slack(v[1], None, 2)
    out["e"] = slack(v[0], None, 3)
    return out


# 2. The exact automata -----------------------------------------------------------------------

Automaton = tuple[
    list[int], list[list[int]]
]  # outputs, transitions; the start is state 0


def next_row(up: Automaton | None) -> Automaton:
    """From the automaton for the rows above, the one for these rows and one more, by a subset construction."""
    site_b = THREE if up else TWO

    def pass_b(costs: dict, first: bool) -> dict:
        out: dict = {}
        for (left, p), cost in costs.items():
            for seen, extra in site_b.items():
                if seen[0] == FLIP[left]:
                    p2 = up[1][p][FLIP[seen[2]]] if up else 0
                    new = cost + (0 if first else extra)
                    if new < out.get((seen[1], p2), CAP):
                        out[seen[1], p2] = new
        return out

    def value(costs: dict) -> int:
        """The B now read is the right side site."""
        best = CAP
        for (left, p), cost in costs.items():
            for seen in site_b:
                if seen[0] == FLIP[left]:
                    p2 = up[1][p][FLIP[seen[2]]] if up else 0
                    best = min(best, cost + (up[0][p2] if up else 0))
        return best

    start = (True, tuple(((label, 0), 0) for label in range(6)))
    index, order, outputs, moves = {start: 0}, [start], [], []
    for first, frozen in order:  # grows while it is read
        costs = dict(frozen)
        outputs.append(0 if first else value(costs))
        middle = pass_b(costs, first)
        row = []
        for letter in range(6):
            new: dict = {}
            for (left, p), cost in middle.items():
                for seen, extra in THREE.items():
                    if seen[0] != FLIP[left] or seen[2] != letter:
                        continue
                    if cost + extra < new.get((seen[1], p), CAP):
                        new[seen[1], p] = cost + extra
            state = (False, tuple(sorted(new.items())))
            if state not in index:
                index[state] = len(order)
                order.append(state)
            row.append(index[state])
        moves.append(row)
    return minimise((outputs, moves))


def minimise(automaton: Automaton) -> Automaton:
    outputs, moves = automaton
    block, count = list(outputs), len(set(outputs))
    while True:
        names: dict = {}
        block = [
            names.setdefault((block[s], *(block[t] for t in moves[s])), len(names))
            for s in range(len(outputs))
        ]
        if len(names) == count:
            break
        count = len(names)
    member = {b: s for s, b in reversed(list(enumerate(block)))}
    place, queue = {block[0]: 0}, [block[0]]
    for b in queue:
        for t in moves[member[b]]:
            if block[t] not in place:
                place[block[t]] = len(queue)
                queue.append(block[t])
    return (
        [outputs[member[b]] for b in queue],
        [[place[block[t]] for t in moves[member[b]]] for b in queue],
    )


def last_row(up: Automaton | None, tops: int) -> int:
    """Least defects (at most 2 counted) of the whole trapezoid whose last row has `tops` A's."""
    above = None if up is None else {"output": up[0], "next": up[1]}
    return min(CAP, 2 + slack(above, None, tops))


def not_above(certificate: dict, exact: Automaton) -> bool:
    """certificate(w) <= exact(w) for every nonempty word w."""
    seen, stack = {(0, 0)}, [(0, 0)]
    while stack:
        a, b = stack.pop()
        for letter in range(6):
            pair = (certificate["next"][a][letter], exact[1][b][letter])
            if certificate["output"][pair[0]] > exact[0][pair[1]]:
                return False
            if pair not in seen:
                seen.add(pair)
                stack.append(pair)
    return True


def lemma_13(upto: int, automata: list[dict]) -> list[tuple[int, int, int]]:
    """(k, least defects of the trapezoid, the same one A narrower) for k <= upto, 3 not dividing k."""
    out = [(1, last_row(None, 3), last_row(None, 2))]
    exact = None
    for i in range(upto - 1):  # exact: rows 0..i; the last row is row i + 1
        exact = next_row(exact)
        if not not_above(automata[(i + 1) % 3], exact):
            raise SystemExit(f"the certificate exceeds the exact value for rows 0..{i}")
        k = i + 2
        if k % 3:
            tops = 3 if k % 3 == 1 else 2
            out.append((k, last_row(exact, tops), last_row(exact, tops - 1)))
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    automata = json.loads(CERTIFICATE.read_text(encoding="utf-8"))["automata"]
    found = lemma_12(automata)
    print("Lemma 12, slack in (a) to (e):", found)
    good = min(found.values()) >= 0
    if args[:1] == ["--exact"]:
        for k, least, narrower in lemma_13(int(args[1]), automata):
            print(f"k = {k}: least defects {least} (one A narrower: {narrower})")
            good = good and least == 2 and narrower < 2
    print("all hold" if good else "FAILED")
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main())
