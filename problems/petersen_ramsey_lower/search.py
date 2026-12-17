"""Searches for Petersen-free 2-colourings of K_n (R(P,P) > n).

Run from the repo root (C helpers are compiled into a temporary directory with gcc):
    uv run python problems/petersen_ramsey_lower/search.py build [--out PATH]
        rebuild result.json: the Sachs graph of order 21 from McCarthy's description
    uv run python problems/petersen_ramsey_lower/search.py extend [PATH]
        SAT test: can the colouring in PATH (default result.json) gain one more vertex?
    uv run python problems/petersen_ramsey_lower/search.py circulant N0 N1
        all circulant colourings of K_n, N0 <= n <= N1 (c/circ.c)
    uv run python problems/petersen_ramsey_lower/search.py quotient K THRESH
        all blow-ups of quotient graphs on K parts (parts red cliques or red independent sets,
        sizes 1..9); prints those with at least THRESH vertices (c/quot.c)
    uv run python problems/petersen_ramsey_lower/search.py lazysat N CYCLES TIMEOUT
        lazy SAT over colourings of K_N invariant under a permutation with the given cycle
        type (e.g. 11,11): solve, find monochromatic Petersen copies with c/libpet.c, add one
        blocking clause per copy (over edge-orbit variables), repeat

All results are re-checked by verify.py, which shares no code with this file.
"""

from __future__ import annotations

import ctypes
import json
import subprocess
import sys
import tempfile
import time
from math import gcd
from pathlib import Path

HERE = Path(__file__).parent
CDIR = HERE / "c"
PE = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 5), (1, 6), (2, 7), (3, 8), (4, 9),
      (5, 7), (7, 9), (9, 6), (6, 8), (8, 5)]
_BUILD: Path | None = None


def sachs21() -> list[str]:
    """McCarthy (arXiv:2612.06228): C = {1..20}, i ~ j iff i + j = 0 or 1 mod 4; 21 ~ even i."""
    n = 21
    a = [[0] * n for _ in range(n)]
    for i in range(1, 21):
        for j in range(1, 21):
            if i != j and (i + j) % 4 in (0, 1):
                a[i - 1][j - 1] = 1
    for i in range(2, 21, 2):
        a[20][i - 1] = a[i - 1][20] = 1
    return ["".join(map(str, r)) for r in a]


def record(rows: list[str], source: str) -> dict:
    n = len(rows)
    return {"problem": "petersen_ramsey_lower", "n": n, "lower_bound": n + 1,
            "source": source, "red": rows}


def build_dir() -> Path:
    global _BUILD
    if _BUILD is None:
        _BUILD = Path(tempfile.mkdtemp(prefix="petersen_c_"))
        for prog in ("check", "triples", "quot", "circ"):
            subprocess.run(["gcc", "-O2", "-o", str(_BUILD / prog), str(CDIR / f"{prog}.c")],
                           check=True)
        subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", str(_BUILD / "libpet.so"),
                        str(CDIR / "libpet.c")], check=True)
    return _BUILD


def as_text(rows: list[str]) -> str:
    return f"{len(rows)}\n" + "\n".join(rows) + "\n"


def c_check(rows: list[str]) -> tuple[int, int]:
    out = subprocess.run([str(build_dir() / "check")], input=as_text(rows), capture_output=True,
                         text=True, check=True).stdout.split()
    return int(out[1]), int(out[3])


def extend(rows: list[str]) -> bool:
    """Is there a colour vector for a new vertex avoiding monochromatic Petersen copies?

    A copy through the new vertex w is a copy of P - w in the old colouring plus w joined in
    that colour to the 3 images of w's neighbours; c/triples.c lists all such triples."""
    from pysat.solvers import Cadical153

    out = subprocess.run([str(build_dir() / "triples")], input=as_text(rows), capture_output=True,
                         text=True, check=True).stdout.split("\n")
    clauses = []
    for line in out:
        if not line.strip():
            continue
        t, a, b, c = line.split()
        lits = [int(a) + 1, int(b) + 1, int(c) + 1]
        clauses.append([-x for x in lits] if t == "R" else lits)
    with Cadical153(bootstrap_with=clauses) as s:
        ok = s.solve()
    print(f"extend: {len(clauses)} triple clauses, {'SAT' if ok else 'UNSAT'}")
    return ok


def lazysat(n: int, cycles: list[int], timeout: float) -> list[str] | None:
    from pysat.solvers import Cadical153

    assert sum(cycles) == n
    perm, s = [], 0
    for c in cycles:
        perm += [s + (i + 1) % c for i in range(c)]
        s += c
    var: dict[tuple[int, int], int] = {}
    nv = 0
    for i in range(n):
        for j in range(i + 1, n):
            if (i, j) in var:
                continue
            nv += 1
            a, b = i, j
            while True:
                var[(min(a, b), max(a, b))] = nv
                a, b = perm[a], perm[b]
                if (min(a, b), max(a, b)) == (i, j):
                    break

    def v(i: int, j: int) -> int:
        return var[(min(i, j), max(i, j))]

    lib = ctypes.CDLL(str(build_dir() / "libpet.so"))
    lib.find_copies.argtypes = [ctypes.POINTER(ctypes.c_uint64), ctypes.c_int, ctypes.c_int,
                                ctypes.POINTER(ctypes.c_int)]
    buf = (ctypes.c_int * 640)()
    solver = Cadical153()
    seen: set[tuple[int, ...]] = set()
    t0, it = time.time(), 0
    while time.time() - t0 < timeout:
        if not solver.solve():
            print(f"lazysat n={n} cycles={cycles} vars={nv}: UNSAT after {it} rounds, "
                  f"{len(seen)} blocking clauses")
            return None
        red = {x for x in solver.get_model() if x > 0}
        radj, badj = (ctypes.c_uint64 * 64)(), (ctypes.c_uint64 * 64)()
        for i in range(n):
            for j in range(n):
                if i != j:
                    if v(i, j) in red:
                        radj[i] |= 1 << j
                    else:
                        badj[i] |= 1 << j
        added = 0
        for adj, sign in ((radj, 1), (badj, -1)):
            k = lib.find_copies(adj, n, 64, buf)
            for c in range(k):
                im = buf[c * 10:(c + 1) * 10]
                cl = tuple(sorted({-sign * v(im[a], im[b]) for a, b in PE}))
                if cl not in seen:
                    seen.add(cl)
                    solver.add_clause(list(cl))
                    added += 1
        it += 1
        if added == 0:
            rows = ["".join("1" if (radj[i] >> j) & 1 else "0" for j in range(n)) for i in range(n)]
            print(f"lazysat n={n} cycles={cycles}: FOUND after {it} rounds")
            return rows
    print(f"lazysat n={n} cycles={cycles} vars={nv}: timeout after {it} rounds")
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if not args or args[0] == "build":
        out = HERE / "result.json"
        if len(args) >= 3 and args[1] == "--out":
            out = Path(args[2])
        rec = record(sachs21(), "Sachs graph of order 21 (McCarthy, arXiv:2612.06228): vertices "
                     "0..19 are 1..20 with i ~ j iff i + j = 0 or 1 mod 4, vertex 20 is 21, joined "
                     "to the even vertices; red = S, blue = complement. Reproduces R(P,P) >= 22.")
        out.write_text(json.dumps(rec, indent=1) + "\n")
        return 0
    cmd = args[0]
    if cmd == "extend":
        path = Path(args[1]) if len(args) > 1 else HERE / "result.json"
        extend(json.loads(path.read_text())["red"])
        return 0
    if cmd == "circulant":
        subprocess.run([str(build_dir() / "circ"), args[1], args[2]], check=True)
        return 0
    if cmd == "quotient":
        import networkx as nx

        k, thr = int(args[1]), args[2]
        lines = []
        for g in nx.graph_atlas_g():
            if g.number_of_nodes() == k:
                lines.append(" ".join([str(k)] + [str(sum(1 << j for j in g[i])) for i in range(k)]))
        subprocess.run([str(build_dir() / "quot"), thr], input="\n".join(lines) + "\n", text=True,
                       check=True)
        return 0
    if cmd == "lazysat":
        rows = lazysat(int(args[1]), [int(x) for x in args[2].split(",")], float(args[3]))
        if rows:
            print(json.dumps(record(rows, f"lazysat {args[1]} {args[2]}")))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
