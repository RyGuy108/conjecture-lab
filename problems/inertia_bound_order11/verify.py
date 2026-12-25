"""Re-check result.json for inertia_bound_order11 from the definitions.

Run from the repo root:
    python3 problems/inertia_bound_order11/verify.py          # the recorded result, about 20 s
    python3 problems/inertia_bound_order11/verify.py PATH     # another input, e.g. a control
    python3 problems/inertia_bound_order11/verify.py --order-11     # also item 3 for order 11: about 7 minutes

A weight matrix of a graph G is a real symmetric (or, where stated, Hermitian) matrix W with zero
diagonal and W[i][j] = 0 for every non-edge ij; edges may have weight 0. nn(W) is the number of
eigenvalues >= 0. The inertia bound is alpha(G) <= nn(W). W attains it if nn(W) = alpha(G); by
W -> -W this is the same as min(nn(W), nn(-W)) = alpha(G) for some W (PROOF.md, section 1).

What is checked, with integers only:
 1. Not attained. For each graph G in "not_attained": every principal minor det W[S] on the listed
    vertex sets S is expanded over all permutations, with one symbol for each edge of G; it is a
    single monomial; every edge in it is critical in G (deleting it raises alpha), so has nonzero
    weight; alpha(G[S]) = alpha(G) = a, so det W[S] must have sign (-1)^(|S|-a); and the product of
    the monomials is a square times a number of the wrong sign.
 2. Attained. Each connected alpha-critical graph in "critical" that is not in "not_attained" has
    an integer weight matrix with nn(W) = alpha. nn is read off the characteristic polynomial,
    all of whose roots are real, by Descartes' rule, which is then exact.
 3. The list "critical" is complete for orders 1..10: all connected alpha-critical graphs of these
    orders are generated here (function critical_graphs) and compared up to isomorphism.
    For order 11 each listed graph is checked to be connected, alpha-critical and listed once, and
    there must be 573 of them, so none can be dropped unseen. That 573 is the right number comes from
    the computations in RESULT.md: THAT THE LIST IS COMPLETE IS NOT CHECKED, unless --order-11 is
    given, which CI does not do.
 4. Above the critical graphs of order 11. For each alpha-critical G in "not_attained", each
    non-edge e with alpha(G + e) = alpha(G): G + e is in "not_attained" (up to isomorphism) or has
    a weight matrix; the same is done for each such G + e, until nothing is left.
 5. Hermitian. Each graph in "not_attained" has a Hermitian weight matrix over the Gaussian
    integers with nn(W) = alpha, checked on the real symmetric matrix of twice the order.

Exit 0 only if everything checks. No code from this folder is imported.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"least_order", "order_11_exceptions", "hermitian_up_to_order", "critical", "not_attained", "one_edge_more", "hermitian"}
FULL_ORDER = 10  # orders up to this one are generated on every run
ORDER_11_COUNT = 573  # connected alpha-critical graphs of order 11: found outside CI (RESULT.md), not derived by a plain run


class Reject(Exception):
    """The input does not show what it should."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Reject(message)


# Graphs: a list of neighbour bitmasks ----------------------------------------------------


def decode(text: object) -> list[int]:
    need(isinstance(text, str) and len(text) > 0, "graph6 string expected")
    need(all(63 <= ord(c) <= 126 for c in text), f"bad graph6 {text!r}")
    n = ord(text[0]) - 63
    need(1 <= n <= 11, f"order {n} is outside 1..11")
    need(len(text) == 1 + (n * (n - 1) // 2 + 5) // 6, f"graph6 {text!r} has the wrong length")
    bits = [(ord(c) - 63) >> k & 1 for c in text[1:] for k in (5, 4, 3, 2, 1, 0)]
    pairs = [(i, j) for j in range(n) for i in range(j)]
    need(not any(bits[len(pairs):]), f"graph6 {text!r} has nonzero padding")
    rows = [0] * n
    for (i, j), bit in zip(pairs, bits):
        if bit:
            rows[i] |= 1 << j
            rows[j] |= 1 << i
    return rows


def edges(rows: list[int]) -> list[tuple[int, int]]:
    """Edges ij with i < j, in graph6 order: this is the order of every weight list."""
    return [(i, j) for j in range(len(rows)) for i in range(j) if rows[i] >> j & 1]


def with_edge(rows: list[int], i: int, j: int) -> list[int]:
    new = list(rows)
    new[i] ^= 1 << j
    new[j] ^= 1 << i
    return new


def alpha(rows: list[int], inside: int, memo: dict[int, int]) -> int:
    """Size of a largest independent set inside the vertex set `inside` (memo = {0: 0})."""
    known = memo.get(inside)
    if known is None:
        v = inside.bit_length() - 1
        rest = inside & ~(1 << v)
        known = alpha(rows, rest, memo)
        if rows[v] & rest:
            known = max(known, 1 + alpha(rows, rest & ~rows[v], memo))
        else:
            known += 1
        memo[inside] = known
    return known


def alpha_of(rows: list[int], inside: int | None = None) -> int:
    return alpha(rows, (1 << len(rows)) - 1 if inside is None else inside, {0: 0})


def connected(rows: list[int]) -> bool:
    seen, old = 1, 0
    while seen != old:
        old = seen
        for v in range(len(rows)):
            if old >> v & 1:
                seen |= rows[v]
    return seen == (1 << len(rows)) - 1


def is_critical_edge(rows: list[int], i: int, j: int) -> bool:
    return alpha_of(with_edge(rows, i, j)) > alpha_of(rows)


def is_critical(rows: list[int]) -> bool:
    return all(is_critical_edge(rows, i, j) for i, j in edges(rows))


def canonical(rows: list[int]) -> tuple[int, int]:
    """(order, code), equal for two graphs exactly when they are isomorphic: the largest adjacency
    code over the leaves of a search tree (colour refinement, then individualise one vertex of the
    first smallest cell). The tree depends only on the isomorphism class, and a leaf names all the
    vertices, so equal codes give an isomorphism. Of vertices of a cell with the same neighbours
    outside the pair only one is tried: swapping them is an automorphism that fixes the colours."""
    n = len(rows)
    near = [[j for j in range(n) if rows[i] >> j & 1] for i in range(n)]
    best = -1

    def refine(colour: list[int]) -> tuple[list[int], int]:
        count = len(set(colour))
        while True:
            keys = [(colour[i], tuple(sorted([colour[j] for j in near[i]]))) for i in range(n)]
            rank = {key: r for r, key in enumerate(sorted(set(keys)))}
            colour = [rank[key] for key in keys]
            if len(rank) == count:
                return colour, count
            count = len(rank)

    def visit(colour: list[int]) -> None:
        nonlocal best
        colour, count = refine(colour)
        if count == n:
            code = 0
            for i in range(n):
                ci = colour[i]
                for j in near[i]:
                    if colour[j] < ci:
                        code |= 1 << (ci * (ci - 1) // 2 + colour[j])
            best = max(best, code)
            return
        cells: dict[int, list[int]] = {}
        for i, c in enumerate(colour):
            cells.setdefault(c, []).append(i)
        chosen = min((c for c in cells if len(cells[c]) > 1), key=lambda c: (len(cells[c]), c))
        tried: list[int] = []
        for v in cells[chosen]:
            if any(rows[v] & ~(1 << u) == rows[u] & ~(1 << v) for u in tried):
                continue
            tried.append(v)
            visit([2 * c + (c == chosen and i != v) for i, c in enumerate(colour)])

    visit([0] * n)
    return n, best


# All alpha-critical graphs of one order ---------------------------------------------------


def children(rows: list[int], a: int, missing: int):
    """All N such that `rows` plus a vertex v with neighbourhood N has v of largest degree and
    lies in class(a, missing), defined in critical_graphs."""
    n = len(rows)
    full = (1 << n) - 1
    memo = {0: 0}
    old_alpha = alpha(rows, full, memo)
    degree = [r.bit_count() for r in rows]
    top = max(degree)
    least = a if missing == 0 else a + 1 - missing
    wanted = a + 1 - missing
    tight = []  # edges xy that need v in their set
    for i, j in edges(rows):
        rest = full & ~(rows[i] | rows[j])
        size = 2 + alpha(rows, rest, memo)
        if size < wanted - 1:
            return
        if size == wanted - 1:
            tight.append((1 << i | 1 << j, rest))
    for N in range(1 << n):
        k = N.bit_count()
        if k < top or any(N >> i & 1 and degree[i] >= k for i in range(n)):
            continue
        outside = full & ~N
        new_alpha = max(old_alpha, 1 + alpha(rows, outside, memo))
        if not least <= new_alpha <= a:
            continue
        if any(ends & N or 3 + alpha(rows, rest & ~N, memo) < wanted for ends, rest in tight):
            continue
        if any(N >> i & 1 and 2 + alpha(rows, outside & ~rows[i], memo) < wanted for i in range(n)):
            continue
        yield N


def critical_graphs(n: int) -> dict[tuple[int, int], list[int]]:
    """All connected alpha-critical graphs of order n >= 2, by canonical code.

    Fix a. Let class(a, m) hold the graphs P with alpha(P) = a if m = 0, and with
    a + 1 - m <= alpha(P) <= a if m >= 1, in which every edge xy lies in a vertex set of size >= a + 1 - m that spans no edge but
    xy. class(a, 0) is the set of alpha-critical graphs with alpha = a. If P is in class(a, m) and
    v is a vertex of P, then P - v is in class(a, m + 1): alpha and the sizes of those sets drop by
    at most one, and for m = 0 the bound a on alpha(P - v) asked by class(a, 1) holds when v is
    not isolated, which is so for connected graphs of order >= 2 (some edge vx is critical, and an
    independent set of size a + 1 of P - vx minus v is an independent set of P - v).
    So every connected graph of class(a, 0) of order n is reached from the graph of order 1 by
    adding vertices one at a time, each of largest degree in the graph it completes, through
    class(a, n - k) at order k."""
    found = {}
    for a in range(1, n + 1):
        level = [[0]] if 1 >= a + 1 - (n - 1) else []
        for order in range(2, n + 1):
            following: dict[tuple[int, int], list[int]] = {}
            for rows in level:
                for N in children(rows, a, n - order):
                    grown = [r | (N >> i & 1) << order - 1 for i, r in enumerate(rows)] + [N]
                    following.setdefault(canonical(grown), grown)
            level = list(following.values())
        found.update({canonical(rows): rows for rows in level if connected(rows)})
    return found


# Weight matrices --------------------------------------------------------------------------


def nonnegative_eigenvalues(M: list[list[int]]) -> int:
    """Number of eigenvalues >= 0 of an integer symmetric matrix: the zero roots of the
    characteristic polynomial plus its sign changes (Descartes; exact, as all roots are real).
    Coefficients by Faddeev and LeVerrier; every division by k is exact."""
    n = len(M)
    need(all(M[i][j] == M[j][i] for i in range(n) for j in range(i)), "matrix is not symmetric")
    coefficients = [1]
    B = [[0] * n for _ in range(n)]
    for k in range(1, n + 1):
        for i in range(n):
            B[i][i] += coefficients[-1]
        columns = list(zip(*B))
        B = [[sum(x * y for x, y in zip(row, column) if x) for column in columns] for row in M]
        trace = sum(B[i][i] for i in range(n))
        need(trace % k == 0, "inexact division in the characteristic polynomial")
        coefficients.append(-(trace // k))
    zeros = 0
    while coefficients[-1 - zeros] == 0:
        zeros += 1
    signs = [c > 0 for c in coefficients if c]
    return zeros + sum(s != t for s, t in zip(signs, signs[1:]))


def integers(values: object, length: int) -> list[int]:
    need(isinstance(values, list) and all(type(x) is int for x in values), "weights must be a list of integers")
    need(len(values) == length, f"{len(values)} weights for {length} edges")
    return values


def real_matrix_attains(rows: list[int], weights: object) -> bool:
    n, pairs = len(rows), edges(rows)
    M = [[0] * n for _ in range(n)]
    for (i, j), w in zip(pairs, integers(weights, len(pairs))):
        M[i][j] = M[j][i] = w
    return nonnegative_eigenvalues(M) == alpha_of(rows)


def hermitian_matrix_attains(rows: list[int], real: object, imaginary: object) -> bool:
    """W = X + iY Hermitian has the eigenvalues of [[X, -Y], [Y, X]], each counted twice there."""
    n, pairs = len(rows), edges(rows)
    M = [[0] * (2 * n) for _ in range(2 * n)]
    for (i, j), x, y in zip(pairs, integers(real, len(pairs)), integers(imaginary, len(pairs))):
        for r, s, value in ((i, j, x), (n + i, n + j, x), (n + i, j, y), (n + j, i, -y)):
            M[r][s] = M[s][r] = value
    return nonnegative_eigenvalues(M) == 2 * alpha_of(rows)


# Graphs that do not attain the bound ------------------------------------------------------


def minor(rows: list[int], S: list[int]) -> dict[tuple[tuple[int, int], ...], int]:
    """det W[S] as a polynomial, {sorted tuple of edges with repetition: coefficient}, by the
    sum over all permutations of S."""
    k = len(S)
    total: dict[tuple[tuple[int, int], ...], int] = {}

    def place(r: int, used: int, sign: int, factors: list[tuple[int, int]]) -> None:
        if r == k:
            key = tuple(sorted(factors))
            total[key] = total.get(key, 0) + sign
            return
        for c in range(k):
            if not used >> c & 1 and rows[S[r]] >> S[c] & 1:
                larger = (used >> c + 1).bit_count()  # inversions with the rows above
                edge = (min(S[r], S[c]), max(S[r], S[c]))
                place(r + 1, used | 1 << c, -sign if larger & 1 else sign, [*factors, edge])

    place(0, 0, 1, [])
    return {key: c for key, c in total.items() if c}


def show_not_attained(name: str, rows: list[int], sets: object) -> None:
    n, a = len(rows), alpha_of(rows)
    need(isinstance(sets, list) and len(sets) > 0, f"{name}: no vertex sets")
    exponents: dict[tuple[int, int], int] = {}
    found = forced = 1
    for S in sets:
        need(isinstance(S, list) and all(type(v) is int and 0 <= v < n for v in S), f"{name}: bad vertex set")
        need(len(set(S)) == len(S) > 0, f"{name}: repeated vertex or empty set")
        need(alpha_of(rows, sum(1 << v for v in S)) == a, f"{name}: alpha of the set {S} is not {a}")
        polynomial = minor(rows, S)
        need(len(polynomial) == 1, f"{name}: the minor on {S} is not a single monomial")
        ((monomial, coefficient),) = polynomial.items()
        for i, j in set(monomial):
            need(is_critical_edge(rows, i, j), f"{name}: edge {i},{j} is not critical, its weight may be 0")
        for e in monomial:
            exponents[e] = exponents.get(e, 0) + 1
        found *= 1 if coefficient > 0 else -1
        forced *= -1 if (len(S) - a) & 1 else 1
    need(all(x % 2 == 0 for x in exponents.values()), f"{name}: the product of the minors is not a square")
    need(found != forced, f"{name}: the signs of the minors do not conflict")


# The record -------------------------------------------------------------------------------


def entries(data: dict, key: str, keys: set[str]) -> list[dict]:
    rows = data[key]
    need(isinstance(rows, list) and len(rows) > 0, f"{key} must be a non-empty list")
    need(all(isinstance(r, dict) and set(r) == keys for r in rows), f"{key}: entries need the keys {sorted(keys)}")
    return rows


def check(data: object, full_order: int = FULL_ORDER) -> list[str]:
    need(isinstance(data, dict) and set(data) == KEYS, f"expected the keys {sorted(KEYS)}")
    values = [data[key] for key in ("least_order", "order_11_exceptions", "hermitian_up_to_order")]
    need(all(type(x) is int for x in values), "values must be integers")

    # 1. graphs that no real weight matrix serves
    bad: dict[tuple[int, int], list[int]] = {}
    for entry in entries(data, "not_attained", {"g6", "sets"}):
        rows = decode(entry["g6"])
        code = canonical(rows)
        need(code not in bad, f"{entry['g6']} is listed twice under not_attained")
        show_not_attained(entry["g6"], rows, entry["sets"])
        bad[code] = rows
    need(min(n for n, _ in bad) == data["least_order"], "least_order is not the least order under not_attained")
    need(data["least_order"] == 11, "this script generates the graphs below order 11 only")
    need(len(bad) == data["order_11_exceptions"], "order_11_exceptions is not the length of not_attained")

    # 2. weight matrices for the critical graphs
    listed: dict[int, set[tuple[int, int]]] = {}
    for entry in entries(data, "critical", {"g6", "alpha", "w"}):
        name, rows = entry["g6"], decode(entry["g6"])
        code = canonical(rows)
        need(code not in listed.setdefault(len(rows), set()), f"{name} is listed twice under critical")
        need(type(entry["alpha"]) is int and alpha_of(rows) == entry["alpha"], f"{name}: wrong alpha")
        need(connected(rows) and is_critical(rows), f"{name} is not a connected alpha-critical graph")
        if entry["w"] is None:
            need(code in bad, f"{name} has no weight matrix and is not under not_attained")
        else:
            need(real_matrix_attains(rows, entry["w"]), f"{name}: the matrix does not attain the bound")
        listed[len(rows)].add(code)

    # 4. graphs above the critical exceptions
    more = {}
    for entry in entries(data, "one_edge_more", {"g6", "w"}):
        rows = decode(entry["g6"])
        need(real_matrix_attains(rows, entry["w"]), f"{entry['g6']}: the matrix does not attain the bound")
        more[canonical(rows)] = rows
    queue = [rows for code, rows in bad.items() if is_critical(rows)]
    reached = {canonical(rows) for rows in queue}
    need(all(connected(rows) and canonical(rows) in listed.get(11, ()) for rows in queue), "critical list lacks an exception")
    used = set()
    while queue:
        rows = queue.pop()
        a = alpha_of(rows)
        for i, j in itertools.combinations(range(len(rows)), 2):
            if rows[i] >> j & 1:
                continue
            above = with_edge(rows, i, j)
            if alpha_of(above) != a:
                continue
            code = canonical(above)
            if code in bad:
                if code not in reached:
                    reached.add(code)
                    queue.append(above)
            else:
                need(code in more, f"no matrix for a graph of not_attained plus the edge {i},{j}")
                used.add(code)
    need(reached == set(bad), "a graph under not_attained is not reached from the critical ones")
    need(used == set(more), "one_edge_more holds a graph that is not needed")

    # 5. Hermitian matrices
    hermitian = set()
    for entry in entries(data, "hermitian", {"g6", "re", "im"}):
        rows = decode(entry["g6"])
        need(hermitian_matrix_attains(rows, entry["re"], entry["im"]), f"{entry['g6']}: the Hermitian matrix fails")
        hermitian.add(canonical(rows))
    need(hermitian == set(bad), "the Hermitian matrices are not for the graphs under not_attained")

    need(data["hermitian_up_to_order"] == max(listed), "hermitian_up_to_order is not the largest order listed")

    # 3. completeness: for order 11 only the number, for orders up to 10 in full; the slow part, so last
    found = len(listed.get(11, ()))
    need(found == ORDER_11_COUNT, f"order 11: {found} critical graphs listed, {ORDER_11_COUNT} expected (count from RESULT.md)")
    need(listed.get(1) == {canonical([0])}, "order 1: the one-vertex graph is missing")
    counts = [1]
    for n in range(2, full_order + 1):
        generated = set(critical_graphs(n))
        need(generated == listed.get(n), f"order {n}: the list differs from the {len(generated)} graphs generated here")
        counts.append(len(generated))
    return [
        f"ok: connected alpha-critical graphs of order 1..{FULL_ORDER}: {counts[:FULL_ORDER]}, each with a real "
        "weight matrix",
        f"ok: order 11: {len(listed[11])} listed (completeness {'checked' if full_order > 10 else 'NOT checked here'}), "
        f"{sum(code in listed[11] for code in bad)} of them without one",
        f"ok: {len(bad)} graphs shown to have no real weight matrix with nn(W) = alpha, each has a Hermitian one",
        f"ok: {len(more)} graphs one edge above these have a real weight matrix",
        "CLAIM: least order of a graph whose inertia bound is attained by no real symmetric weight matrix = "
        f"{data['least_order']}",
    ]


def no_float(text: str) -> None:
    raise Reject(f"float {text} in the input")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    full_order = 11 if "--order-11" in args else FULL_ORDER
    paths = [a for a in args if a != "--order-11"]
    path = Path(paths[0]) if paths else RECORDED
    try:
        data = json.loads(path.read_text(encoding="utf-8"), parse_float=no_float, parse_constant=no_float)
        lines = check(data, full_order)
    except (Reject, OSError, ValueError, RecursionError) as error:
        print(f"FAIL: {error}")
        return 1
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
