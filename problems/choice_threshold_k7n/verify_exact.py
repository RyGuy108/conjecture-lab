"""Exact lower bound for a choosability threshold: t_3(4) >= 91, that is, K_{7,90} is 4-choosable.

Run from the repo root:
    uv run python problems/choice_threshold_k7n/verify_exact.py         # classes.json.gz, 1 to 2 minutes
    uv run python problems/choice_threshold_k7n/verify_exact.py PATH    # another input (.json or .json.gz)

Input: {"k": 3, "l": 4, "lower_bound": 91, "classes": [...]}; also k = 2, l = 3 as a small control. t_k(l) is
the least n such that K_{l+k,n} is not l-choosable. Write m = l + k for the number of small-side vertices.

REDUCTION. Let A_1..A_m be the l-lists on the small side. If the small side is coloured with the set H
of colours, a large-side vertex is stuck exactly when its list lies in H. Every set H that occurs contains an
inclusion-minimal hitting set (MHS) of A_1..A_m, and every MHS occurs. So there is no proper colouring
exactly when every MHS contains some large-side list. If some MHS has fewer than l colours that is impossible
(call the family inadmissible); else n >= cov, the least number of l-sets such that every MHS contains
one. Up to names of colours the family is given by the number of colours that lie in exactly the lists S, for
each set S of lists. A class in the input is a string of two hex digits per colour that lies in two
or more lists: the bit mask of these lists. Colours in one list fill each list up to l. Equal lists are allowed.

BOUND A. cov >= the sum over all MHS T of l^(l - |T|). Proof: fix an l-set C. For an MHS T that contains C start from C and,
while some list is missed, take the first missed list and add an element of T in it (at most l choices). T is minimal,
so the walk ends with all of T, after |T| - l steps. Hence the T containing C are different leaves, at depth
|T| - l, of a tree with at most l branches at each node, and none lies above another; by Kraft's inequality
their weights l^(l - |T|) add up to at most 1. So each l-set covers total weight at most 1.
BOUND B. cov >= F + the sum over the MHS T with |T| > l of min 1/deg(C), over the l-sets C in T. Here F is the number of MHS of
size l, each of which must itself be one of the l-sets and lies in no other MHS, and deg(C) is the number of MHS of size > l
that contain C. Again the weights of the T that contain one C add up to at most 1.

COMPLETENESS OF THE LIST. (i) Each class is admissible: checked over all sets of l - 1 colours. (ii) The classes
have different canonical forms, so no two are isomorphic. (iii) The sum of m!/|Aut| over the classes equals the
number of labelled admissible families, which count_labelled() finds without any isomorphism argument. So
every admissible family is isomorphic to one in the list.

UNIQUENESS. If exactly one class has a bound of lower_bound or less, its 108 MHS of size > l are
covered at most 4 at a time and exactly 27 l-sets reach 4 (numbers for t_3(4)): then an optimal large side consists
of the F forced sets and exactly these 27, and the script checks that they do block every colouring.

Exit 0 only if everything holds. Integers only, no solver.
"""

from __future__ import annotations

import gzip
import json
import sys
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product
from math import factorial, lcm
from pathlib import Path

RECORDED = Path(__file__).with_name("classes.json.gz")
SIZES = {(3, 4), (2, 3)}  # (k, l); count_labelled treats only these


class Reject(Exception):
    """The input does not prove its claim."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Reject(message)


def size(mask: int) -> int:
    return mask.bit_count()


def members(mask: int) -> list[int]:
    return [v for v in range(8) if mask >> v & 1]


def count_labelled(m: int, l: int) -> int:
    """The number of labelled admissible families: vectors (number of colours in exactly the lists S),
    |S| >= 2, with at most l colours in each list, such that no l - 1 colours, one-list
    colours included, meet all m lists. Colours in three or more lists are enumerated; those in two lists are the
    edges of a multigraph, counted by removing one vertex at a time."""

    def ok(masks: list[int]) -> bool:
        def rec(i: int, left: int, covered: int) -> bool:
            if m - size(covered) <= left:  # one-list colours finish the job
                return False
            return left == 0 or all(rec(j + 1, left - 1, covered | masks[j]) for j in range(i, len(masks)))

        return rec(0, l - 1, 0)

    big = [s for s in range(1 << m) if size(s) >= 3 and ok([s])]
    pairs = [s for s in range(1 << m) if size(s) == 2]
    edge_bit = {s: 1 << i for i, s in enumerate(pairs)}

    def edge(a: int, b: int) -> int:
        return edge_bit[1 << a | 1 << b]

    @lru_cache(None)
    def multigraphs(edges: int, room: tuple[int, ...]) -> int:
        """Multigraphs on len(room) vertices with edges from the set and degrees at most room."""
        v = len(room) - 1
        if v <= 0:
            return 1
        neighbours = [u for u in range(v) if edges & edge(u, v)]
        rest = edges
        for u in range(v):
            rest &= ~edge(u, v)
        now = list(room[:v])

        def go(i: int, left: int) -> int:
            if i == len(neighbours):
                return graphs(rest, tuple(now))
            u = neighbours[i]
            keep, total = now[u], 0
            for x in range(min(left, keep) + 1):
                now[u] = keep - x
                total += go(i + 1, left - x)
            now[u] = keep
            return total

        return go(0, room[v])

    def graphs(edges: int, room: tuple[int, ...]) -> int:
        if all(edges & edge(a, b) for a, b in combinations(range(len(room)), 2)):
            room = tuple(sorted(room))  # complete graph: the order of the vertices does not matter
        return multigraphs(edges, room)

    def avoiding(edges: int, bad: list[tuple[int, int]], room: tuple[int, ...]) -> int:
        """The same, with no pair of edges in `bad` both present."""
        for i, (e, f) in enumerate(bad):
            if edges & e and edges & f:  # (e absent) + (f absent) - (both absent)
                t = bad[i + 1:]
                return (avoiding(edges & ~e, t, room) + avoiding(edges & ~f, t, room)
                        - avoiding(edges & ~e & ~f, t, room))
        return graphs(edges, room)

    @lru_cache(None)
    def edge_part(chosen: tuple[int, ...], room: tuple[int, ...]) -> int:
        good = [e for e in pairs if ok([*chosen, e])]
        # with l <= 4 a forbidden set of l - 1 = 3 colours that holds three pairs meets at most 6 < 7 lists
        bad = [(edge_bit[e], edge_bit[f]) for e, f in combinations(good, 2) if not ok([*chosen, e, f])]
        return avoiding(sum(edge_bit[e] for e in good), bad, room)

    def named(chosen: tuple[int, ...], room: tuple[int, ...]) -> int:
        """edge_part after renaming the lists; any renaming keeps the value, a good one saves work."""
        key = [room[v] * 10**6 for v in range(m)]
        for s in chosen:
            weight = sum((room[u] + 3) ** 3 for u in members(s)) * size(s)
            for u in members(s):
                key[u] += weight
        order = sorted(range(m), key=key.__getitem__)
        new = [0] * m
        for i, v in enumerate(order):
            new[v] = 1 << i
        return edge_part(tuple(sorted(sum(new[v] for v in members(s)) for s in chosen)), tuple(room[v] for v in order))

    @lru_cache(None)
    def ok_chosen(chosen: tuple[int, ...]) -> bool:
        return ok(list(chosen))

    def rec(i: int, chosen: tuple[int, ...], room: tuple[int, ...]) -> int:
        total = named(chosen, room)
        for j in range(i, len(big)):
            s = big[j]
            left = tuple(room[v] - (s >> v & 1) for v in range(m))
            if min(left) < 0:
                continue
            if chosen and chosen[-1] == s:
                total += rec(j, chosen, left)
            elif ok_chosen((*chosen, s)):
                total += rec(j, (*chosen, s), left)
        return total

    return rec(0, (), (l,) * m)


class Checker:
    """Everything that is checked about single classes, for fixed m and l."""

    def __init__(self, m: int, l: int) -> None:
        self.m, self.l, self.full = m, l, (1 << m) - 1
        self.supersets = [sum(1 << s for s in range(1 << m) if s & r == r) for r in range(1 << m)]
        self.sorters: dict[tuple[int, ...], bytes] = {}
        self.block_perms: dict[tuple[int, ...], list[bytes]] = {}

    def supports(self, row: bytes) -> Counter:
        """How many colours lie in exactly the lists S, one-list colours included."""
        count = Counter(row)
        for i in range(self.m):
            missing = self.l - sum(s >> i & 1 for s in row)
            need(missing >= 0, "a list has too many colours")
            if missing:
                count[1 << i] = missing
        return count

    def admissible(self, count: Counter) -> bool:
        """No l - 1 colours meet all lists (l is 3 or 4)."""
        if self.l == 3:
            return all(a | b != self.full for a in count for b in count)
        have, masks = sum(1 << s for s in count), list(count)
        for i, a in enumerate(masks):
            for b in masks[i:]:
                rest = self.full & ~(a | b)
                if not rest or have & self.supersets[rest]:
                    return False
        return True

    def renaming(self, p: list[int] | tuple[int, ...]) -> bytes:
        """The table that turns the mask S into the mask {p[v] : v in S}."""
        return bytes(sum(1 << p[v] for v in members(s)) if s <= self.full else 0 for s in range(256))

    def canonical(self, row: bytes) -> tuple[bytes, int]:
        """(canonical form, number of automorphisms). Lists are sorted by a number that does not depend on
        their names, and the least image over all renamings inside the blocks of equal numbers is taken.
        Isomorphic rows get the same form, and every automorphism keeps the blocks."""
        key = [0] * self.m
        for s in row:
            for v in members(s):
                key[v] += 1000 ** (size(s) - 2)
        for _ in range(2):
            new = [x * 7919 for x in key]
            for s in row:
                w = sum(key[v] * key[v] + 31 * key[v] for v in members(s)) % 1000003
                for v in members(s):
                    new[v] += w * w % 1000003
            key = new
        order = tuple(sorted(range(self.m), key=key.__getitem__))
        if order not in self.sorters:
            p = [0] * self.m
            for i, v in enumerate(order):
                p[v] = i
            self.sorters[order] = self.renaming(p)
        ranked = [key[v] for v in order]
        blocks = tuple(ranked.count(x) for x in sorted(set(ranked)))
        if blocks not in self.block_perms:
            start, parts = 0, []
            for b in blocks:
                parts.append(list(permutations(range(start, start + b))))
                start += b
            self.block_perms[blocks] = [self.renaming(sum(c, ())) for c in product(*parts)]
        x = row.translate(self.sorters[order])
        images = [bytes(sorted(x.translate(u))) for u in self.block_perms[blocks]]
        best = min(images)
        return best, images.count(best)

    def scaled_bound_a(self, count: Counter, stop: int) -> int:
        """l^(m-l) times bound A, or any partial sum above `stop` (all terms are positive)."""
        masks = sorted(count, key=lambda s: -count[s])
        l, m, full, total = self.l, self.m, self.full, 0

        def rec(k: int, chosen: list[int], covered: int, once: int, weight: int) -> None:
            nonlocal total
            for i in range(k, len(masks)):
                s = masks[i]
                now_once = (once & ~s) | (s & ~covered)  # lists met by exactly one chosen colour
                if not s & now_once or not all(c & now_once for c in chosen):
                    continue  # some colour is superfluous: no minimal hitting set contains this
                if covered | s == full:
                    need(len(chosen) + 1 >= l, "a hitting set is too small")
                    total += weight * count[s] * l ** (m - 1 - len(chosen))
                else:
                    rec(i + 1, [*chosen, s], covered | s, now_once, weight * count[s])
                if total > stop:
                    return

        rec(0, [], 0, 0, 1)
        return total

    def explicit(self, row: bytes) -> tuple[list[frozenset], list[frozenset]]:
        """The lists with colours 0, 1, ... and their minimal hitting sets, by the definition."""
        lists: list[list[int]] = [[] for _ in range(self.m)]
        colour = 0
        for s in row:
            for v in members(s):
                lists[v].append(colour)
            colour += 1
        for x in lists:
            while len(x) < self.l:
                x.append(colour)
                colour += 1
        family = [frozenset(x) for x in lists]
        hitting = {frozenset(t) for t in product(*lists)}
        return family, [t for t in hitting if all(any(t & f == {c} for f in family) for c in t)]

    def bound_b(self, minimal: list[frozenset]) -> tuple[int, set, list, Counter]:
        l = self.l
        need(min(map(len, minimal)) >= l, "a hitting set is too small")
        forced = {t for t in minimal if len(t) == l}
        rest = [t for t in minimal if len(t) > l]
        subsets = {t: [frozenset(c) for c in combinations(sorted(t), l)] for t in rest}
        degree = Counter(c for t in rest for c in subsets[t])
        common = lcm(*degree.values()) if degree else 1
        total = sum(common // max(degree[c] for c in subsets[t]) for t in rest)
        return len(forced) + -(-total // common), forced, rest, degree


def read(path: Path) -> tuple[int, int, int, list[bytes]]:
    raw = path.read_bytes()
    if path.suffix == ".gz":
        raw = gzip.decompress(raw)
    data = json.loads(raw)
    need(isinstance(data, dict), "input is not a JSON object")
    k, l, bound, classes = (data.get(x) for x in ("k", "l", "lower_bound", "classes"))
    need(all(type(x) is int for x in (k, l, bound)), "k, l and lower_bound must be integers")
    need((k, l) in SIZES, "only (k, l) = (3, 4) and (2, 3) are treated")
    need(bound >= 1, "lower_bound must be positive")
    need(isinstance(classes, list) and len(classes) > 0, "no classes")
    need(all(isinstance(c, str) and set(c) <= set("0123456789abcdef") and len(c) % 2 == 0 for c in classes),
         "a class must be a string of two hex digits per colour")
    rows = [bytes.fromhex(c) for c in classes]
    need(all(s < 1 << (k + l) and size(s) >= 2 for row in rows for s in set(row)), "a mask is out of range")
    return k, l, bound, rows


def check(k: int, l: int, bound: int, rows: list[bytes]) -> bool:
    """Raises Reject unless the rows prove t_k(l) >= bound. Returns whether they also show that the
    list assignment without a proper colouring on K_{l+k,bound} is unique."""
    m = l + k
    c = Checker(m, l)
    seen: set[bytes] = set()
    labelled, low = 0, []
    # a class whose bound A is above `bound` cannot be extremal; partial sums stop there
    stop = bound * l ** (m - l)
    for row in rows:
        count = c.supports(row)
        need(c.admissible(count), f"class {row.hex()} is not admissible")
        form, automorphisms = c.canonical(row)
        need(form not in seen, f"class {row.hex()} is listed twice")
        seen.add(form)
        labelled += factorial(m) // automorphisms
        a = c.scaled_bound_a(count, stop)
        if a <= stop:
            b = c.bound_b(c.explicit(row)[1])[0]
            need(max(-(-a // l ** (m - l)), b) >= bound, f"class {row.hex()} has bounds below {bound}")
            if b <= bound:
                low.append(row)
    print(f"{len(rows)} admissible classes, pairwise not isomorphic, each needs at least {bound} lists", flush=True)
    wanted = count_labelled(m, l)
    need(labelled == wanted, f"the classes stand for {labelled} labelled families, but there are {wanted}")
    print(f"the classes are all: they stand for {labelled} labelled families, the number counted separately")
    if len(low) != 1:
        return False
    family, minimal = c.explicit(low[0])
    _, forced, rest, degree = c.bound_b(minimal)
    most = max(degree.values(), default=0)
    top = {s for s in degree if degree[s] == most}
    cover = forced | top
    blocked = all(any(s <= set(t) for s in cover) for t in product(*family))
    if len(forced) + len(top) != bound or len(rest) != most * len(top) or not blocked:
        return False
    print(f"one class reaches {bound}: {len(forced)} forced lists and {len(rest)} other minimal hitting sets, at "
          f"most {most} to a list, so the {len(top)} lists that reach {most} are all needed")
    return True


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        k, l, bound, rows = read(path)
        unique = check(k, l, bound, rows)
    except (OSError, EOFError, ValueError, Reject) as exc:
        print(f"verify_exact.py: REJECT {path}: {exc}", file=sys.stderr)
        return 1
    print(f"CLAIM: t_{k}({l}) >= {bound}")
    if unique:
        print(f"CLAIM: the {l}-list assignment on K_({l + k},{bound}) with no proper colouring is unique up to "
              "renaming colours and permuting the vertices of each side")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
