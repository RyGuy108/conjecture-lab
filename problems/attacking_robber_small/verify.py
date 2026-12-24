"""Check the least order of a connected graph needing four cops against an attacking robber.

Run from the repo root:
    uv run python problems/attacking_robber_small/verify.py            # the recorded result
    uv run python problems/attacking_robber_small/verify.py PATH       # another input, e.g. a control

What it does, from the rules of the game (STATEMENT.md) and the lemmas of PROOF.md:
  1. solves the game exactly, with and without attacks, on the recorded graphs;
  2. for every order up to the recorded one, generates every connected graph that the guard
     lemma (PROOF.md, Lemma 2) does not already give to three cops, by the scheme of PROOF.md,
     Section 4, solves the game with three cops on each, and compares the graphs on which the
     robber wins with the recorded list, up to isomorphism.
It takes no count, hash or flag from the record. Integers only. Vertex sets are bit masks.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MAX_ORDER = 13  # larger inputs are refused, not checked
POP = [i.bit_count() for i in range(1 << MAX_ORDER)]


class Reject(Exception):
    pass


# --- graphs -----------------------------------------------------------------------------------


def parse_graph6(text: object) -> list[int]:
    """Adjacency masks of a graph6 string with 1 <= n <= MAX_ORDER; strict about length and padding."""
    if not isinstance(text, str) or not text:
        raise Reject("a graph must be a graph6 string")
    codes = [ord(ch) - 63 for ch in text]
    if any(not 0 <= c < 64 for c in codes):
        raise Reject(f"not graph6: {text!r}")
    n = codes[0]
    if not 1 <= n <= MAX_ORDER:
        raise Reject(f"order {n} is outside 1..{MAX_ORDER}")
    bits = [c >> (5 - i) & 1 for c in codes[1:] for i in range(6)]
    need = n * (n - 1) // 2
    if len(codes) - 1 != (need + 5) // 6 or any(bits[need:]):
        raise Reject(f"wrong length or padding: {text!r}")
    adj = [0] * n
    pairs = [(i, j) for j in range(1, n) for i in range(j)]
    for (i, j), bit in zip(pairs, bits):
        if bit:
            adj[i] |= 1 << j
            adj[j] |= 1 << i
    return adj


def connected(adj: list[int]) -> bool:
    seen, old = 1, 0
    while seen != old:
        old = seen
        for i, nb in enumerate(adj):
            if old >> i & 1:
                seen |= nb
    return seen == (1 << len(adj)) - 1


def isomorphic(a: list[int], b: list[int]) -> bool:
    """Exact test by backtracking over degree-preserving maps."""
    n = len(a)
    if n != len(b) or sorted(POP[x] for x in a) != sorted(POP[x] for x in b):
        return False
    image: list[int] = []

    def extend(i: int, used: int) -> bool:
        if i == n:
            return True
        for w in range(n):
            if used >> w & 1 or POP[a[i]] != POP[b[w]]:
                continue
            if all((a[i] >> j & 1) == (b[w] >> image[j] & 1) for j in range(i)):
                image.append(w)
                if extend(i + 1, used | 1 << w):
                    return True
                image.pop()
        return False

    return extend(0, 0)


# --- the game ---------------------------------------------------------------------------------


def winning_positions(
    adj: list[int], k: int, attack: bool
) -> dict[tuple[int, ...], int]:
    """For every sorted tuple of k cops' vertices, cops to move: the set of robber vertices from which
    the cops can force a capture. By backward induction.

    A position is a multiset of j <= k cops and the robber's vertex, cops to move. win[cops] is
    the set of robber vertices from which the cops can force a capture. After the cops move to
    `cops`, the robber on r is caught at once if r is in `cops`; otherwise he stays or moves to a
    neighbour x. If cops stand on x (possible only by moving there) and attacks are on, one of
    them is removed and the game goes on with the rest; if attacks are off he has moved onto a cop.
    A robber who shares a vertex with a cop when the cops are to move is caught (that cop stays).
    """
    n = len(adj)
    closed = [adj[i] | 1 << i for i in range(n)]
    steps = [[y for y in range(n) if closed[x] >> y & 1] for x in range(n)]
    win: dict[tuple[int, ...], int] = {(): 0}
    for j in range(1, k + 1) if attack else (k,):
        states = list(combinations_with_replacement(range(n), j))
        occupied: dict[tuple[int, ...], int] = {}
        moves: dict[tuple[int, ...], list[tuple[int, ...]]] = {}
        after_attack: dict[tuple[int, ...], int] = {}
        now: dict[tuple[int, ...], int] = {}
        for s in states:
            occ = reach = lost = 0
            for x in s:
                occ |= 1 << x
                reach |= closed[x]
            for x in set(s):
                if not attack:
                    lost |= 1 << x
                    continue
                rest = list(s)
                rest.remove(x)
                if win[tuple(rest)] >> x & 1:
                    lost |= 1 << x
            occupied[s], now[s], after_attack[s] = occ, reach, lost
            moves[s] = sorted(
                {tuple(sorted(t)) for t in product(*(steps[x] for x in s))}
            )
        while True:
            # good[s]: robber vertices r such that the cops, just moved to s, win with the robber to move
            good = {}
            for s in states:
                doomed = (now[s] & ~occupied[s]) | after_attack[s]
                mask = occupied[s]
                for r in range(n):
                    if not closed[r] & ~doomed:
                        mask |= 1 << r
                good[s] = mask
            changed = False
            for s in states:
                mask = now[s]
                for t in moves[s]:
                    mask |= good[t]
                if mask != now[s]:
                    now[s] = mask
                    changed = True
            if not changed:
                break
        win.update(now)
    return {s: mask for s, mask in win.items() if len(s) == k}


def cops_win(adj: list[int], k: int, attack: bool) -> bool:
    """Whether k cops have a starting position from which they catch a robber placed on any vertex."""
    return any(
        mask == (1 << len(adj)) - 1
        for mask in winning_positions(adj, k, attack).values()
    )


def number_of_cops(adj: list[int], attack: bool) -> int:
    k = 1
    while not cops_win(adj, k, attack):
        k += 1
    return k


# --- generation (PROOF.md, Section 4) -----------------------------------------------------------


def relabelled_form(
    adj: tuple[int, ...], high: list[bool]
) -> tuple[tuple[bool, int], ...]:
    """The marked graph under one relabelling. Equal forms mean isomorphic marked graphs; isomorphic
    graphs may get different forms, which only costs time."""
    n = len(adj)

    def rank(keys: list) -> list[int]:
        place = {key: i for i, key in enumerate(sorted(set(keys)))}
        return [place[key] for key in keys]

    colour = rank([(high[i], POP[adj[i]]) for i in range(n)])
    while True:
        while True:
            finer = rank(
                [
                    (
                        colour[i],
                        tuple(sorted(colour[j] for j in range(n) if adj[i] >> j & 1)),
                    )
                    for i in range(n)
                ]
            )
            if len(set(finer)) == len(set(colour)):
                break
            colour = finer
        if len(set(colour)) == n:
            break
        first = next(i for i in range(n) if colour.count(colour[i]) > 1)
        colour = rank([2 * c - (i == first) for i, c in enumerate(colour)])
    at = [0] * n
    for i in range(n):
        at[colour[i]] = i
    return tuple(
        (high[at[p]], sum(1 << q for q in range(n) if adj[at[p]] >> at[q] & 1))
        for p in range(n)
    )


def marked_graphs(r: int, low: int, top: int) -> list[tuple[int, ...]]:
    """Graphs on r vertices, the first `low` of degree <= 2 and the others of degree <= top: at least
    one for each isomorphism class of graphs with the vertices marked low or high."""
    current: list[tuple[int, ...]] = [()]
    for v in range(r):
        high = [i >= low for i in range(v + 1)]
        limit = [top if h else 2 for h in high]
        seen = set()
        following = []
        for g in current:
            free = [i for i in range(v) if POP[g[i]] < limit[i]]
            for size in range(min(len(free), limit[v]) + 1):
                for chosen in combinations(free, size):
                    h = list(g)
                    for i in chosen:
                        h[i] |= 1 << v
                    h.append(sum(1 << i for i in chosen))
                    form = relabelled_form(tuple(h), high)
                    if form not in seen:
                        seen.add(form)
                        following.append(tuple(h))
        current = following
    return current


def guard_lemma_triples(adj: list[int]) -> Iterator[tuple[int, int, int]]:
    """The sets D of Lemma 2 with k = 3: three vertices that leave undominated only components that
    consist of vertices of degree <= 2, or of one vertex whose neighbours are all dominated by two of the three."""
    n = len(adj)
    closed = [adj[i] | 1 << i for i in range(n)]
    full = (1 << n) - 1
    high = sum(1 << i for i in range(n) if POP[adj[i]] >= 3)
    for x, y, z in combinations(range(n), 3):
        a, b, c = closed[x], closed[y], closed[z]
        undominated = full & ~(a | b | c)
        todo = undominated & high
        for u in range(n):
            if todo >> u & 1:
                nb = adj[u]
                if nb & undominated or (
                    nb & ~(a | b) and nb & ~(a | c) and nb & ~(b | c)
                ):
                    break
        else:
            yield x, y, z


def guard_lemma_applies(adj: list[int]) -> bool:
    return any(True for _ in guard_lemma_triples(adj))


def survivors(n: int) -> list[list[int]]:
    """Connected graphs of order n to which the guard lemma with k = 3 does not apply: at least one
    from each isomorphism class."""
    found: list[list[int]] = []
    for top in range(
        3, n
    ):  # top is the maximum degree, at vertex 0; its neighbours are 1..top
        r = n - 1 - top
        for low_r in range(r + 1):
            high_r = ((1 << r) - 1) & ~((1 << low_r) - 1)
            for rest in marked_graphs(r, low_r, top):
                extend_rest(n, top, r, low_r, high_r, rest, found)
    return found


def extend_rest(
    n: int,
    top: int,
    r: int,
    low_r: int,
    high_r: int,
    rest: tuple[int, ...],
    found: list,
) -> None:
    everything = (1 << r) - 1
    known: dict[tuple[int, int], bool] = {}

    def cops_have(p: int, q: int) -> bool:
        """Lemma 4: vertex 0 and two vertices dominating p and q in the rest satisfy Lemma 2."""
        if (p, q) not in known:
            undominated = everything & ~(p | q)
            answer = True
            for u in range(r):
                if (undominated & high_r) >> u & 1:
                    nb = rest[u]
                    if nb & undominated or (nb & ~p and nb & ~q):
                        answer = False
                        break
            known[p, q] = known[q, p] = answer
        return known[p, q]

    balls = [rest[i] | 1 << i for i in range(r)]
    if r == 0 or any(cops_have(p, q) for p in balls for q in balls):
        return
    missing = [max(0, 3 - POP[rest[i]]) if i >= low_r else 0 for i in range(r)]
    room = [(top if i >= low_r else 2) - POP[rest[i]] for i in range(r)]
    masks = [
        m
        for m in range(1 << r)
        if POP[m] <= top - 1
        and not cops_have(m, m)
        and not any(cops_have(m, p) for p in balls)
    ]
    single = [m for m in masks if POP[m] <= 1]
    chosen: list[int] = []

    def choose(low_a: int, start: int, missing: list[int], room: list[int]) -> None:
        at = len(chosen)
        if at == top:
            inner_edges(n, top, r, low_a, high_r, rest, chosen, found)
            return
        pool = single if at < low_a else masks
        for t in range(0 if at == low_a else start, len(pool)):
            m = pool[t]
            if any(cops_have(m, q) for q in chosen):
                continue
            left = [c - (m >> i & 1) for i, c in enumerate(room)]
            still = [c - (m >> i & 1) for i, c in enumerate(missing)]
            if min(left) < 0 or max(still) > top - at - 1:
                continue
            chosen.append(m)
            choose(low_a, t, still, left)
            chosen.pop()

    for low_a in range(
        top + 1
    ):  # neighbours 1..low_a of vertex 0 have degree <= 2, the others >= 3
        choose(low_a, 0, missing, room)


def inner_edges(
    n: int,
    top: int,
    r: int,
    low_a: int,
    high_r: int,
    rest: tuple[int, ...],
    chosen: list[int],
    found: list,
) -> None:
    """Add the edges among the neighbours of vertex 0 in every way."""
    closed = [(1 << (top + 1)) - 1]
    closed += [1 | 1 << (a + 1) | chosen[a] << (top + 1) for a in range(top)]
    for i in range(r):
        closed.append(
            (rest[i] | 1 << i) << (top + 1)
            | sum(2 << a for a in range(top) if chosen[a] >> i & 1)
        )
    high = 1 | high_r << (top + 1) | sum(2 << a for a in range(low_a, top))

    def dominated_with(x: int) -> bool:
        need = high & ~closed[x]
        return any(
            not need & ~(closed[y] | closed[z]) for y in range(n) for z in range(y, n)
        )

    if any(
        dominated_with(x) for x in range(n)
    ):  # Lemma 3; stays true when edges are added
        return
    pairs = list(combinations(range(1, top + 1), 2))

    def rec(at: int) -> None:
        if at == len(pairs):
            for a in range(1, top + 1):
                degree = POP[closed[a]] - 1
                if degree > 2 if a <= low_a else not 3 <= degree <= top:
                    return
            adj = [closed[i] & ~(1 << i) for i in range(n)]
            if connected(adj) and not guard_lemma_applies(adj):
                found.append(adj)
            return
        rec(at + 1)
        i, j = pairs[at]
        closed[i] |= 1 << j
        closed[j] |= 1 << i
        if not dominated_with(i) and not dominated_with(j):
            rec(at + 1)
        closed[i] &= ~(1 << j)
        closed[j] &= ~(1 << i)

    rec(0)


def robber_beats_three(n: int) -> list[list[int]]:
    """All connected graphs of order n on which three cops lose, one from each isomorphism class."""
    classes: list[list[int]] = []
    for adj in survivors(n):
        if not any(isomorphic(adj, other) for other in classes):
            classes.append(adj)
    return [adj for adj in classes if not cops_win(adj, 3, True)]


# --- the record -------------------------------------------------------------------------------


def integer(value: object, name: str) -> int:
    if type(value) is not int:
        raise Reject(f"{name} must be an integer")
    return value


def section(data: dict, name: str, keys: set[str]) -> dict:
    part = data.get(name)
    if not isinstance(part, dict) or set(part) != keys:
        raise Reject(f"{name} must have exactly the keys {sorted(keys)}")
    return part


def check(data: object) -> list[str]:
    if not isinstance(data, dict) or set(data) != {"needs_four", "gap_two"}:
        raise Reject("the record must have exactly the keys needs_four and gap_two")
    four = section(data, "needs_four", {"k", "order", "graphs", "uniqueness"})
    gap = section(data, "gap_two", {"k", "order", "graph"})

    order = integer(four["order"], "needs_four.order")
    if integer(four["k"], "needs_four.k") != 4:
        raise Reject("this script checks k = 4 only")
    if not isinstance(four["graphs"], list) or not four["graphs"]:
        raise Reject("needs_four.graphs must be a non-empty list")
    graphs = [parse_graph6(g) for g in four["graphs"]]
    for name, adj in zip(four["graphs"], graphs):
        if len(adj) != order:
            raise Reject(f"{name} has order {len(adj)}, not {order}")
        if not connected(adj):
            raise Reject(f"{name} is not connected")
        if number_of_cops(adj, True) != 4:
            raise Reject(f"{name} does not have cc = 4")
    if any(isomorphic(a, b) for a, b in combinations(graphs, 2)):
        raise Reject("two recorded graphs are isomorphic")
    unique = f"{four['graphs'][0]} is, up to isomorphism, the only connected graph of order {order} with cc >= 4"
    if len(graphs) != 1 or four["uniqueness"] != unique:
        raise Reject("the uniqueness statement does not fit the recorded list")

    # A gap cc - c >= 2 needs cc >= 4: cc <= 3 would leave c = 1, and then cc <= 2c = 2.
    gap_order = integer(gap["order"], "gap_two.order")
    if integer(gap["k"], "gap_two.k") != 2:
        raise Reject("this script checks the gap k = 2 only")
    wide = parse_graph6(gap["graph"])
    if len(wide) != gap_order or not connected(wide):
        raise Reject("the gap graph is disconnected or has another order")
    if number_of_cops(wide, True) - number_of_cops(wide, False) < 2:
        raise Reject("the gap graph has cc - c < 2")
    if gap_order - 1 > order:
        raise Reject("orders between the two values are not searched")
    if gap_order <= order and any(
        number_of_cops(a, True) - number_of_cops(a, False) >= 2 for a in graphs
    ):
        raise Reject("the gap graph is not of least order")

    for n in range(1, order + 1):
        losing = robber_beats_three(n)
        expected = graphs if n == order else []
        if len(losing) != len(expected) or not all(
            any(isomorphic(a, b) for b in expected) for a in losing
        ):
            raise Reject(
                f"order {n}: the search finds {len(losing)} graphs with cc >= 4, not the recorded ones"
            )
        if n < order or gap_order > order:
            for adj in losing:
                if number_of_cops(adj, True) - number_of_cops(adj, False) >= 2:
                    raise Reject(f"a graph of order {n} already has cc - c >= 2")
    return [f"n_cc(4) = {order}", unique, f"n_gap(2) = {gap_order}"]


def no_double(pairs: list[tuple[str, object]]) -> dict[str, object]:
    if len(dict(pairs)) != len(pairs):
        raise Reject("a key is given twice")
    return dict(pairs)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        text = path.read_text(encoding="utf-8")
        claims = check(json.loads(text, object_pairs_hook=no_double))
    except (OSError, ValueError, Reject) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for claim in claims:
        print(f"CLAIM: {claim}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
