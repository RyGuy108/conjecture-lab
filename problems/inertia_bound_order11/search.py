"""Build result.json for inertia_bound_order11: weight matrices for the alpha-critical graphs.

    uv run python problems/inertia_bound_order11/search.py [OUT.json]     # about 5 minutes on one core

Input: critical_graphs.g6, all connected alpha-critical graphs of orders 1..11, one per line. It is
made by nauty's geng and critical_cover.c (RESULT.md gives the commands and the second program,
critical_extend.c, that finds the same graphs another way).

Method for one graph with alpha = a: start from random edge weights; lower every eigenvalue that is
not among the a largest to at most -d; put zeros back on the diagonal and the non-edges; repeat
until the (a+1)-th largest eigenvalue is negative; scale, round to integers, and test the integer
matrix exactly. The floating-point part only proposes matrices; verify.py checks them again.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import networkx as nx
import numpy as np

HERE = Path(__file__).resolve().parent
SCALES = [*range(1, 13), 15, 20, 30, 50, 100, 300, 1000]


def alpha(G: nx.Graph) -> int:
    return max(len(c) for c in nx.find_cliques(nx.complement(G)))


def pairs(G: nx.Graph) -> list[tuple[int, int]]:
    """Edges in graph6 order."""
    return [(i, j) for j in range(len(G)) for i in range(j) if G.has_edge(i, j)]


def exact_nonnegative(M: list[list[int]]) -> int:
    """Eigenvalues >= 0 of an integer symmetric matrix, by fraction-free congruence steps."""
    M = [list(r) for r in M]
    count = 0
    while M:
        n = len(M)
        p = next((i for i in range(n) if M[i][i]), None)
        if p is None:
            hit = next(((i, j) for i in range(n) for j in range(i) if M[i][j]), None)
            if hit is None:
                return count + n
            i, j = hit
            M[i] = [x + y for x, y in zip(M[i], M[j])]
            for row in M:
                row[i] += row[j]
            p = i
        d = M[p][p]
        count += d > 0
        rest = [i for i in range(n) if i != p]
        # d * (Schur complement) scaled by |d|, so that signs are kept
        s = 1 if d > 0 else -1
        M = [[s * (d * M[i][j] - M[i][p] * M[p][j]) for j in rest] for i in rest]
        g = np.gcd.reduce(np.array([abs(x) for r in M for x in r] or [1], dtype=object))
        if g > 1:
            M = [[x // int(g) for x in r] for r in M]
    return count


def find(G: nx.Graph, rng: np.random.Generator, restarts: int, hermitian: bool = False):
    n, E, a = len(G), pairs(G), alpha(G)
    if not E:
        return []
    I, J = np.array(E).T
    for _ in range(restarts):
        w = rng.normal(size=len(E)) + (1j * rng.normal(size=len(E)) if hermitian else 0)
        for _ in range(600):
            w = w / np.sqrt((abs(w) ** 2).mean())
            W = np.zeros((n, n), complex if hermitian else float)
            W[I, J] = w
            W[J, I] = np.conj(w)
            values, V = np.linalg.eigh(W)
            top = values[n - 1 - a]
            if top < -0.12:
                break
            low = values[: n - a]
            P = V[:, : n - a]
            w = w + 1.7 * ((P * (np.minimum(low, -0.3) - low)) @ P.conj().T)[I, J]
        if top > -1e-3:
            continue
        w = w / abs(w).max()
        for scale in SCALES:
            x = [int(v) for v in np.rint(w.real * scale)]
            if not hermitian:
                M = [[0] * n for _ in range(n)]
                for (i, j), v in zip(E, x):
                    M[i][j] = M[j][i] = v
                if exact_nonnegative(M) == a:
                    return x
                continue
            y = [int(v) for v in np.rint(w.imag * scale)]
            M = [[0] * (2 * n) for _ in range(2 * n)]
            for (i, j), u, v in zip(E, x, y):
                for r, s, z in ((i, j, u), (n + i, n + j, u), (n + i, j, v), (n + j, i, -v)):
                    M[r][s] = M[s][r] = z
            if exact_nonnegative(M) == 2 * a:
                return x, y
    return None


def g6(G: nx.Graph) -> str:
    assert list(G) == list(range(len(G)))  # networkx writes the vertices in the order they were added
    return nx.to_graph6_bytes(G, header=False).decode().strip()


def exceptions() -> list[tuple[nx.Graph, list[list[int]]]]:
    """The three graphs of PROOF.md with the vertex sets of its minors."""
    H = nx.empty_graph(11)  # Groetzsch graph: rim i, copies 5 + i, apex 10
    for i in range(5):
        j = (i + 1) % 5
        H.add_edges_from([(i, j), (i, 5 + j), (j, 5 + i), (5 + i, 10)])
    first = nx.complement(H)
    sets = [[0, 1, 2, 3, 4]] + [sorted([i, (i + 2) % 5, 10, 5 + (i + 1) % 5, (i + 1) % 5]) for i in range(5)]
    second = nx.from_graph6_bytes(b"JA]E`IqrAm?")
    third = second.copy()
    third.add_edge(3, 7)
    four = [[0, 1, 2, 3, 5, 7, 8], [0, 1, 2, 4, 8, 9, 10], [0, 2, 4, 5, 6, 7, 9], [0, 1, 2, 3, 4, 5, 9]]
    return [(first, sets), (second, four), (third, four)]


def main(out: Path) -> None:
    rng = np.random.default_rng(20261224)
    special = exceptions()

    def exceptional(G: nx.Graph) -> bool:
        return any(G.size() == X.size() and nx.is_isomorphic(G, X) for X, _ in special)

    critical = []
    for line in (HERE / "critical_graphs.g6").read_text().split():
        G = nx.from_graph6_bytes(line.encode())
        w = None if len(G) == 11 and exceptional(G) else find(G, rng, 20000)
        if w is None and not exceptional(G):
            print("NO MATRIX FOUND", line, flush=True)
        critical.append({"g6": line, "alpha": alpha(G), "w": w})
    more: list[nx.Graph] = []
    for X, _ in special:
        for e in nx.non_edges(X):
            Y = X.copy()
            Y.add_edge(*e)
            if alpha(Y) == alpha(X) and not exceptional(Y):
                if not any(Y.size() == Z.size() and nx.is_isomorphic(Y, Z) for Z in more):
                    more.append(Y)
    result = {
        "least_order": 11,
        "order_11_exceptions": len(special),
        "hermitian_up_to_order": 11,
        "not_attained": [{"g6": g6(X), "sets": S} for X, S in special],
        "critical": critical,
        "one_edge_more": [{"g6": g6(Y), "w": find(Y, rng, 20000)} for Y in more],
        "hermitian": [],
    }
    for X, _ in special:
        x, y = find(X, rng, 20000, hermitian=True)
        result["hermitian"].append({"g6": g6(X), "re": x, "im": y})
    lines = []
    for key, value in result.items():
        if isinstance(value, list):
            rows = ",\n".join("  " + json.dumps(v, separators=(",", ":")) for v in value)
            lines.append(f"{json.dumps(key)}: [\n{rows}\n]")
        else:
            lines.append(f"{json.dumps(key)}: {value}")
    out.write_text("{\n" + ",\n".join(lines) + "\n}\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "result.json")
