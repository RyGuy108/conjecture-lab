"""Check the lemmas of PROOF.md on small cases, from the definitions.

Run from this folder (about 15 s):
    uv run python check_lemmas.py

Exact tests use integers and fractions. The tests of Lemmas 4 and 5 use floating point (they are about
eigenvalues of matrices that come out of a limit); a failure there beyond the tolerance still fails the run.
Prints the number of cases for each statement and exits 1 on any failure.
"""

from __future__ import annotations

import itertools
import json
import random
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import search  # noqa: E402

FAILURES: list[str] = []
COUNTS: dict[str, int] = {}


def case(name: str, ok: bool, detail: str = "") -> None:
    COUNTS[name] = COUNTS.get(name, 0) + 1
    if not ok:
        FAILURES.append(f"{name}: {detail}")


# Exact tools --------------------------------------------------------------------------------


def charpoly(a: list[list[int]]) -> list[int]:
    """Coefficients c_0..c_n of det(xI - a) = sum c_k x^k for an integer matrix (Faddeev-LeVerrier)."""
    n = len(a)
    coeffs = [0] * (n + 1)
    coeffs[n] = 1
    m = [[0] * n for _ in range(n)]
    for k in range(1, n + 1):
        # m = a m + c_{n-k+1} I
        m = [[sum(a[i][t] * m[t][j] for t in range(n)) + (coeffs[n - k + 1] if i == j else 0) for j in range(n)] for i in range(n)]
        trace = sum(sum(a[i][t] * m[t][i] for t in range(n)) for i in range(n))
        assert trace % k == 0
        coeffs[n - k] = -trace // k
    return coeffs


def inertia_real(a: list[list[int]]) -> tuple[int, int, int]:
    """(positive, zero, negative) eigenvalues of an integer symmetric matrix: all roots real, so Descartes' rule is exact."""
    c = charpoly(a)
    zero = next(k for k in range(len(c)) if c[k] != 0)
    signs = [x for x in c if x != 0]
    positive = sum(1 for s, t in zip(signs, signs[1:]) if (s > 0) != (t > 0))
    return positive, zero, len(a) - positive - zero


def inertia_hermitian(re: list[list[int]], im: list[list[int]]) -> tuple[int, int, int]:
    n = len(re)
    real = [re[i] + [-x for x in im[i]] for i in range(n)] + [im[i] + re[i] for i in range(n)]
    p, z, m = inertia_real(real)
    assert p % 2 == 0 and z % 2 == 0
    return p // 2, z // 2, m // 2


def dense(n: int, w: list[list[int]]) -> tuple[list[list[int]], list[list[int]]]:
    re = [[0] * n for _ in range(n)]
    im = [[0] * n for _ in range(n)]
    for i, j, a, b in w:
        re[i][j] = re[j][i] = a
        im[i][j], im[j][i] = b, -b
    return re, im


def alpha(adj) -> int:
    n = len(adj)
    best = 0
    for mask in range(1 << n):
        if all(not (adj[v] & mask) for v in range(n) if mask >> v & 1):
            best = max(best, bin(mask).count("1"))
    return best


def graph_from_edges(n, edges):
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return tuple(adj)


def edges_of(adj):
    return [(u, v) for v in range(len(adj)) for u in range(v) if adj[v] >> u & 1]


# Lemma 1 ------------------------------------------------------------------------------------


def lemma_1(record, rng) -> None:
    # random: Y = M M* + I positive definite, W = Z Z* - Y
    for _ in range(60):
        n, k = rng.randint(3, 7), rng.randint(1, 3)
        z = [[rng.randint(-3, 3) for _ in range(2 * k)] for _ in range(n)]
        m = [[rng.randint(-2, 2) for _ in range(2 * n)] for _ in range(n)]

        def gram(rows, width):
            re = [[sum(rows[i][2 * a] * rows[j][2 * a] + rows[i][2 * a + 1] * rows[j][2 * a + 1] for a in range(width)) for j in range(n)] for i in range(n)]
            im = [[sum(rows[i][2 * a + 1] * rows[j][2 * a] - rows[i][2 * a] * rows[j][2 * a + 1] for a in range(width)) for j in range(n)] for i in range(n)]
            return re, im

        xr, xi = gram(z, k)
        yr, yi = gram(m, n)
        wr = [[xr[i][j] - yr[i][j] - (1 if i == j else 0) for j in range(n)] for i in range(n)]
        wi = [[xi[i][j] - yi[i][j] for j in range(n)] for i in range(n)]
        p, zero, _ = inertia_hermitian(wr, wi)
        case("Lemma 1, random: nn(Z Z* - Y) <= k for Y positive definite", p + zero <= k, f"n={n} k={k} nn={p + zero}")
    # recorded matrices, nn by the characteristic polynomial
    items = record["graphs"]
    small = [g for g in items if ord(g["graph"][0]) - 63 <= 9]
    large = rng.sample([g for g in items if ord(g["graph"][0]) - 63 > 9], 30)
    for item in small + large:
        graph = search.from_graph6(item["graph"])
        n = len(graph)
        re, im = dense(n, item["w"])
        ok = all(re[i][i] == 0 for i in range(n)) and all(graph[i] >> j & 1 or (re[i][j] == 0 and im[i][j] == 0) for i in range(n) for j in range(n) if i != j)
        case("recorded W is a weight matrix of its graph", ok, item["graph"])
        p, zero, _ = inertia_hermitian(re, im)
        case("recorded W has exactly 2 eigenvalues >= 0 (characteristic polynomial)", p + zero == 2, f"{item['graph']} nn={p + zero}")
        case("recorded graph has alpha = 2", alpha(graph) == 2, item["graph"])
        case("search's exact test accepts the recorded matrix", search.exact_ok(graph, item["z"], item["w"]), item["graph"])


# Lemmas 2 and 3 -----------------------------------------------------------------------------


def lemma_2_and_3(lists, rng) -> None:
    known = {n: {search.canonical(t) for t in lists[n]} for n in lists}
    for n in range(2, 7):
        pairs = list(itertools.combinations(range(n), 2))
        brute = set()
        for mask in range(1 << len(pairs)):
            h = graph_from_edges(n, [pairs[k] for k in range(len(pairs)) if mask >> k & 1])
            a = alpha(h)
            needed = a == 2 and all(alpha(graph_from_edges(n, [e for e in edges_of(h) if e != f])) > 2 for f in edges_of(h))
            t = search.complement(h)
            case("Lemma 2(c): alpha = 2 and every edge needed <=> complement maximal triangle-free", needed == search.is_mtf(t), f"n={n} mask={mask}")
            if search.is_mtf(t):
                brute.add(search.canonical(t))
            if a == 2 and n <= 5:
                edges = edges_of(h)
                changed = True
                while changed:
                    changed = False
                    for f in list(edges):
                        if alpha(graph_from_edges(n, [e for e in edges if e != f])) == 2:
                            edges.remove(f)
                            changed = True
                h2 = graph_from_edges(n, edges)
                case("Lemma 2(b): deleting edges that are not needed ends in a listed graph", search.canonical(search.complement(h2)) in known[n], f"n={n} mask={mask}")
        case("Lemma 3: the generated list is the list found by going through all graphs", brute == known[n], f"n={n}: {len(brute)} against {len(known[n])}")
    for _ in range(400):  # Lemma 2(b) on random graphs with 6 to 9 vertices
        n = rng.randint(6, 9)
        t = None
        while t is None:
            edges = [e for e in itertools.combinations(range(n), 2) if rng.random() < 0.75]
            h = graph_from_edges(n, edges)
            if alpha(h) == 2:
                t = h
        rng.shuffle(edges)
        for f in list(edges):
            if alpha(graph_from_edges(n, [e for e in edges if e != f])) == 2:
                edges.remove(f)
        h2 = graph_from_edges(n, edges)
        case("Lemma 2(b), random graphs: the result is a listed graph", search.canonical(search.complement(h2)) in known[n], f"n={n}")
    for n in range(3, 13):  # Lemma 3 on every listed graph and every vertex of least degree
        for t in lists[n]:
            least = min(bin(a).count("1") for a in t)
            for v in range(n):
                if bin(t[v]).count("1") != least:
                    continue
                s_set = [u for u in range(n) if t[v] >> u & 1]
                others = [u for u in range(n) if u != v]
                edges = [(a, b) for a, b in edges_of(t) if v not in (a, b)]
                added = []
                pairs = [p for p in itertools.combinations(others, 2) if p not in edges]
                rng.shuffle(pairs)
                for a, b in pairs:
                    g = graph_from_edges(n, edges + added)
                    if not g[a] & g[b]:
                        added.append((a, b))
                relabel = {u: i for i, u in enumerate(others)}
                t_prime = graph_from_edges(n - 1, [(relabel[a], relabel[b]) for a, b in edges + added])
                ok = search.is_mtf(t_prime) and all(a in s_set and b in s_set for a, b in added)
                ok = ok and search.canonical(t_prime) in known[n - 1]
                inside = [(a, b) for a, b in edges + added if a in s_set and b in s_set]
                ok = ok and sorted(inside) == sorted(added)
                case("Lemma 3: T - v completes to a listed graph by edges inside S only, and T has no edge inside S", ok, f"n={n} {search.to_graph6(t)} v={v}")


# Lemmas 4 and 5 (floats) --------------------------------------------------------------------


def spectral_parts(m):
    lam, v = np.linalg.eigh(m)
    plus = (v * np.where(lam > 0, lam, 0)) @ v.conj().T
    minus = (v * np.where(lam < 0, -lam, 0)) @ v.conj().T
    return plus, minus, lam


def normalise(a, eps, rounds=20000):
    """Step (iii) of Lemma 4 repeated from S = I. Returns (B, d, history of Phi)."""
    n = len(a)
    c = a + eps * np.eye(n)
    s = np.ones(n)
    history = []
    for _ in range(rounds):
        h = (c * s) * s[:, None]
        plus, _, _ = spectral_parts(h)
        hd = plus.diagonal().real
        history.append(hd.sum())
        g = np.exp(np.log(hd).mean())
        if np.abs(hd / g - 1).max() < 1e-10:
            break
        s = s * np.sqrt(g / hd)
    d = s / np.sqrt(2 * g)
    return (c * d) * d[:, None], d, history


def lemmas_4_and_5(rng) -> None:
    np_rng = np.random.default_rng(20261226)
    cl = search.clebsch()
    petersen_pairs = list(itertools.combinations(range(5), 2))
    graphs = {
        "C_5": (graph_from_edges(5, [(i, (i + 1) % 5) for i in range(5)]), 2),
        "Petersen": (graph_from_edges(10, [(i, j) for i in range(10) for j in range(i) if not set(petersen_pairs[i]) & set(petersen_pairs[j])]), 3),
        "K_3,3": (graph_from_edges(6, [(i, j) for i in range(3) for j in range(3, 6)]), 3),
        "Clebsch": (cl, 5),
    }
    for name, (gamma, d) in graphs.items():
        n = len(gamma)
        f = np.array([[gamma[i] >> j & 1 for j in range(n)] for i in range(n)], dtype=float)
        lam_f = np.linalg.eigvalsh(f)
        l2, ln = lam_f[-2], lam_f[0]
        a_, b_, c_, r_ = ln, l2, (d - ln) / n, (d - l2) / n
        low = f - a_ * np.eye(n) - c_ * np.ones((n, n))
        high = b_ * np.eye(n) + r_ * np.ones((n, n)) - f
        case("5.3: aI + cJ <= F <= bI + rJ for the adjacency matrix of a regular graph", np.linalg.eigvalsh(low)[0] > -1e-9 and np.linalg.eigvalsh(high)[0] > -1e-9, name)
        free = (f == 0) & ~np.eye(n, dtype=bool)
        for trial in range(6 if n < 16 else 3):
            w = np_rng.normal(size=(n, n)) + 1j * np_rng.normal(size=(n, n))
            w = np.where(free, (w + w.conj().T) / 2, 0)
            lam_w = np.linalg.eigvalsh(w)
            nn_w = int((lam_w >= 0).sum())
            negative = lam_w[lam_w < 0]
            eps = 0.5 * (min(-negative) if len(negative) else 1.0)
            b, dvec, history = normalise(w, eps)
            plus, minus, lam_b = spectral_parts(b)
            case("Lemma 4(iii): Phi does not increase when E is applied", all(y <= x + 1e-9 * abs(x) for x, y in zip(history, history[1:])), f"{name} trial {trial}")
            case("Lemma 4: (B_+)_ii = 1/2", np.abs(plus.diagonal().real - 0.5).max() < 1e-7, f"{name} trial {trial}: {np.abs(plus.diagonal().real - 0.5).max()}")
            case("Lemma 4: rank B_+ = nn(A)", int((lam_b > 1e-9).sum()) == nn_w, f"{name} trial {trial}")
            case("Lemma 4: B_ii = eps d_i^2 > 0", np.allclose(b.diagonal().real, eps * dvec**2) and (b.diagonal().real > 0).all(), f"{name} trial {trial}")
            case("5.3: F o B = 0", np.abs(f * b).max() < 1e-12, f"{name} trial {trial}")
            delta = b.diagonal().real
            two = (b_ - a_) / 2 * np.eye(n) - b_ * np.diag(delta) - c_ * plus + r_ * minus
            case("Lemma 5, (2): the matrix is positive semidefinite", np.linalg.eigvalsh(two)[0] > -1e-7, f"{name} trial {trial}: {np.linalg.eigvalsh(two)[0]}")
            lam_p, vec_p = np.linalg.eigh(plus)
            rho, u = lam_p[-1], vec_p[:, -1]
            case("Lemma 5: B_- u = 0", np.abs(minus @ u).max() < 1e-7, f"{name} trial {trial}")
            right = (b_ - a_) / 2 - b_ * float((delta * np.abs(u) ** 2).sum())
            case("Lemma 5, (1): c rho <= (b - a)/2 - b sum delta_i |u_i|^2", c_ * rho <= right + 1e-7, f"{name} trial {trial}: {c_ * rho} > {right}")
            case("Lemma 5, (1): rank(B_+) rho >= n/2", nn_w * rho >= n / 2 - 1e-7, f"{name} trial {trial}")
            bound = (d - ln) / (l2 - ln)
            case("Theorem 2 on a random weight matrix: nn(W) > (d - l_n)/(l_2 - l_n) if l_2 > 0, >= otherwise", nn_w > bound + 1e-9 if l2 > 1e-9 else nn_w >= bound - 1e-9, f"{name} trial {trial}: nn={nn_w} bound={bound}")
    for _ in range(40):  # (ii) of Lemma 4 and Schur's theorem, random
        n = int(np_rng.integers(2, 7))
        p = np_rng.normal(size=(n, n)) + 1j * np_rng.normal(size=(n, n))
        q = np_rng.normal(size=(n, n)) + 1j * np_rng.normal(size=(n, n))
        u, v = p @ p.conj().T, q @ q.conj().T
        plus, _, _ = spectral_parts(u - v)
        case("Lemma 4(ii): tr((U - V)_+) <= tr U", plus.trace().real <= u.trace().real + 1e-9)
        case("Schur: U o V is positive semidefinite", np.linalg.eigvalsh(u * v)[0] > -1e-9)


# The Clebsch graph and Proposition 3 (exact) --------------------------------------------------


def rank(rows: list[list[Fraction]]) -> int:
    rows = [row[:] for row in rows]
    r = 0
    for col in range(len(rows[0])):
        pivot = next((i for i in range(r, len(rows)) if rows[i][col] != 0), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        for i in range(len(rows)):
            if i != r and rows[i][col] != 0:
                factor = rows[i][col] / rows[r][col]
                rows[i] = [x - factor * y for x, y in zip(rows[i], rows[r])]
        r += 1
    return r


def inverse(m: list[list[Fraction]]) -> list[list[Fraction]]:
    n = len(m)
    rows = [list(map(Fraction, m[i])) + [Fraction(int(i == j)) for j in range(n)] for i in range(n)]
    for col in range(n):
        pivot = next(i for i in range(col, n) if rows[i][col] != 0)
        rows[col], rows[pivot] = rows[pivot], rows[col]
        rows[col] = [x / rows[col][col] for x in rows[col]]
        for i in range(n):
            if i != col and rows[i][col] != 0:
                factor = rows[i][col]
                rows[i] = [x - factor * y for x, y in zip(rows[i], rows[col])]
    return [row[n:] for row in rows]


def inertia_rational(m: list[list[Fraction]]) -> tuple[int, int, int]:
    common = 1
    for row in m:
        for x in row:
            common = common * x.denominator // __import__("math").gcd(common, x.denominator)
    return inertia_real([[int(x * common) for x in row] for row in m])


def clebsch_and_proposition_3(rng) -> None:
    cl = search.clebsch()
    a = [[cl[i] >> j & 1 for j in range(16)] for i in range(16)]
    case("Clebsch: 5-regular", all(sum(row) == 5 for row in a))
    case("Clebsch: A^2 + 2A - 3I = 2J", all(sum(a[i][k] * a[k][j] for k in range(16)) + 2 * a[i][j] - 3 * (i == j) == 2 for i in range(16) for j in range(16)))
    case("Clebsch: triangle-free", search.is_mtf(cl))
    case("Clebsch: eigenvalue 1 has multiplicity 10", 16 - rank([[Fraction(a[i][j] - (i == j)) for j in range(16)] for i in range(16)]) == 10)
    case("Clebsch: eigenvalue -3 has multiplicity 5", 16 - rank([[Fraction(a[i][j] + 3 * (i == j)) for j in range(16)] for i in range(16)]) == 5)
    case("Clebsch: inertia of A is (11, 0, 5) by the characteristic polynomial", inertia_real(a) == (11, 0, 5))
    case("alpha of the complement of the Clebsch graph is 2", alpha(search.complement(cl)) == 2)
    g15 = [[0 if i == j else 1 - a[i][j] for j in range(1, 16)] for i in range(1, 16)]
    p, zero, m = inertia_real(g15)
    case("Proposition 3: the adjacency matrix of G_15 is nonsingular", zero == 0, f"inertia {(p, zero, m)}")
    case("Proposition 3: v is adjacent in G_16 to exactly the 10 vertices of P", sum(1 - a[0][j] for j in range(1, 16)) == 10)
    q = [j - 1 for j in range(1, 16) if a[0][j]]
    block = [[g15[i][j] for j in q] for i in q]
    case("Proposition 3: Q is a clique of 5 vertices of G_15, and its adjacency matrix is nonsingular",
         len(q) == 5 and all(block[i][j] == (i != j) for i in range(5) for j in range(5)) and inertia_real(block)[1] == 0)
    for _ in range(40):  # Haynsworth, and the block of the inverse
        n = rng.randint(4, 7)
        k = rng.randint(1, n - 2)
        while True:
            mtx = [[0] * n for _ in range(n)]
            for i in range(n):
                for j in range(i + 1):
                    mtx[i][j] = mtx[j][i] = rng.randint(-3, 3)
            whole = inertia_real(mtx)
            block = inertia_real([row[:k] for row in mtx[:k]])
            if whole[1] == 0 and block[1] == 0:
                break
        inv_block = inverse([[Fraction(x) for x in row[:k]] for row in mtx[:k]])
        schur = [[Fraction(mtx[i][j]) - sum(mtx[i][s] * inv_block[s][t] * mtx[t][j] for s in range(k) for t in range(k)) for j in range(k, n)] for i in range(k, n)]
        si = inertia_rational(schur)
        case("Haynsworth: inertia(M) = inertia(block) + inertia(Schur complement)", tuple(x + y for x, y in zip(block, si)) == whole, f"{whole} {block} {si}")
        inv = inverse([[Fraction(x) for x in row] for row in mtx])
        case("the block of M^-1 is the inverse of the Schur complement", [row[k:] for row in inv[k:]] == inverse(schur))
        w = [rng.randint(-2, 2) for _ in range(n)]
        bordered = [mtx[i] + [w[i]] for i in range(n)] + [w + [0]]
        q = sum(w[i] * inv[i][j] * w[j] for i in range(n) for j in range(n))
        expect = (whole[0] + (q < 0), whole[1] + (q == 0), whole[2] + (q > 0))
        case("bordered matrix: one more negative eigenvalue exactly if w* M^-1 w > 0", inertia_real(bordered) == expect, f"{inertia_real(bordered)} {expect}")


def evidence() -> None:
    """Not a proof: the search of search.py finds no matrix for G_16; a positive value would contradict Corollary 1."""
    cl = search.clebsch()
    for seed in range(2):
        value = search.float_value(cl, seed=seed, iters=1500)[0]
        case("test of Corollary 1: the numerical search finds no positive value for the Clebsch graph", value < 1e-3, f"seed {seed}: {value}")


def main() -> int:
    rng = random.Random(20261226)
    record = json.loads(Path(__file__).with_name("result.json").read_text())
    lists = search.mtf_lists(12)
    for n in range(2, 13):
        recorded = {search.canonical(search.complement(search.from_graph6(g["graph"]))) for g in record["graphs"] if ord(g["graph"][0]) - 63 == n}
        case("the recorded graphs are the complements of the generated lists (2 to 12 vertices)", recorded == {search.canonical(t) for t in lists[n]}, f"n={n}")
    lemma_1(record, rng)
    lemma_2_and_3(lists, rng)
    lemmas_4_and_5(rng)
    clebsch_and_proposition_3(rng)
    evidence()
    for name in sorted(COUNTS):
        print(f"{COUNTS[name]:6d}  {name}")
    print(f"{sum(COUNTS.values())} cases, {len(FAILURES)} failures")
    for line in FAILURES[:20]:
        print("FAILED", line)
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
