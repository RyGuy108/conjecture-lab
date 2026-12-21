"""Searches for graphs in R_6(n) (no regular induced subgraph on exactly 6 vertices) and
R_{>=6}(n) (none on 6 or more vertices).

Run from the repo root:
    python3 problems/regular_induced_six_lower/search.py cayley ORDER MODE   # MODE 6 or g
    python3 problems/regular_induced_six_lower/search.py c5c5cnf EXTRA OUT.cnf
    python3 problems/regular_induced_six_lower/search.py extcnf G6 OUT.cnf

`cayley` enumerates every connection set of every group of the given order (the groups of
orders 16..28 used here are listed in GROUPS) with cayley.c. `c5c5cnf` writes a CNF whose
models are the graphs on 25 + EXTRA vertices in R_6 that induce C_5[C_5] on vertices 0..24.
`extcnf` writes a CNF whose models are the one-vertex extensions in R_6 of a graph6 graph;
`basecnf G6 N` the same with N - |G| free vertices; `c5c5minus V...` prints C_5[C_5] minus
the listed vertices; `sweep D` deletes D vertices from each known order-27 witness and solves
with D + 1 free vertices; `cayleybase ORDER EXTRA` does the same for every Cayley graph of
that order in R_6. regsa.c (not driven from here) is the simulated annealer of RESULT.md:
gcc -O3 -o regsa regsa.c -lm; regsa N KMAX ITERS SEED T0 [RESTARTS].
"""

from __future__ import annotations

import itertools
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


# ----------------------------------------------------------------------------- groups


def cyclic(n):
    return list(range(n)), lambda a, b: (a + b) % n


def direct(m1, m2):
    els = [(a, b) for a in range(m1) for b in range(m2)]
    return els, lambda x, y: ((x[0] + y[0]) % m1, (x[1] + y[1]) % m2)


def elem3():
    els = list(itertools.product(range(3), repeat=3))
    return els, lambda x, y: tuple((x[i] + y[i]) % 3 for i in range(3))


def dihedral(m):  # order 2m
    els = [(r, s) for s in range(2) for r in range(m)]
    return els, lambda x, y: ((x[0] + (y[0] if x[1] == 0 else -y[0])) % m, (x[1] + y[1]) % 2)


def dicyclic(m):  # order 4m, <a, x | a^{2m}, x^2 = a^m, x a x^-1 = a^-1>
    n2 = 2 * m
    els = [(k, j) for j in range(2) for k in range(n2)]

    def mul(x, y):
        k1, j1 = x
        k2, j2 = y
        if j1 == 0:
            return ((k1 + k2) % n2, j2)
        if j2 == 1:
            return ((k1 - k2 + m) % n2, 0)
        return ((k1 - k2) % n2, 1)

    return els, mul


def semidirect(p, q, r):  # Z_p x| Z_q, b acts by a -> r^b a
    els = [(a, b) for b in range(q) for a in range(p)]
    return els, lambda x, y: ((x[0] + pow(r, x[1], p) * y[0]) % p, (x[1] + y[1]) % q)


def heisenberg3():
    els = list(itertools.product(range(3), repeat=3))
    return els, lambda x, y: ((x[0] + y[0]) % 3, (x[1] + y[1]) % 3, (x[2] + y[2] + x[0] * y[1]) % 3)


# Every group of orders 21, 27, 28 up to isomorphism; cyclic only for the other orders.
GROUPS = {
    21: [("Z21", lambda: cyclic(21)), ("Z7:Z3", lambda: semidirect(7, 3, 2))],
    27: [
        ("Z27", lambda: cyclic(27)),
        ("Z9xZ3", lambda: direct(9, 3)),
        ("Z3^3", elem3),
        ("Heis3", heisenberg3),
        ("Z9:Z3", lambda: semidirect(9, 3, 4)),
    ],
    28: [
        ("Z28", lambda: cyclic(28)),
        ("Z14xZ2", lambda: direct(14, 2)),
        ("D14", lambda: dihedral(14)),
        ("Dic7", lambda: dicyclic(7)),
    ],
}
GROUPS[25] = [("Z25", lambda: cyclic(25)), ("Z5xZ5", lambda: direct(5, 5))]
GROUPS[26] = [("Z26", lambda: cyclic(26)), ("D13", lambda: dihedral(13))]
for _n in range(16, 28):
    GROUPS.setdefault(_n, [(f"Z{_n}", lambda _n=_n: cyclic(_n))])


def class_table(els, mul):
    """Inverse classes {g, g^-1} of non-identity elements and cls[i][j] = class of g_i^-1 g_j."""
    idx = {e: i for i, e in enumerate(els)}
    n = len(els)
    ident = next(e for e in els if all(mul(e, x) == x for x in els))
    inv = {e: next(y for y in els if mul(e, y) == ident) for e in els}
    assert all(mul(mul(a, b), c) == mul(a, mul(b, c)) for a in els[:6] for b in els for c in els[:6])
    classes, cof = [], {}
    for e in els:
        if e == ident or e in cof:
            continue
        cof[e] = cof[inv[e]] = len(classes)
        classes.append(sorted({idx[e], idx[inv[e]]}))
    table = [[-1 if i == j else cof[mul(inv[els[i]], els[j])] for j in range(n)] for i in range(n)]
    return classes, table


def build(path: Path) -> Path:
    exe = Path(tempfile.gettempdir()) / f"rig6_{path.stem}"
    subprocess.run(["gcc", "-O3", "-o", str(exe), str(path)], check=True)
    return exe


def cayley_screen(order: int, mode: str):
    """[(group name, number of classes, list of passing connection-set masks)]."""
    exe = build(HERE / "cayley.c")
    out = []
    for name, make in GROUPS[order]:
        els, mul = make()
        classes, table = class_table(els, mul)
        inp = f"{order} {len(classes)}\n" + "\n".join(" ".join(map(str, r)) for r in table) + "\n"
        res = subprocess.run([str(exe), mode], input=inp, capture_output=True, text=True, check=True)
        passes = [int(line.split()[1]) for line in res.stdout.split("\n") if line.startswith("PASS")]
        out.append((name, len(classes), passes, classes, table))
    return out


def cayley_graph6(table, mask):
    n = len(table)
    bits = [1 if (i != j and (mask >> table[i][j]) & 1) else 0 for j in range(1, n) for i in range(j)]
    return to_graph6(n, bits)


def to_graph6(n, bits):
    bits = bits + [0] * (-len(bits) % 6)
    return chr(n + 63) + "".join(chr(63 + int("".join(map(str, bits[i:i + 6])), 2)) for i in range(0, len(bits), 6))


def from_graph6(s):
    s = s.strip()
    n = ord(s[0]) - 63
    bits = [((ord(c) - 63) >> (5 - i)) & 1 for c in s[1:] for i in range(6)]
    adj = [[0] * n for _ in range(n)]
    k = 0
    for j in range(1, n):
        for i in range(j):
            adj[i][j] = adj[j][i] = bits[k]
            k += 1
    return adj


# ----------------------------------------------------------------------------- CNF


def regular_patterns(fixed, free_pairs):
    """Assignments (tuples of 0/1 over free_pairs) making the 6-set regular, given fixed edges.

    fixed: dict pair -> 0/1 for the pairs of the 6-set that are fixed."""
    pats = []
    verts = sorted({v for p in list(fixed) + list(free_pairs) for v in p})
    for vals in itertools.product((0, 1), repeat=len(free_pairs)):
        e = dict(fixed)
        e.update(zip(free_pairs, vals))
        degs = {sum(e[tuple(sorted((v, w)))] for w in verts if w != v) for v in verts}
        if len(degs) == 1:
            pats.append(vals)
    return pats


def write_cnf(adj_fixed, n, out: Path):
    """Vertices 0..m-1 fixed by adj_fixed (m x m); vertices m..n-1 free. One variable per pair
    with at least one free end. Clauses forbid every regular 6-set that meets the free part."""
    m = len(adj_fixed)
    var = {}
    for j in range(m, n):
        for i in range(j):
            var[(i, j)] = len(var) + 1
    clauses, cache = [], {}
    for S in itertools.combinations(range(n), 6):
        if S[-1] < m:
            continue
        pairs = list(itertools.combinations(S, 2))
        fixed = {p: adj_fixed[p[0]][p[1]] for p in pairs if p[1] < m}
        free = [p for p in pairs if p[1] >= m]
        key = (len(free), tuple(fixed[p] for p in pairs if p in fixed))
        if key not in cache:
            cache[key] = regular_patterns(fixed, free)
        for pat in cache[key]:
            clauses.append([(-var[p] if b else var[p]) for p, b in zip(free, pat)])
    with open(out, "w") as f:
        f.write(f"p cnf {len(var)} {len(clauses)}\n")
        for c in clauses:
            f.write(" ".join(map(str, c)) + " 0\n")
    return var, len(clauses)


def c5c5():
    """C_5[C_5]: vertex 5a + b, a, b in Z_5; adjacent iff a = a' and b - b' = +-1, or a - a' = +-1."""
    adj = [[0] * 25 for _ in range(25)]
    for u in range(25):
        for v in range(25):
            if u != v:
                a, b, c, d = divmod(u, 5) + divmod(v, 5)
                adj[u][v] = int((a == c and (b - d) % 5 in (1, 4)) or (a - c) % 5 in (1, 4))
    return adj


def solve(cnf: Path, timeout: int = 600) -> str:
    """CaDiCaL verdict: 'SAT', 'UNSAT' or 'UNKNOWN'."""
    try:
        res = subprocess.run(["cadical", "-q", str(cnf)], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return "UNKNOWN"
    return {10: "SAT", 20: "UNSAT"}.get(res.returncode, "UNKNOWN")


def sub_adj(adj, keep):
    return [[adj[i][j] for j in keep] for i in keep]


def sweep_known(path: Path, depth: int):
    """For each graph in `path` (order 27) and each set D of `depth` deleted vertices
    (depth 0: none), solve whether G - D plus depth + 1 free vertices lies in R_6(28)."""
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        cnf = Path(tmp) / "x.cnf"
        for gi, line in enumerate(path.read_text().split()):
            adj = from_graph6(line)
            n = len(adj)
            for D in itertools.combinations(range(n), depth):
                keep = [v for v in range(n) if v not in D]
                write_cnf(sub_adj(adj, keep), 28, cnf)
                rows.append((gi, D, solve(cnf)))
    return rows


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "cayley":
        order, mode = int(args[1]), args[2]
        for name, k, passes, _, table in cayley_screen(order, mode):
            print(f"{name}: {k} inverse classes, {2 ** k} connection sets, {len(passes)} pass mode {mode}")
            for mask in passes[:3]:
                print("  ", mask, cayley_graph6(table, mask))
        return 0
    if args and args[0] == "c5c5cnf":
        extra, out = int(args[1]), Path(args[2])
        var, nc = write_cnf(c5c5(), 25 + extra, out)
        print(f"{len(var)} variables, {nc} clauses -> {out}")
        return 0
    if args and args[0] == "basecnf":
        # base graph6 on vertices 0..m-1, free vertices up to order N
        adj = from_graph6(args[1])
        var, nc = write_cnf(adj, int(args[2]), Path(args[3]))
        print(f"{len(var)} variables, {nc} clauses -> {args[3]}")
        return 0
    if args and args[0] == "c5c5minus":
        # C_5[C_5] minus the listed vertices (default: vertex 24), as graph6
        adj = c5c5()
        gone = {int(x) for x in args[1:]} or {24}
        keep = [v for v in range(25) if v not in gone]
        sub = sub_adj(adj, keep)
        m = len(keep)
        print(to_graph6(m, [sub[i][j] for j in range(1, m) for i in range(j)]))
        return 0
    if args and args[0] == "extcnf":
        adj = from_graph6(args[1])
        var, nc = write_cnf(adj, len(adj) + 1, Path(args[2]))
        print(f"{len(var)} variables, {nc} clauses -> {args[2]}")
        return 0
    if args and args[0] == "sweep":
        rows = sweep_known(HERE / "known_r6_27.g6", int(args[1]))
        from collections import Counter
        print(Counter(r[2] for r in rows), len(rows))
        for r in rows:
            if r[2] != "UNSAT":
                print(r)
        return 0
    if args and args[0] == "cayleybase":
        # every Cayley graph of order ORDER in R_6, plus EXTRA free vertices
        order, extra = int(args[1]), int(args[2])
        with tempfile.TemporaryDirectory() as tmp:
            cnf = Path(tmp) / "x.cnf"
            for name, _, passes, _, table in cayley_screen(order, "6"):
                for mask in passes:
                    adj = from_graph6(cayley_graph6(table, mask))
                    write_cnf(adj, order + extra, cnf)
                    print(name, mask, cayley_graph6(table, mask), solve(cnf, 1200), flush=True)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
