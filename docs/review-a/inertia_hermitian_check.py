"""Reviewer's own check of problems/inertia_hermitian_alpha2 (account A).

    python3 docs/review-a/inertia_hermitian_check.py            # about a minute, needs g++ and numpy; exact parts use integers only
    python3 docs/review-a/inertia_hermitian_check.py --order15  # also the 5036 graphs on 15 vertices

Imports nothing from problems/; reads result.json and order15.json.gz there.

  A. (exact) The maximal triangle-free graphs on 2 to 14 vertices from inertia_hermitian_mtf.cpp; every recorded graph is the complement of one, each once.
  B. (exact) Each recorded W is a Hermitian weight matrix of its graph and Z Z* - W is positive definite, by elimination in the n x n matrix
     over the Gaussian integers (the folder's two programs use the real matrix of order 2n).
  C. (floats) nn(W) = 2 for each recorded W from its eigenvalues, a second way to see what Lemma 1 gives.
  D. (exact) The Clebsch graph: 5-regular, triangle-free, A^2 + 2A - 3I = 2J; the graph on 15 vertices: P, Q and the two determinants of Proposition 3.
  E. (floats) Lemmas 4 and 5 and Theorem 2 on random weight matrices for six regular graphs, among them the Clebsch graph: the normalisation,
     both comparisons of section 5.2 before they are added, (2), (1), and the strict bound for nn(W).
"""

from __future__ import annotations

import gzip
import json
import subprocess
import sys
import tempfile
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parents[1] / "problems" / "inertia_hermitian_alpha2"
bad = 0


def report(ok: bool, text: str) -> None:
    global bad
    bad += not ok
    print(("ok   " if ok else "FAIL ") + text, flush=True)


def decode(text: str) -> list[set[int]]:
    n = ord(text[0]) - 63
    bits = "".join(f"{ord(c) - 63:06b}" for c in text[1:])
    g: list[set[int]] = [set() for _ in range(n)]
    for k, (i, j) in enumerate((i, j) for j in range(n) for i in range(j)):
        if bits[k] == "1":
            g[i].add(j)
            g[j].add(i)
    return g


def complement(g: list[set[int]]) -> list[set[int]]:
    return [set(range(len(g))) - s - {v} for v, s in enumerate(g)]


def shape(g: list[set[int]]) -> tuple:
    c: list = [len(s) for s in g]
    for _ in range(4):
        c = [hash((c[v], tuple(sorted(c[w] for w in g[v])))) for v in range(len(g))]
    return tuple(c)


def isomorphic(g: list[set[int]], cg: tuple, h: list[set[int]], ch: tuple) -> bool:
    n = len(g)
    order: list[int] = []
    while len(order) < n:
        order.append(min((v for v in range(n) if v not in order), key=lambda v: (-len(g[v] & set(order)), cg.count(cg[v]))))
    image: dict[int, int] = {}

    def extend(i: int) -> bool:
        if i == n:
            return True
        v = order[i]
        for w in range(n):
            if ch[w] == cg[v] and w not in image.values() and all((u in g[v]) == (image[u] in h[w]) for u in image):
                image[v] = w
                if extend(i + 1):
                    return True
                del image[v]
        return False

    return extend(0)


def times(x: tuple[int, int], y: tuple[int, int]) -> tuple[int, int]:
    return x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0]


def positive_definite(m: list[list[tuple[int, int]]]) -> bool:
    """Hermitian over Z[i]: all leading principal minors > 0. After step k the entries are minors, and each division is exact."""
    m = [row[:] for row in m]
    last = 1
    for k in range(len(m)):
        pivot, imaginary = m[k][k]
        if imaginary or pivot <= 0:
            return False
        for i in range(k + 1, len(m)):
            for j in range(k + 1, len(m)):
                p = times(m[i][k], m[k][j])
                new = m[i][j][0] * pivot - p[0], m[i][j][1] * pivot - p[1]
                if new[0] % last or new[1] % last:
                    raise ArithmeticError("a division is not exact")
                m[i][j] = new[0] // last, new[1] // last
        last = pivot
    return True


def certificate(g: list[set[int]], z: list, w: list) -> tuple[bool, int]:
    n = len(g)
    weight = {}
    for i, j, a, b in w:
        if not (0 <= i < j < n and j in g[i] and (i, j) not in weight and type(a) is type(b) is int):
            return False, -1
        weight[i, j], weight[j, i] = (a, b), (a, -b)
    rows = [((a, b), (c, d)) for a, b, c, d in z]
    y = []
    for i in range(n):
        y.append([])
        for j in range(n):
            s, t = (times(rows[i][k], (rows[j][k][0], -rows[j][k][1])) for k in (0, 1))
            v = weight.get((i, j), (0, 0))
            y[i].append((s[0] + t[0] - v[0], s[1] + t[1] - v[1]))
    numeric = np.zeros((n, n), complex)
    for (i, j), (a, b) in weight.items():
        numeric[i, j] = complex(a, b)
    values = np.linalg.eigvalsh(numeric)
    return len(rows) == n and positive_definite(y), int((values > -1e-9 * max(1.0, abs(values).max())).sum())


def lists(top: int) -> list[list[set[int]]]:
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["g++", "-O2", "-std=c++17", "-o", f"{tmp}/mtf", HERE / "inertia_hermitian_mtf.cpp"], check=True)
        return [decode(line) for line in subprocess.run([f"{tmp}/mtf", str(top)], check=True, stdout=subprocess.PIPE, text=True).stdout.split()]


def same_classes(recorded: list[list[set[int]]], generated: list[list[set[int]]]) -> bool:
    """A bijection up to isomorphism; the generated graphs are pairwise non-isomorphic if the counts agree with the published ones."""
    buckets: dict[tuple, list] = {}
    for g in generated:
        c = shape(g)
        buckets.setdefault(tuple(sorted(c)), []).append((g, c, []))
    for g in recorded:
        c = shape(g)
        hit = [entry for entry in buckets.get(tuple(sorted(c)), []) if isomorphic(g, c, entry[0], entry[1])]
        if len(hit) != 1:
            return False
        hit[0][2].append(1)
    return len(recorded) == len(generated) and all(len(e[2]) == 1 for b in buckets.values() for e in b)


def determinant(m: list[list[int]]) -> int:
    m = [row[:] for row in m]
    sign, last = 1, 1
    for k in range(len(m)):
        r = next((r for r in range(k, len(m)) if m[r][k]), None)
        if r is None:
            return 0
        if r != k:
            m[k], m[r], sign = m[r], m[k], -sign
        for i in range(k + 1, len(m)):
            for j in range(k + 1, len(m)):
                m[i][j] = (m[i][j] * m[k][k] - m[i][k] * m[k][j]) // last
        last = m[k][k]
    return sign * last


CLEBSCH = [{x ^ d for d in (1, 2, 4, 8, 15)} for x in range(16)]


def part_d() -> None:
    a = [[int(j in CLEBSCH[i]) for j in range(16)] for i in range(16)]
    square = [[sum(a[i][k] * a[k][j] for k in range(16)) for j in range(16)] for i in range(16)]
    ok = all(square[i][j] + 2 * a[i][j] - 3 * (i == j) == 2 for i in range(16) for j in range(16))
    ok = ok and all(len(s) == 5 for s in CLEBSCH) and not any(CLEBSCH[i] & CLEBSCH[j] for i in range(16) for j in CLEBSCH[i])
    report(ok, "D. the Clebsch graph is 5-regular and triangle-free with A^2 + 2A - 3I = 2J")
    keep = range(1, 16)
    full = complement(CLEBSCH)
    p = [v for v in keep if v in full[0]]
    q = [v for v in keep if v not in full[0]]
    ok = len(p) == 10 and len(q) == 5 and all(y in full[x] for x, y in combinations(q, 2))
    d15 = determinant([[int(j in full[i]) for j in keep] for i in keep])
    d5 = determinant([[int(j in full[i]) for j in q] for i in q])
    report(ok and d15 != 0 and d5 == 4, f"D. 15 vertices: |P| = 10, Q is a clique on 5 vertices, det A(G_15) = {d15}, det A(K_5) = {d5}")


def regular_graphs() -> dict[str, list[set[int]]]:
    pairs = list(combinations(range(5), 2))
    return {
        "Clebsch": CLEBSCH,
        "C_5": [{(i + 1) % 5, (i - 1) % 5} for i in range(5)],
        "Petersen": [{j for j, y in enumerate(pairs) if not set(x) & set(y)} for x in pairs],
        "5 K_2": [{i ^ 1} for i in range(10)],
        "Paley 13": [{(i + s) % 13 for s in (1, 3, 4, 9, 10, 12)} for i in range(13)],
        "cube Q_4": [{i ^ (1 << k) for k in range(4)} for i in range(16)],
    }


def part_e() -> None:
    rng = np.random.default_rng(15)
    for name, gamma in regular_graphs().items():
        n = len(gamma)
        f = np.array([[float(j in gamma[i]) for j in range(n)] for i in range(n)])
        values = np.sort(np.linalg.eigvalsh(f))[::-1]
        d, second, least = values[0], values[1], values[-1]
        a, b, c, r = least, second, (d - least) / n, (d - second) / n
        one, eye = np.ones((n, n)), np.eye(n)
        low = lambda m: float(np.linalg.eigvalsh(m)[0])
        ok = low(f - a * eye - c * one) > -1e-9 and low(b * eye + r * one - f) > -1e-9
        ranks, margin = Counter(), 9.0
        for trial in range(30):
            w = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)) * (trial % 3 > 0)
            w = (w + w.conj().T) * (1 - f - eye)
            if trial % 2:  # push the number of eigenvalues >= 0 down: a rank 2 or 3 matrix minus a multiple of I, cut to the graph
                z = rng.normal(size=(n, 2 + trial % 4 // 2)) + 1j * rng.normal(size=(n, 2 + trial % 4 // 2))
                w = (z @ z.conj().T) * (1 - f - eye)
            mu = np.linalg.eigvalsh(w)
            count = int((mu >= 0).sum())
            eps = 0.5 * min(-mu[mu < 0])
            s = np.ones(n)
            for _ in range(20000):
                h = (w + eps * eye) * np.outer(s, s)
                lam, v = np.linalg.eigh(h)
                plus = (v * np.where(lam > 0, lam, 0)) @ v.conj().T
                diagonal = plus.diagonal().real
                g = np.exp(np.log(diagonal).mean())
                if abs(diagonal / g - 1).max() < 1e-10:
                    break
                s = s * np.sqrt(g / diagonal)
            bm, bp = h / (2 * g), plus / (2 * g)
            bn = bp - bm
            delta = bm.diagonal().real
            first = (f - a * eye - c * one) * bp
            other = (b * eye + r * one - f) * bn
            two = (b - a) / 2 * eye - b * np.diag(delta) - c * bp + r * bn
            lam, v = np.linalg.eigh(bp)
            rho, u = lam[-1], v[:, -1]
            rank = int((lam > 1e-7).sum())
            ok = ok and abs(bp.diagonal().real - 0.5).max() < 1e-8 and rank == count and delta.min() > 0
            ok = ok and low(first) > -1e-7 and low(other) > -1e-7 and abs(first + other - two).max() < 1e-7 and low(two) > -1e-7
            ok = ok and c * rho <= (b - a) / 2 - b * float((delta * abs(u) ** 2).sum()) + 1e-7 and rank * rho >= n / 2 - 1e-7
            ok = ok and (second < 1e-9 or count > (d - least) / (second - least) + 1e-9)
            ranks[count] += 1
            margin = min(margin, (b - a) / 2 - c * rho)
        report(ok, f"E. {name}: bound {(d - least) / (second - least):.4f}, nn(W) seen {dict(sorted(ranks.items()))}, least (b - a)/2 - c rho = {margin:.4f}")


def main() -> int:
    more = "--order15" in sys.argv[1:]
    generated = lists(15 if more else 14)
    counts = Counter(map(len, generated))
    published = [1, 1, 2, 3, 4, 6, 10, 16, 31, 61, 147, 392, 1274] + ([5036] if more else [])
    report([counts[n] for n in range(2, 2 + len(published))] == published, f"A. maximal triangle-free graphs on 2, 3, ... vertices: {published}")
    record = json.loads((FOLDER / "result.json").read_text())
    batches = [("2 to 14", record["graphs"], [g for g in generated if len(g) <= 14], 0)]
    if more:
        big = json.loads(gzip.decompress((FOLDER / "order15.json.gz").read_bytes()))
        batches.append(("15", big["graphs"], [g for g in generated if len(g) == 15], 1))
    for label, items, targets, missing in batches:
        graphs = [decode(x["graph"]) for x in items]
        without = [decode(x) for x in big["without_matrix"]] if missing else []
        report(len(without) == missing and same_classes([complement(g) for g in graphs + without], targets),
               f"A. {label} vertices: the {len(graphs)} graphs with a matrix" + (" and the one without" if missing else "") + " are the complements, each once")
        results = [certificate(g, x["z"], x["w"]) for g, x in zip(graphs, items)]
        report(all(r[0] for r in results), f"B. {label} vertices: {len(results)} matrices Z Z* - W positive definite, W a weight matrix (exact)")
        report(all(r[1] == 2 for r in results), f"C. {label} vertices: nn(W) = 2 by eigenvalues for all of them (floats)")
        if missing:
            minus = [{w - 1 for w in s if w} for s in CLEBSCH[1:]]
            t = complement(without[0])
            report(sorted(shape(t)) == sorted(shape(minus)) and isomorphic(t, shape(t), minus, shape(minus)), "A. the one without is the complement of the Clebsch graph minus a vertex")
    part_d()
    part_e()
    print("all checks passed" if not bad else f"{bad} FAILED")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
