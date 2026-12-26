"""Check the finite part of the claims on (1,1,3,3,4)-packing colourings of claw-free subcubic graphs of order at most 36.

Run from the repo root:
    uv run python problems/gated_transversals_cubic/verify.py            # the recorded result
    uv run python problems/gated_transversals_cubic/verify.py PATH       # another input, e.g. a control

What it does, with the names of PROOF.md:
  table      every row of the exchange tables (Tables 1 and 2) is recomputed from the definition, and the
             words that contain no reducible factor are recomputed (Lemma 5);
  small      the rings of at most five letters and the four tiny graphs are coloured by a direct search (Lemma 6);
  multigraphs  the list of connected cubic multigraphs is proved complete: each is checked to be connected and
             cubic, they are pairwise non-isomorphic by a canonical form, and the sum of 1/|Aut| equals the
             count of connected pairings (Lemma 8);
  instances  every graph H[w] of order at most 36 is built, up to automorphisms of H, and its recorded forest
             colouring is checked from the definition (Lemma 9). An instance with no recorded colouring must be
             T(K4) or isomorphic to one of the recorded exceptional graphs;
  exceptions   T(K4) and the exceptional graphs have no colouring, by exhaustive search (Lemma 10); T(K4) with
             path vertices put into its links is coloured by a direct search.

Exit 0 only if all of it holds and gives exactly the recorded values. What the recorded graphs show by themselves is
printed as CLAIM lines (the least order is at most 36; there are at least 4 graphs). That nothing was missed needs the
written part of PROOF.md, which no program checks.
"""

from __future__ import annotations

import gzip
import itertools
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent
RECORDED = HERE.joinpath("result.json")
T = (3, 3, 4)  # two vertices of class X must be at distance > T[X]
FREE = 3  # label of a vertex outside A, B, C
WEIGHT = {"p": 1, "t": 3, "D": 4}
MAX_ORDER = 36
Graph = list[list[int]]  # adjacency lists


class Bad(Exception):
    """The record or a step of the check is wrong."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Bad(message)


# ---------------------------------------------------------------- graphs


class Builder:
    """Builds a simple graph from units and links."""

    def __init__(self) -> None:
        self.adj: Graph = []

    def edge(self, a: int, b: int) -> None:
        need(a != b and b not in self.adj[a], "a loop or a parallel edge")
        self.adj[a].append(b)
        self.adj[b].append(a)

    def unit(self, letter: str) -> tuple[int, int]:
        """Add a unit; return its first and last port. The third corner of a triangle is last + 1."""
        n = len(self.adj)
        if letter == "p":
            self.adj.append([])
            return n, n
        if letter == "t":
            self.adj += [[], [], []]
            for a, b in ((0, 1), (0, 2), (1, 2)):
                self.edge(n + a, n + b)
            return n, n + 1
        self.adj += [[], [], [], []]
        for a, b in ((0, 1), (0, 2), (1, 2), (1, 3), (2, 3)):
            self.edge(n + a, n + b)
        return n, n + 3

    def string(self, word: str) -> tuple[int, int]:
        first = last = -1
        for letter in word:
            i, o = self.unit(letter)
            if last < 0:
                first = i
            else:
                self.edge(last, i)
            last = o
        return first, last

    def join(self, a: int, b: int, word: str) -> None:
        """Join a and b by a link carrying the word."""
        if not word:
            self.edge(a, b)
            return
        i, o = self.string(word)
        self.edge(a, i)
        self.edge(o, b)


def distances(adj: Graph, s: int) -> list[int]:
    dist = [-1] * len(adj)
    dist[s] = 0
    queue = [s]
    for x in queue:
        for y in adj[x]:
            if dist[y] < 0:
                dist[y] = dist[x] + 1
                queue.append(y)
    return dist


def sides(adj: Graph, label: list[int]) -> tuple[list[int], list[int]] | None:
    """Component and side of each free vertex, or None if the free vertices do not induce a bipartite graph."""
    comp = [-1] * len(adj)
    side = [0] * len(adj)
    for s in range(len(adj)):
        if label[s] != FREE or comp[s] >= 0:
            continue
        comp[s] = s
        stack = [s]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if label[y] != FREE:
                    continue
                if comp[y] < 0:
                    comp[y] = s
                    side[y] = 1 - side[x]
                    stack.append(y)
                elif side[y] == side[x]:
                    return None
    return comp, side


def is_forest_colouring(adj: Graph, label: list[int]) -> bool:
    """A, B are 3-packings, C is a 4-packing, and the free vertices induce a forest."""
    if len(label) != len(adj) or any(k not in (0, 1, 2, FREE) for k in label):
        return False
    for v, k in enumerate(label):
        if k == FREE:
            continue
        reached = {v}  # all vertices within distance T[k] of v
        layer = [v]
        for _ in range(T[k]):
            layer = [y for x in layer for y in adj[x] if y not in reached]
            for y in layer:
                if label[y] == k and y != v:
                    return False
            reached.update(layer)
    parent = list(range(len(adj)))

    def find(x: int) -> int:
        while parent[x] != x:
            x = parent[x]
        return x

    for x, nbrs in enumerate(adj):
        if label[x] == FREE:
            for y in nbrs:
                if y < x and label[y] == FREE:
                    a, b = find(x), find(y)
                    if a == b:
                        return False
                    parent[a] = b
    return True


def labellings(adj: Graph):
    """All labellings with A, B 3-packings, C a 4-packing and the free vertices inducing a bipartite graph."""
    n = len(adj)
    dist = [distances(adj, s) for s in range(n)]
    order = [v for v in sorted(range(n), key=lambda v: (dist[0][v], v))]
    label = [-1] * n
    triangles = [
        [(x, y) for x in adj[v] for y in adj[v] if x < y and y in adj[x]] for v in range(n)
    ]

    def rec(i: int):
        if i == n:
            if sides(adj, label) is not None:
                yield label
            return
        v = order[i]
        if not any(label[x] == FREE == label[y] for x, y in triangles[v]):
            label[v] = FREE
            yield from rec(i + 1)
        for k in range(3):
            if all(label[u] != k or not 0 <= dist[v][u] <= T[k] for u in order[:i]):
                label[v] = k
                yield from rec(i + 1)
        label[v] = -1

    yield from rec(0)


def colourable(adj: Graph) -> bool:
    return next(labellings(adj), None) is not None


# ---------------------------------------------------------------- the exchange tables (Lemmas 4 and 5)

NOT_JOINED = 2


def through(word: str) -> int:
    """Length of a shortest path from u to v through the string (1 for the empty word)."""
    if not word:
        return 1
    b = Builder()
    first, last = b.string(word)
    return distances(b.adj, first)[last] + 2


def profiles(adj: Graph, first: int, last: int) -> set[tuple[int, ...]]:
    """Profiles of a string with ports first, last: for each class X the distance from u and from v to X, the least
    d(u,y) + d(y',v) over distinct y, y' in X, each cut off where it stops to matter; and how u, v are joined."""
    n = len(adj)
    du = [d + 1 for d in distances(adj, first)]
    dv = [d + 1 for d in distances(adj, last)]
    out = set()
    for label in labellings(adj):
        prof = []
        for k in range(3):
            members = [y for y in range(n) if label[y] == k]
            prof.append(min([T[k] + 1] + [du[y] for y in members]))
            prof.append(min([T[k] + 1] + [dv[y] for y in members]))
            prof.append(min([T[k]] + [du[y] + dv[z] for y in members for z in members if y != z]))
        comp, side = sides(adj, label)  # type: ignore[misc]
        joined = label[first] == label[last] == FREE and comp[first] == comp[last]
        prof.append((side[first] + side[last]) % 2 if joined else NOT_JOINED)
        out.add(tuple(prof))
    return out


def at_least_as_good(new: tuple[int, ...], old: tuple[int, ...]) -> bool:
    return all(a >= b for a, b in zip(new[:-1], old[:-1], strict=True)) and new[-1] in (NOT_JOINED, old[-1])


def dominates(new: set[tuple[int, ...]], old: set[tuple[int, ...]]) -> bool:
    return bool(old) and all(any(at_least_as_good(p, q) for p in new) for q in old)


def word_profiles(word: str) -> set[tuple[int, ...]]:
    if not word:
        return {(4, 4, 3, 4, 4, 3, 5, 5, 4, 1)}
    b = Builder()
    first, last = b.string(word)
    return profiles(b.adj, first, last)


def end_profiles(adj: Graph, root: int) -> set[tuple[int, ...]]:
    """Profiles of a pendant piece: only the distances from u matter."""
    return {(p[0], p[3], p[6], NOT_JOINED) for p in profiles(adj, root, root)}


def end_piece(word: str, end: str) -> tuple[Graph, int]:
    """The word followed by a pendant triangle or diamond."""
    b = Builder()
    root, _ = b.string(word + end)
    return b.adj, root


def loop_piece(word: str) -> tuple[Graph, int]:
    """L(word): a triangle two corners of which are joined by the word; the root is the third corner."""
    b = Builder()
    x, y = b.unit("t")
    b.join(x, y, word)
    return b.adj, y + 1


WORD_TABLE = (  # Table 1: word, shorter word
    ("pp", ""),
    ("pt", "t"),
    ("pDp", "D"),
    ("Dt", "tt"),
    ("pDDp", "DD"),
    ("DDD", "t"),
    ("tttt", "tt"),
    ("DDpD", "t"),
)
IRREDUCIBLE = {"", "p", "t", "D", "Dp", "pD", "tt", "DD", "DDp", "pDD", "DpD", "ttt"}


def check_table() -> int:
    for word, short in WORD_TABLE:
        need(sum(map(WEIGHT.get, word)) > sum(map(WEIGHT.get, short)), f"{word} is not longer than {short}")  # type: ignore[arg-type]
        need(through(word) >= through(short), f"{word} is a shorter way through than {short}")
        need(dominates(word_profiles(word), word_profiles(short)), f"{word} -> {short} fails")
    # a triangle carrying a pendant triangle, against a triangle with a free corner
    b = Builder()
    first, last = b.unit("t")
    root, _ = b.unit("t")
    b.edge(last + 1, root)
    need(distances(b.adj, first)[last] + 2 >= through("t"), "s is a shorter way through than t")
    need(dominates(profiles(b.adj, first, last), word_profiles("t")), "s -> t fails")
    # Table 2: pendant pieces
    target = end_profiles(*end_piece("", "t"))
    pieces = [end_piece("", "D")] + [end_piece(c, "t") for c in "ptD"]
    pieces += [loop_piece(w) for w in ("pp", "t", "D", "Dp", "DDp", "DpD", "ttt")]
    for adj, root in pieces:
        need(len(adj) > 3 and dominates(end_profiles(adj, root), target), "a pendant piece -> t' fails")
    need(dominates(end_profiles(*loop_piece("DD")), end_profiles(*loop_piece("tt"))), "L(DD) -> L(tt) fails")
    # the words with no reducible factor
    factors = {w for w, _ in WORD_TABLE} | {w[::-1] for w, _ in WORD_TABLE}
    left = {
        "".join(w)
        for m in range(5)
        for w in itertools.product("ptD", repeat=m)
        if not any(f in "".join(w) for f in factors)
    }
    need(left == IRREDUCIBLE and max(map(len, left)) == 3, "the list of irreducible words is wrong")
    return len(WORD_TABLE) + 1 + len(pieces) + 1


# ---------------------------------------------------------------- small graphs (Lemma 6)


def check_small() -> int:
    tested = 0
    for m in range(2, 6):
        for letters in itertools.product("ptD", repeat=m):
            word = "".join(letters)
            if word == "pp":
                continue  # would be a double edge
            b = Builder()
            first, last = b.string(word)
            if word in ("pt", "tp"):
                continue  # a diamond, not a ring: the path vertex would complete a second triangle
            b.edge(last, first)
            need(colourable(b.adj), f"the ring {word} has no colouring")
            tested += 1
    b = Builder()  # two triangles joined by a link
    x, _ = b.unit("t")
    y, _ = b.unit("t")
    b.edge(x, y)
    single, triangle, diamond, k4 = Builder(), Builder(), Builder(), Builder()
    single.unit("p")
    triangle.unit("t")
    diamond.unit("D")
    i, o = k4.unit("D")
    k4.edge(i, o)
    for g in (b, single, triangle, diamond, k4):
        need(colourable(g.adj), "a small graph has no colouring")
        tested += 1
    return tested


# ---------------------------------------------------------------- the multigraphs (Lemma 8)

Multi = dict[tuple[int, int], int]  # (i, j) with i <= j -> multiplicity


def read_multigraphs(path: Path) -> dict[int, list[Multi]]:
    out: dict[int, list[Multi]] = {}
    for line in path.read_text().splitlines():
        numbers = [int(x) for x in line.split()]
        n, m = numbers[0], numbers[1]
        need(len(numbers) == 2 + 3 * m, "a truncated multigraph")
        graph: Multi = {}
        for i in range(m):
            a, b, c = numbers[2 + 3 * i : 5 + 3 * i]
            need(0 <= a <= b < n and c >= 1 and (a, b) not in graph, "a malformed multigraph")
            graph[a, b] = c
        out.setdefault(n, []).append(graph)
    return out


def canonical(n: int, graph: Multi) -> tuple[tuple, list[tuple[int, ...]]]:
    """Canonical form and all automorphisms, by refinement and individualisation without pruning."""
    mult = [[0] * n for _ in range(n)]
    for (a, b), c in graph.items():
        mult[a][b] = mult[b][a] = c
    nbrs = [[u for u in range(n) if mult[v][u]] for v in range(n)]

    def refine(colour: list[int]) -> list[int]:
        while True:
            sig = [(colour[v], tuple(sorted((mult[v][u], colour[u]) for u in nbrs[v]))) for v in range(n)]
            rank = {s: i for i, s in enumerate(sorted(set(sig)))}
            if len(rank) == len(set(colour)):
                return colour
            colour = [rank[s] for s in sig]

    leaves: dict[tuple, list[tuple[int, ...]]] = {}

    def rec(colour: list[int]) -> None:
        colour = refine(colour)
        classes: dict[int, list[int]] = {}
        for v, c in enumerate(colour):
            classes.setdefault(c, []).append(v)
        big = [c for c in sorted(classes) if len(classes[c]) > 1]
        if not big:
            place = {c: i for i, c in enumerate(sorted(classes))}
            pos = tuple(place[c] for c in colour)
            form = tuple(sorted((min(pos[a], pos[b]), max(pos[a], pos[b]), c) for (a, b), c in graph.items()))
            leaves.setdefault(form, []).append(pos)
            return
        for v in classes[big[0]]:
            rec([2 * c + (1 if u != v and c == big[0] else 0) for u, c in enumerate(colour)])

    rank = {s: i for i, s in enumerate(sorted({mult[v][v] for v in range(n)}))}
    rec([rank[mult[v][v]] for v in range(n)])
    form = min(leaves)
    base = leaves[form][0]
    back = [0] * n
    for v, i in enumerate(base):
        back[i] = v
    autos = [tuple(back[pos[v]] for v in range(n)) for pos in leaves[form]]
    return form, autos


def connected_pairings(n: int) -> int:
    """Number of perfect matchings on 3n labelled half-edges (three per vertex) whose multigraph is connected."""

    def all_pairings(k: int) -> int:
        return math.prod(range(1, 3 * k, 2)) if k % 2 == 0 else 0

    conn = {0: 0}
    for m in range(1, n + 1):
        conn[m] = all_pairings(m) - sum(math.comb(m - 1, k - 1) * conn[k] * all_pairings(m - k) for k in range(1, m))
    return conn[n]


def check_multigraphs(lists: dict[int, list[Multi]]) -> dict[int, list[list[tuple[int, ...]]]]:
    need(sorted(lists) == list(range(2, MAX_ORDER // 3 + 1, 2)), "a number of vertices is missing")
    autos: dict[int, list[list[tuple[int, ...]]]] = {}
    for n, graphs in lists.items():
        forms = set()
        mass = Fraction(0)
        autos[n] = []
        for graph in graphs:
            degree = [0] * n
            adj: Graph = [[] for _ in range(n)]
            half = 1  # automorphisms of the half-edges that fix every vertex
            for (a, b), c in graph.items():
                degree[a] += c
                degree[b] += c
                adj[a].append(b)
                adj[b].append(a)
                half *= math.factorial(c) * (2**c if a == b else 1)
            need(degree == [3] * n, "a multigraph is not cubic")
            need(min(distances(adj, 0)) == 0, "a multigraph is not connected")
            form, group = canonical(n, graph)
            for p in group:
                image = {(min(p[a], p[b]), max(p[a], p[b])): c for (a, b), c in graph.items()}
                need(image == graph, "a wrong automorphism")
            need(len(set(group)) == len(group), "a repeated automorphism")
            forms.add(form)
            mass += Fraction(1, half * len(group))
            autos[n].append(group)
        need(len(forms) == len(graphs), "two multigraphs are isomorphic")
        need(mass * math.factorial(n) * 6**n == connected_pairings(n), f"the list for {n} vertices is not complete")
    return autos


# ---------------------------------------------------------------- the instances (Lemma 9)

CORE = ("", "t", "D", "tt", "DD", "ttt")  # irreducible words without p; each reads the same backwards
CORE_WEIGHT = tuple(sum(WEIGHT[c] for c in w) for w in CORE)


def expand(n: int, graph: Multi, words: dict[tuple[int, int], tuple[str, ...]]) -> Graph:
    """H[w]: a triangle for each vertex, the string tt for each loop, the given words for the other edges."""
    b = Builder()
    corners = []
    for _ in range(n):
        x, y = b.unit("t")
        corners.append([x, y, y + 1])
    for (i, j), c in sorted(graph.items()):
        if i == j:
            need(c == 1, "a double loop")
            b.join(corners[i].pop(0), corners[i].pop(0), "tt")
    for (i, j), c in sorted(graph.items()):
        if i != j:
            need(len(words[i, j]) == c, "a wrong number of words")
            for word in words[i, j]:
                b.join(corners[i].pop(0), corners[j].pop(0), word)
    need(not any(corners), "an unused corner")
    return b.adj


def instances(n: int, graph: Multi, group: list[tuple[int, ...]]):
    """One assignment of core words to the non-loop edges from each orbit, with total order at most MAX_ORDER."""
    room = MAX_ORDER - 3 * n - 6 * sum(c for (i, j), c in graph.items() if i == j)
    if room < 0:
        return
    keys = sorted(k for k in graph if k[0] != k[1])
    index = {k: i for i, k in enumerate(keys)}
    images = {tuple(index[min(p[a], p[b]), max(p[a], p[b])] for a, b in keys) for p in group}
    choices = [
        [
            (sum(CORE_WEIGHT[i] for i in c), c)
            for c in itertools.combinations_with_replacement(range(len(CORE)), graph[k])
        ]
        for k in keys
    ]
    seen: set[tuple] = set()

    def rec(i: int, room: int, chosen: tuple):
        if i == len(keys):
            if chosen in seen:
                return
            for image in images:
                moved: list = [None] * len(keys)
                for j, target in enumerate(image):
                    moved[target] = chosen[j]
                seen.add(tuple(moved))
            yield {k: tuple(CORE[x] for x in c) for k, c in zip(keys, chosen, strict=True)}
            return
        for w, c in choices[i]:
            if w <= room:
                yield from rec(i + 1, room - w, (*chosen, c))

    yield from rec(0, room, ())


# ---------------------------------------------------------------- the exceptional graphs (Lemma 10)


def from_graph6(text: str) -> Graph:
    data = [ord(c) - 63 for c in text]
    need(bool(data) and all(0 <= x < 64 for x in data) and data[0] < 63, "malformed graph6")
    n = data[0]
    bits = [(x >> (5 - i)) & 1 for x in data[1:] for i in range(6)]
    pairs = [(i, j) for j in range(1, n) for i in range(j)]
    need(len(data) - 1 == (len(pairs) + 5) // 6 and not any(bits[len(pairs) :]), "malformed graph6")
    adj: Graph = [[] for _ in range(n)]
    for (i, j), bit in zip(pairs, bits, strict=False):
        if bit:
            adj[i].append(j)
            adj[j].append(i)
    return adj


def isomorphic(g: Graph, h: Graph) -> bool:
    n = len(g)
    if n != len(h) or sorted(map(len, g)) != sorted(map(len, h)):
        return False
    order = [0]
    for x in order:
        order += [y for y in g[x] if y not in order]
    need(len(order) == n, "a disconnected graph")
    image = [-1] * n
    used = [False] * n

    def rec(i: int) -> bool:
        if i == n:
            return True
        v = order[i]
        earlier = [u for u in g[v] if image[u] >= 0]
        for w in h[image[earlier[0]]] if earlier else range(n):
            if used[w] or len(h[w]) != len(g[v]) or sum(used[x] for x in h[w]) != len(earlier):
                continue
            if all(image[u] in h[w] for u in earlier):
                image[v] = w
                used[w] = True
                if rec(i + 1):
                    return True
                used[w] = False
                image[v] = -1
        return False

    return rec(0)


def triangle_partition_uncolourable(adj: Graph) -> bool:
    """For a graph whose vertices split into triangles with at most one further edge at each vertex: True if no choice
    of one vertex and one class in every triangle respects the distances. By Lemma 10 it then has no colouring."""
    n = len(adj)
    triangles = sorted({tuple(sorted((v, x, y))) for v in range(n) for x in adj[v] for y in adj[v] if y in adj[x]})
    need(sorted(v for t in triangles for v in t) == list(range(n)), "the triangles do not partition the vertices")
    need(all(len(nbrs) in (2, 3) for nbrs in adj), "a degree is not 2 or 3")
    dist = [distances(adj, v) for v in range(n)]
    # option 3 * v + k: vertex v is the one in class k from its triangle
    clash = [
        sum(1 << (3 * u + k) for u in range(n) if u != v and dist[u][v] <= T[k]) for v in range(n) for k in range(3)
    ]
    own = [sum(7 << (3 * v) for v in t) for t in triangles]

    def choice_exists(free: int, left: list[int]) -> bool:
        """Can one option be chosen from each triangle in left, all in free, with no two clashing?"""
        if not left:
            return True
        mask = min(left, key=lambda m: (free & m).bit_count())
        rest = [m for m in left if m != mask]
        options = free & mask
        while options:
            bit = options & -options
            options ^= bit
            if choice_exists(free & ~clash[bit.bit_length() - 1], rest):
                return True
        return False

    return not choice_exists((1 << (3 * n)) - 1, own)


def check_claw_free_subcubic(adj: Graph) -> None:
    need(min(distances(adj, 0)) == 0, "an exceptional graph is not connected")
    for nbrs in adj:
        need(len(nbrs) <= 3, "an exceptional graph is not subcubic")
        if len(nbrs) == 3:
            need(any(y in adj[x] for x, y in itertools.combinations(nbrs, 2)), "an exceptional graph has a claw")


# ---------------------------------------------------------------- the whole check


def side_file(record_path: Path, name: object) -> Path:
    need(isinstance(name, str) and "/" not in name, "a file name is malformed")
    near = record_path.parent.joinpath(str(name))
    return near if near.exists() else HERE.joinpath(str(name))


def check(path: Path) -> dict[str, int]:
    record = json.loads(path.read_text())
    need(isinstance(record, dict), "the record is not an object")
    value, count, listed = record.get("min_order"), record.get("graphs_at_min_order"), record.get("graphs")
    need(type(value) is int and type(count) is int and isinstance(listed, list), "a field is missing or has a wrong type")
    need(count == len(listed) > 0, "the number of graphs differs from the list")
    need(type(record.get("searched_up_to")) is int and record["searched_up_to"] == MAX_ORDER, "the range is not the one checked here")
    exceptional = [from_graph6(g) for g in listed]
    need(all(len(g) == value for g in exceptional), "a listed graph has another order")
    for g in exceptional:
        check_claw_free_subcubic(g)
        need(triangle_partition_uncolourable(g), "a listed graph has a colouring")
    for g, h in itertools.combinations(exceptional, 2):
        need(not isomorphic(g, h), "two listed graphs are isomorphic")

    rows = check_table()
    small = check_small()
    lists = read_multigraphs(side_file(path, record.get("multigraphs")))
    autos = check_multigraphs(lists)
    k4: Multi = {(i, j): 1 for i in range(4) for j in range(i + 1, 4)}
    links = {k: ("",) for k in k4}
    t_k4 = expand(4, k4, links)
    need(triangle_partition_uncolourable(t_k4), "T(K4) has a colouring")

    with gzip.open(side_file(path, record.get("colourings")), "rt") as handle:
        lines = handle.read().split("\n")
    need(lines.pop() == "", "the last colouring is cut off")
    source = iter(lines)
    total = 0
    found = [0] * len(exceptional)
    k4_seen = 0
    for n in sorted(lists):
        for graph, group in zip(lists[n], autos[n], strict=True):
            for words in instances(n, graph, group):
                total += 1
                adj = expand(n, graph, words)
                line = next(source, None)
                need(line is not None, "a colouring is missing")
                if line != "-":
                    need(is_forest_colouring(adj, [ord(c) - 48 for c in line]), f"colouring {total} is wrong")  # type: ignore[union-attr]
                elif n == 4 and isomorphic(adj, t_k4):
                    k4_seen += 1
                else:
                    hits = [i for i, g in enumerate(exceptional) if isomorphic(adj, g)]
                    need(len(hits) == 1, f"instance {total} has no colouring recorded and is not listed")
                    found[hits[0]] += 1
    need(next(source, None) is None, "more colourings than instances")
    need(k4_seen == 1 and found == [1] * len(exceptional), "a listed graph is not an instance")

    inserted = 0  # T(K4) with p on some of its links, or pp on one
    for pattern in itertools.product(("", "p"), repeat=6):
        if any(pattern):
            need(colourable(expand(4, k4, {k: (w,) for k, w in zip(k4, pattern, strict=True)})), "T(K4) with p fails")
            inserted += 1
    for edge in k4:
        need(colourable(expand(4, k4, {**links, edge: ("pp",)})), "T(K4) with pp fails")
        inserted += 1
    return {
        "value": value,
        "count": count,
        "rows": rows,
        "small": small,
        "multigraphs": sum(map(len, lists.values())),
        "instances": total,
        "inserted": inserted,
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        r = check(path)
    except (Bad, OSError, EOFError, ValueError, KeyError, TypeError, IndexError) as error:
        print(f"REJECTED: {error}", file=sys.stderr)
        return 1
    print(
        f"tables: {r['rows']} rows; small graphs: {r['small']}; multigraphs: {r['multigraphs']}; "
        f"instances: {r['instances']}; T(K4) with path vertices: {r['inserted']}"
    )
    print(f"CLAIM: least order of a connected claw-free subcubic graph other than T(K_4) with no (1,1,3,3,4)-packing colouring <= {r['value']}")
    print(f"CLAIM: number of connected claw-free subcubic graphs of order {r['value']} with no (1,1,3,3,4)-packing colouring >= {r['count']}")
    print("The exact values (equality in both lines) follow with the written part of PROOF.md (hand proofs).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
