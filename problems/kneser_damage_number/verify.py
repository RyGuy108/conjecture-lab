"""Re-check result.json for kneser_damage_number from the definition of the game.

    uv run python problems/kneser_damage_number/verify.py [PATH]            # a few seconds

KG(n, k): the vertices are the k-subsets of n points, adjacent if they are disjoint. The cop picks a vertex, then the
robber. In each round the cop moves to a neighbour or stays, then the robber does; the cop catches the robber by moving
onto its vertex. A vertex is damaged if the robber is on it after a robber move (or at the start) and is not caught by
the cop's next move. dmg(KG(n, k)) is the number of damaged vertices when both play as well as they can.

What is recomputed, for n = 5..k2_to with k = 2 and n = 7..k3_to with k = 3:
  lower  Once the damage has reached its final value, the vertices the robber can still visit are damaged already. So
         they form a nonempty family D such that for each R in D there is a vertex C other than R (the cop's place) with
         every neighbour of R in D, unless it is C or a neighbour of C. All such families with fewer members than
         claimed are ruled out by a search that starts from one vertex (all vertices are alike) and branches on C.
  upper  for (5, 2), the game is solved by going through all damaged sets. Otherwise the cop's strategy is played
         against every robber move: with X = R - C and Y = C - R, after the robber's move to R' and the cop's answer the
         new pair lies inside (Y, X), and neither part is empty. So there are points p, q with exactly one of them in
         every vertex the robber visits without being caught, and the claimed value is the number of such vertices.
The entries under `off_ci` are only tested for their form.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
CLAIMS = (
    "dmg(KG(5,2)) = 5 and dmg(KG(n,2)) = 2(n-2) for every n from 6 to {k2_to}",
    "dmg(KG(n,3)) = (n-2)(n-3), that is {k3_values}, for every n from 7 to {k3_to}",
)


class Bad(Exception):
    pass


def need(ok: bool, message: str) -> None:
    if not ok:
        raise Bad(message)


def subsets(n: int, k: int) -> list[int]:
    return [sum(1 << x for x in s) for s in combinations(range(n), k)]


def smallest_closed_family(n: int, k: int, limit: int) -> int:
    """The least size of a closed family (see above), or `limit` if there is none below it."""
    vertices = subsets(n, k)
    index = {v: j for j, v in enumerate(vertices)}
    options: list[list[int]] = []
    for robber in vertices:
        neighbours = [f for f in vertices if not f & robber]
        forced = {sum(1 << index[f] for f in neighbours if f & cop and f != cop) for cop in vertices if cop != robber}
        options.append([a for a in forced if not any(b != a and a & b == b for b in forced)])
    best = limit
    seen = set()

    def grow(family: int, done: int) -> None:
        nonlocal best
        if family.bit_count() >= best or family in seen:
            return
        seen.add(family)
        choice: list[int] | None = None
        todo = family & ~done
        while todo:
            j = (todo & -todo).bit_length() - 1
            todo &= todo - 1
            larger = [family | forced for forced in options[j]]
            if family in larger:
                done |= 1 << j
                continue
            larger = [f for f in larger if f.bit_count() < best]
            if choice is None or len(larger) < len(choice):
                choice = larger
        if choice is None:
            best = family.bit_count()
            return
        for f in sorted(choice, key=int.bit_count):
            grow(f, done)

    grow(1, 0)
    return best


def strategy_bound(n: int, k: int) -> int:
    """Play the cop's strategy from every state; return the number of vertices with exactly one of two points."""
    vertices = subsets(n, k)
    for cop in vertices:
        for robber in vertices:
            if robber == cop or not robber & cop:
                continue  # caught by the next move, or a state that does not occur before the robber moves
            x, y = robber & ~cop, cop & ~robber
            for new in vertices:
                if new & robber or not new & cop:
                    continue  # not a move, or a move next to the cop, who catches the robber
                hit = new & cop
                rest, points = x, []
                while rest and len(points) < hit.bit_count():
                    points.append(rest & -rest)
                    rest &= rest - 1
                answer = (new & ~hit) | sum(points)
                need(answer.bit_count() == k and not answer & cop, "the cop's answer is not a move")
                x2, y2 = new & ~answer, answer & ~new
                need(x2 != 0 and y2 != 0 and not x2 & ~y and not y2 & ~x, "the differences are not nested")
                need(bool(answer & new), "the robber is next to the cop after the cop's answer")
    return sum((v & 1) != (v >> 1 & 1) for v in vertices)


def solve_game(n: int, k: int) -> int:
    """The damage number by going through all damaged sets, largest first (small graphs only)."""
    vertices = subsets(n, k)
    size = len(vertices)
    near = [[j for j, w in enumerate(vertices) if w == v or not w & v] for v in vertices]
    value: dict[tuple[int, int, int], int] = {}  # damaged set, cop, robber; the robber is to move
    for damaged in sorted(range(1, 1 << size), key=int.bit_count, reverse=True):
        inside = [r for r in range(size) if damaged >> r & 1]
        states = [(c, r) for r in inside for c in range(size) if c != r]
        for c, r in states:
            value[damaged, c, r] = damaged.bit_count()
        changed = True
        while changed:
            changed = False
            for c, r in states:
                for new in near[r]:
                    if new not in near[c]:
                        after = min(value[damaged | 1 << new, c2, new] for c2 in near[c])
                        if after > value[damaged, c, r]:
                            value[damaged, c, r], changed = after, True
    return max(min(value[1 << r, c, r] for c in near[0]) for r in range(size) if r not in near[0])


def check(record: object) -> list[str]:
    need(isinstance(record, dict) and set(record) == {"k2_to", "k3_to", "values", "off_ci"}, "wrong keys")
    assert isinstance(record, dict)
    k2_to, k3_to, values, off_ci = record["k2_to"], record["k3_to"], record["values"], record["off_ci"]
    need(type(k2_to) is int and 6 <= k2_to <= 14 and type(k3_to) is int and 7 <= k3_to <= 11, "ranges")
    wanted = [(n, 2) for n in range(5, k2_to + 1)] + [(n, 3) for n in range(7, k3_to + 1)]
    for rows in (values, off_ci):
        need(isinstance(rows, list), "a list of rows is needed")
        for row in rows:
            need(isinstance(row, list) and len(row) == 3 and all(type(x) is int for x in row), "a row is [n, k, value]")
    need([(n, k) for n, k, _ in values] == wanted, "the rows do not match the ranges")
    need(all(k >= 4 and n > 2 * k for n, k, _ in off_ci), "off-CI rows are for k >= 4")
    for n, k, claimed in values:
        upper = solve_game(n, k) if (n, k) == (5, 2) else strategy_bound(n, k)
        need(claimed == upper, f"({n}, {k}): the cop can keep the damage at {upper}, the record says {claimed}")
        need(smallest_closed_family(n, k, claimed) == claimed, f"({n}, {k}): a closed family with fewer than {claimed} vertices")
        need(claimed == {2: 2 * (n - 2), 3: (n - 2) * (n - 3)}[k] - ((n, k) == (5, 2)), "the value does not fit the claim")
    k3_values = ", ".join(str(v) for _, k, v in values if k == 3)
    return [text.format(k2_to=k2_to, k3_to=k3_to, k3_values=k3_values) for text in CLAIMS]


def main(argv: list[str]) -> int:
    path = Path(argv[0]) if argv else RECORDED
    try:
        claims = check(json.loads(path.read_text()))
    except (Bad, ValueError, OSError) as error:
        print(f"REJECTED: {error}")
        return 1
    for claim in claims:
        print(f"CLAIM: {claim}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
