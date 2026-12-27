"""Re-check result.json for inertia_hermitian_alpha2 from the definitions, with integers only.

Run from the repo root:
    python3 problems/inertia_hermitian_alpha2/verify.py                   # the recorded result, about 15 s
    python3 problems/inertia_hermitian_alpha2/verify.py PATH              # another input, e.g. a control

A Hermitian weight matrix of a graph G is a Hermitian matrix W with zero diagonal and W_ij = 0 at every
non-edge ij. nn(W) is the number of eigenvalues >= 0. The inertia bound is alpha(G) <= nn(W).

What is checked:
 1. Each recorded graph G has alpha(G) = 2 and every edge of G is needed for that: deleting it gives an
    independent set of 3 vertices. (These are the complements of the maximal triangle-free graphs.)
 2. Each recorded G comes with Z (n rows, 2 columns, Gaussian integers) and W (Gaussian integers on edges
    of G). W is a Hermitian weight matrix of G and Y = Z Z* - W is positive definite: every leading
    principal minor of the real symmetric matrix of twice the order is > 0. Then W is negative definite
    on the kernel of Z*, of dimension >= n - 2, so nn(W) <= 2 (PROOF.md, Lemma 1), and nn(W) >= 2.
 3. The list is complete for 2 to max_order vertices: all graphs as in 1 are generated here (function
    next_order, with the reason in its docstring) and compared with the record up to isomorphism. The
    numbers found are also compared with the published numbers of maximal triangle-free graphs.
    max_order is read from the input and is at most 14; the recorded result has 14, and claims.toml
    binds its claim to that entry. The printed CLAIM lines name the max_order of the input.
 4. The recorded graph on 16 vertices is the Clebsch graph of STATEMENT.md: it is 5-regular and
    triangle-free, and its adjacency matrix satisfies A^2 + 2A - 3I = 2J, which is what PROOF.md uses.
    That its complement has nn >= 3 is a written proof, not checked here.

Exit 0 only if everything checks. No code from this folder is imported.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = ("max_order", "counts", "graphs", "clebsch", "least_order")
MAX_ORDER = 14
# Maximal triangle-free graphs on 2..14 vertices: House of Graphs for 3..14 (STATEMENT.md); K_2 for 2.
PUBLISHED = {2: 1, 3: 1, 4: 2, 5: 3, 6: 4, 7: 6, 8: 10, 9: 16, 10: 31, 11: 61, 12: 147, 13: 392, 14: 1274}


class Reject(Exception):
    """The input does not show what it should."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Reject(message)


def is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


# Graphs: a list of neighbour bitmasks -----------------------------------------------------


def from_graph6(text: object) -> list[int]:
    need(isinstance(text, str) and len(text) >= 1, "a graph is not a graph6 string")
    codes = [ord(c) - 63 for c in text]
    need(all(0 <= c < 64 for c in codes), "bad graph6 character")
    n = codes[0]
    need(1 <= n <= 62, "graph6 order out of range")
    need(len(codes) - 1 == (n * (n - 1) // 2 + 5) // 6, "graph6 string has the wrong length")
    bits = [c >> k & 1 for c in codes[1:] for k in (5, 4, 3, 2, 1, 0)]
    need(not any(bits[n * (n - 1) // 2 :]), "graph6 padding is not zero")
    adj = [0] * n
    k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
            k += 1
    return adj


def complement(adj: list[int]) -> list[int]:
    full = (1 << len(adj)) - 1
    return [full & ~a & ~(1 << v) for v, a in enumerate(adj)]


def alpha_two_and_edge_critical(adj: list[int]) -> bool:
    """alpha(G) = 2, and for every edge uv some w is adjacent to neither u nor v."""
    n = len(adj)
    full = (1 << n) - 1
    has_pair = False
    for u in range(n):
        for v in range(u):
            outside = full & ~adj[u] & ~adj[v] & ~(1 << u) & ~(1 << v)  # adjacent to neither
            if adj[u] >> v & 1:
                if not outside:
                    return False  # the edge uv could be deleted
            else:
                has_pair = True
                if outside:
                    return False  # an independent set of 3 vertices
    return has_pair


def colouring(adj: list[int]) -> list[int]:
    """Colour refinement from the degrees; the colours are the same numbers for isomorphic graphs."""
    n = len(adj)
    colours = [bin(a).count("1") for a in adj]
    while True:
        keys = [(colours[v], tuple(sorted(colours[u] for u in range(n) if adj[v] >> u & 1))) for v in range(n)]
        rank = {key: i for i, key in enumerate(sorted(set(keys)))}
        new = [rank[key] for key in keys]
        if new == colours:
            return colours
        colours = new


def isomorphic(a: list[int], ca: list[int], b: list[int], cb: list[int]) -> bool:
    n = len(a)
    if len(b) != n or sorted(ca) != sorted(cb):
        return False
    order = sorted(range(n), key=lambda v: (ca.count(ca[v]), ca[v], v))
    image = [-1] * n
    used = [False] * n

    def place(k: int) -> bool:
        if k == n:
            return True
        v = order[k]
        for t in range(n):
            if used[t] or cb[t] != ca[v]:
                continue
            if all((a[v] >> order[m] & 1) == (b[t] >> image[order[m]] & 1) for m in range(k)):
                image[v] = t
                used[t] = True
                if place(k + 1):
                    return True
                used[t] = False
        return False

    return place(0)


class Classes:
    """Graphs up to isomorphism."""

    def __init__(self) -> None:
        self.buckets: dict[tuple[int, ...], list[tuple[list[int], list[int]]]] = {}
        self.size = 0

    def find(self, adj: list[int]) -> bool:
        col = colouring(adj)
        return any(isomorphic(adj, col, other, oc) for other, oc in self.buckets.get(tuple(sorted(col)), []))

    def add(self, adj: list[int]) -> bool:
        """True if the graph is new."""
        col = colouring(adj)
        bucket = self.buckets.setdefault(tuple(sorted(col)), [])
        if any(isomorphic(adj, col, other, oc) for other, oc in bucket):
            return False
        bucket.append((adj, col))
        self.size += 1
        return True

    def graphs(self) -> list[list[int]]:
        return [g for bucket in self.buckets.values() for g, _ in bucket]


def triangle_free_maximal(adj: list[int]) -> bool:
    n = len(adj)
    for u in range(n):
        for v in range(u):
            common = adj[u] & adj[v]
            if (adj[u] >> v & 1) == (1 if common else 0):
                return False  # adjacent with a common neighbour, or neither
    return True


def next_order(graphs: list[list[int]]) -> list[list[int]]:
    """All maximal triangle-free graphs on n + 1 vertices from all on n >= 2 vertices.

    Let T be maximal triangle-free on n + 1 vertices and v a vertex of least degree, S its neighbourhood.
    T - v is triangle-free; add edges to it until it is maximal triangle-free, H. An added edge xy had
    no common neighbour in T - v, and it has one in T, so that one is v: x and y are in S. Hence T is H
    minus its edges inside S, plus v joined to S. Here every H and every S is tried.
    """
    found = Classes()
    for h in graphs:
        n = len(h)
        full = (1 << n) - 1
        cover = [0] * (1 << n)  # cover[S] = S and everything adjacent to it
        for s in range(1, 1 << n):
            low = s & -s
            cover[s] = cover[s ^ low] | low | h[low.bit_length() - 1]
        degree = [bin(a).count("1") for a in h]
        for s in range(1, 1 << n):
            if cover[s] != full:
                continue
            size = bin(s).count("1")
            inside = [v for v in range(n) if s >> v & 1]
            outside = [v for v in range(n) if not s >> v & 1]
            if any(degree[y] < size for y in outside):
                continue  # v would not have least degree
            new = [h[v] & ~s | 1 << n if s >> v & 1 else h[v] for v in range(n)] + [s]
            if any(bin(new[x]).count("1") < size for x in inside):
                continue
            if triangle_free_maximal(new):
                found.add(new)
    return found.graphs()


def all_lists(top: int) -> dict[int, list[list[int]]]:
    """The complements of the maximal triangle-free graphs on 2..top vertices."""
    lists = {2: [[2, 1]]}
    for n in range(3, top + 1):
        lists[n] = next_order(lists[n - 1])
    return {n: [complement(g) for g in graphs] for n, graphs in lists.items()}


# Matrices over the Gaussian integers ------------------------------------------------------


def positive_definite(matrix: list[list[int]]) -> bool:
    """Integer symmetric matrix: every leading principal minor > 0 (fraction-free elimination)."""
    a = [row[:] for row in matrix]
    previous = 1
    for k in range(len(a)):
        if a[k][k] <= 0:
            return False
        for i in range(k + 1, len(a)):
            for j in range(k + 1, len(a)):
                a[i][j] = (a[i][j] * a[k][k] - a[i][k] * a[k][j]) // previous
        previous = a[k][k]
    return True


def check_matrix(adj: list[int], z: object, w: object, where: str) -> None:
    n = len(adj)
    need(isinstance(z, list) and len(z) == n, f"{where}: Z needs one row for each vertex")
    for row in z:
        need(isinstance(row, list) and len(row) == 4 and all(is_int(x) for x in row), f"{where}: a row of Z is not four integers")
    re = [[0] * n for _ in range(n)]
    im = [[0] * n for _ in range(n)]
    need(isinstance(w, list), f"{where}: W is not a list")
    for entry in w:
        need(isinstance(entry, list) and len(entry) == 4 and all(is_int(x) for x in entry), f"{where}: an entry of W is not four integers")
        i, j, a, b = entry
        need(0 <= i < j < n, f"{where}: an entry of W is not above the diagonal")
        need(adj[i] >> j & 1 == 1, f"{where}: W has a weight on a non-edge")
        need(re[i][j] == 0 and im[i][j] == 0 and (a, b) != (0, 0), f"{where}: an entry of W is zero or given twice")
        re[i][j], im[i][j] = a, b
        re[j][i], im[j][i] = a, -b
    # Y = Z Z* - W, with (Z Z*)_ij = z_i1 conj(z_j1) + z_i2 conj(z_j2)
    yre = [[0] * n for _ in range(n)]
    yim = [[0] * n for _ in range(n)]
    for i in range(n):
        a1, b1, a2, b2 = z[i]
        for j in range(n):
            c1, d1, c2, d2 = z[j]
            yre[i][j] = a1 * c1 + b1 * d1 + a2 * c2 + b2 * d2 - re[i][j]
            yim[i][j] = b1 * c1 - a1 * d1 + b2 * c2 - a2 * d2 - im[i][j]
    real = [yre[i] + [-x for x in yim[i]] for i in range(n)] + [yim[i] + yre[i] for i in range(n)]
    need(all(real[i][j] == real[j][i] for i in range(2 * n) for j in range(i)), f"{where}: Z Z* - W is not Hermitian")
    need(positive_definite(real), f"{where}: Z Z* - W is not positive definite")


# The record -------------------------------------------------------------------------------


def no_floats(value: object) -> None:
    """Every number in the record is an integer."""
    if isinstance(value, dict):
        for item in value.values():
            no_floats(item)
    elif isinstance(value, list):
        for item in value:
            no_floats(item)
    elif not isinstance(value, (int, str)):
        raise Reject("the record holds a value that is not an integer or a string")


def clebsch() -> list[int]:
    return [sum(1 << (x ^ d) for d in (1, 2, 4, 8, 15)) for x in range(16)]


def check(record: object) -> list[str]:
    need(isinstance(record, dict) and tuple(sorted(record)) == tuple(sorted(KEYS)), f"the record needs exactly the keys {KEYS}")
    no_floats(record)
    top = record["max_order"]
    need(is_int(top) and 2 <= top <= MAX_ORDER, f"max_order must be an integer from 2 to {MAX_ORDER}")
    need(record["least_order"] == [top + 1, 16], f"least_order must be [{top + 1}, 16]: one more than max_order, and the order of the Clebsch graph")
    counts = record["counts"]
    need(isinstance(counts, list) and [row[0] if isinstance(row, list) and len(row) == 2 else None for row in counts] == list(range(2, top + 1)),
         f"counts needs one row [n, number] for n = 2..{top}")
    need(all(is_int(row[1]) for row in counts), "a count is not an integer")
    graphs = record["graphs"]
    need(isinstance(graphs, list), "graphs is not a list")

    by_order: dict[int, Classes] = {n: Classes() for n in range(2, top + 1)}
    for position, item in enumerate(graphs):
        where = f"graph {position}"
        need(isinstance(item, dict) and sorted(item) == ["graph", "w", "z"], f"{where}: needs exactly graph, z, w")
        adj = from_graph6(item["graph"])
        need(2 <= len(adj) <= top, f"{where}: order out of range")
        need(alpha_two_and_edge_critical(adj), f"{where}: alpha is not 2 or an edge can be deleted")
        check_matrix(adj, item["z"], item["w"], where)
        need(by_order[len(adj)].add(adj), f"{where}: listed twice up to isomorphism")

    generated = all_lists(top)
    for n in range(2, top + 1):
        have = by_order[n]
        need(counts[n - 2][1] == have.size, f"order {n}: counts says {counts[n - 2][1]}, the list has {have.size}")
        need(len(generated[n]) == PUBLISHED[n], f"order {n}: {len(generated[n])} graphs generated, {PUBLISHED[n]} published")
        need(len(generated[n]) == have.size, f"order {n}: {len(generated[n])} graphs generated, {have.size} recorded")
        need(all(have.find(g) for g in generated[n]), f"order {n}: a generated graph is not recorded")

    c = from_graph6(record["clebsch"])
    reference = clebsch()
    need(len(c) == 16 and isomorphic(c, colouring(c), reference, colouring(reference)), "clebsch is not the Clebsch graph")
    a = [[c[i] >> j & 1 for j in range(16)] for i in range(16)]
    need(all(sum(row) == 5 for row in a), "the Clebsch graph is not 5-regular")
    for i in range(16):
        for j in range(16):
            square = sum(a[i][k] * a[k][j] for k in range(16))
            need(square + 2 * a[i][j] - (3 if i == j else 0) == 2, "A^2 + 2A - 3I = 2J fails")
            need(not (a[i][j] and square), "the Clebsch graph has a triangle")
    need(not any(any(not (complement(c)[i] >> j & 1) and not (complement(c)[i] >> k & 1) and not (complement(c)[j] >> k & 1)
                     for k in range(j)) for i in range(16) for j in range(i)), "the complement of the Clebsch graph has alpha > 2")

    total = sum(by_order[n].size for n in by_order)
    return [
        f"verified: {total} graphs with alpha = 2 in which every edge is needed, on 2 to {top} vertices (every list generated here), each with an exact Hermitian weight matrix with 2 eigenvalues >= 0",
        f"CLAIM: every graph with independence number 2 on n vertices has a Hermitian weight matrix with exactly 2 eigenvalues >= 0, for 2 <= n <= {top}",
        f"CLAIM: the least order of a graph with independence number 2 whose inertia bound is attained by no Hermitian weight matrix >= {top + 1}",
    ]


def main(argv: list[str]) -> int:
    path = Path(argv[0]) if argv else RECORDED
    try:
        record = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        print(f"REJECTED: cannot read {path}: {error}")
        return 1
    try:
        lines = check(record)
    except Reject as error:
        print(f"REJECTED: {error}")
        return 1
    except (TypeError, KeyError, IndexError, AttributeError) as error:
        print(f"REJECTED: malformed record: {error!r}")
        return 1
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
