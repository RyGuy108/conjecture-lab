"""Search for long colourings with no monochromatic k-term progression: W(r, k) lower bounds.

Run from the repo root, e.g.:
    uv run python problems/van_der_waerden_lower/search.py rabung
    uv run python problems/van_der_waerden_lower/search.py cosets --m 353 359 --timeout 120

Routes, for 4 colours and 4-term progressions by default:

* ``rabung``: Rabung's power-residue colouring for the prime p = 349 (x -> discrete log of
  x mod p, mod 4), with colours at the multiples of p and at the end point found by brute
  force: the published W(4,4) > 1048, written as result.json for verify.py.
* ``cosets``: periodic colourings. A colouring c of Z_m (m prime > k - 1) with no
  monochromatic nondegenerate k-term progression mod m gives the colouring x -> c(x mod m)
  of {1..(k-1)m} with no monochromatic k-term progression (an integer progression there has
  difference d <= m - 1, so its residues are distinct). c is asked to be constant on the
  cosets of the index-t subgroup H of (Z/mZ)^* (0 is a class of its own); multiplication by
  a unit maps progressions to progressions and permutes the classes' members, so the clause
  set is the set of class patterns of all progressions. CaDiCaL (python-sat) decides each
  (m, t).

A record is JSON: {"r": int, "k": int, "n": int, "colouring": [c(1), ..., c(n)]} with
colours 0..r-1. verify.py re-checks it independently.
"""

from __future__ import annotations

import argparse
import itertools
import json
import time
from pathlib import Path

HERE = Path(__file__).parent


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def primitive_root(p: int) -> int:
    phi = p - 1
    fac = [q for q in range(2, phi + 1) if phi % q == 0 and is_prime(q)]
    for g in range(2, p):
        if all(pow(g, phi // q, p) != 1 for q in fac):
            return g
    raise ValueError(p)


def discrete_logs(p: int) -> list[int]:
    g = primitive_root(p)
    log = [-1] * p
    x = 1
    for e in range(p - 1):
        log[x] = e
        x = x * g % p
    return log


def mono_aps(col: list[int], k: int, limit: int = 1) -> list[tuple[int, int]]:
    """(start, difference) of monochromatic k-APs in a 0-indexed list (search-side check)."""
    n = len(col)
    out = []
    for a in range(n):
        c = col[a]
        for d in range(1, (n - 1 - a) // (k - 1) + 1):
            if all(col[a + i * d] == c for i in range(1, k)):
                out.append((a, d))
                if len(out) >= limit:
                    return out
    return out


def has_mono_ap(col: list[int], k: int) -> bool:
    return bool(mono_aps(col, k, 1))


# ---------------------------------------------------------------- Rabung reproduction


def rabung_colouring(p: int = 349, r: int = 4, k: int = 4) -> list[int] | None:
    """Rabung's colouring of {0..(k-1)p}, shifted to {1..(k-1)p + 1}.

    x -> log_g(x mod p) mod r for x not = 0 mod p; the k multiples 0, p, ..., (k-1)p get
    colours found by brute force so that no monochromatic k-AP remains. Returns
    c(1..n) with n = (k-1)p + 1 (c(i) is the colour of the point i - 1), or None.
    """
    log = discrete_logs(p)
    n = (k - 1) * p + 1
    base = [log[x % p] % r if x % p else -1 for x in range(n)]
    mults = [x for x in range(n) if x % p == 0]
    for choice in itertools.product(range(r), repeat=len(mults)):
        col = base[:]
        for x, c in zip(mults, choice):
            col[x] = c
        if not has_mono_ap(col, k):
            return col
    return None


# ---------------------------------------------------------------- coset SAT


def coset_instance(m: int, t: int, k: int):
    """Classes: 0 -> class 0; unit x -> 1 + (log x mod t). Returns (classes, minimal patterns)."""
    log = discrete_logs(m)
    cls = [0] + [1 + log[x] % t for x in range(1, m)]
    patterns: set[frozenset[int]] = set()
    for d in range(1, (m - 1) // 2 + 1):
        for x in range(m):
            patterns.add(frozenset(cls[(x + i * d) % m] for i in range(k)))
    minimal: list[frozenset[int]] = []
    for s in sorted(patterns, key=len):
        if not any(q <= s for q in minimal):
            minimal.append(s)
    return cls, minimal


def coset_free_instance(m: int, t: int, k: int, length: int):
    """Integer points 0..length-1. A point x not divisible by m gets the class
    1 + (log(x mod m) mod t); each multiple j*m gets its own free class t + 1 + j.
    Returns (classes, minimal patterns) over all k-APs in 0..length-1 (exact for this length).
    """
    log = discrete_logs(m)
    cls = [t + 1 + x // m if x % m == 0 else 1 + log[x % m] % t for x in range(length)]
    patterns: set[frozenset[int]] = set()
    for x in range(length):
        for d in range(1, (length - 1 - x) // (k - 1) + 1):
            patterns.add(frozenset(cls[x + i * d] for i in range(k)))
    minimal: list[frozenset[int]] = []
    for s in sorted(patterns, key=len):
        if not any(q <= s for q in minimal):
            minimal.append(s)
    return cls, minimal


def _solve_cosets_child(m: int, t: int, r: int, k: int, length: int, conn) -> None:
    from pysat.solvers import Solver

    if length:
        cls, pats = coset_free_instance(m, t, k, length)
    else:
        cls, pats = coset_instance(m, t, k)
    ncls = max(cls) + 1

    def var(c: int, col: int) -> int:
        return c * r + col + 1

    s = Solver(name="cadical195")
    for c in range(ncls):
        s.add_clause([var(c, col) for col in range(r)])
    s.add_clause([var(1, 0)])  # colour symmetry: the class of 1 gets colour 0
    for pat in pats:
        for col in range(r):
            s.add_clause([-var(c, col) for c in pat])
    if not s.solve():
        conn.send(("UNSAT", None))
        return
    model = {v for v in s.get_model() if v > 0}
    ccol = [next(col for col in range(r) if var(c, col) in model) for c in range(ncls)]
    conn.send(("SAT", [ccol[c] for c in cls]))


def solve_cosets(m: int, t: int, r: int = 4, k: int = 4, timeout: float = 120.0, length: int = 0):
    """Returns ('SAT', colours) / ('UNSAT', None) / ('UNKNOWN', None).

    length = 0: periodic mode, colours of Z_m (index x = residue x).
    length > 0: free-multiples mode, colours of the points 0..length-1.
    CaDiCaL cannot be interrupted through python-sat, so each instance runs in a child
    process that is killed after `timeout` seconds.
    """
    import multiprocessing as mp

    if (m - 1) % t:
        raise ValueError("t must divide m - 1")
    parent, child = mp.Pipe(duplex=False)
    proc = mp.Process(target=_solve_cosets_child, args=(m, t, r, k, length, child))
    proc.start()
    child.close()
    if parent.poll(timeout):
        out = parent.recv()
        proc.join()
        return out
    proc.kill()
    proc.join()
    return "UNKNOWN", None


def _repair_child(fixed: list[int], r: int, k: int, conn) -> None:
    """fixed[i] = colour, or -1 if free. Sends ('SAT', colouring) or ('UNSAT', None)."""
    from pysat.solvers import Solver

    n = len(fixed)
    free = [i for i in range(n) if fixed[i] < 0]
    idx = {x: j for j, x in enumerate(free)}

    def var(x: int, col: int) -> int:
        return idx[x] * r + col + 1

    s = Solver(name="cadical195")
    for x in free:
        s.add_clause([var(x, col) for col in range(r)])
    for a in range(n):
        for d in range(1, (n - 1 - a) // (k - 1) + 1):
            pts = [a + i * d for i in range(k)]
            fx = {fixed[x] for x in pts if fixed[x] >= 0}
            fr = [x for x in pts if fixed[x] < 0]
            if len(fx) > 1:
                continue
            if not fr:
                conn.send(("UNSAT", None))  # a fixed monochromatic progression
                return
            cols = list(fx) if fx else range(r)
            for col in cols:
                s.add_clause([-var(x, col) for x in fr])
    if not s.solve():
        conn.send(("UNSAT", None))
        return
    model = {v for v in s.get_model() if v > 0}
    out = [c if c >= 0 else next(col for col in range(r) if var(i, col) in model) for i, c in enumerate(fixed)]
    conn.send(("SAT", out))


def repair(seed: list[int], length: int, offset: int, window: int, r: int, k: int, timeout: float):
    """Place seed at positions offset.. of {0..length-1}; free the first and last `window`
    positions and every position the seed does not cover; SAT-complete the rest."""
    import multiprocessing as mp

    fixed = [-1] * length
    for i, c in enumerate(seed):
        if 0 <= offset + i < length:
            fixed[offset + i] = c
    for i in range(length):
        if i < window or i >= length - window:
            fixed[i] = -1
    parent, child = mp.Pipe(duplex=False)
    proc = mp.Process(target=_repair_child, args=(fixed, r, k, child))
    proc.start()
    child.close()
    if parent.poll(timeout):
        out = parent.recv()
        proc.join()
        return out
    proc.kill()
    proc.join()
    return "UNKNOWN", None


def periodic_record(cyc: list[int], r: int, k: int) -> dict:
    m = len(cyc)
    n = (k - 1) * m
    return {"r": r, "k": k, "n": n, "colouring": [cyc[x % m] for x in range(1, n + 1)]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("rabung")
    a.add_argument("--out", default=str(HERE / "result.json"))
    b = sub.add_parser("cosets")
    b.add_argument("--m", type=int, nargs="+", required=True)
    b.add_argument("--t", type=int, nargs="*", default=None, help="indices; default all divisors")
    b.add_argument("--tmin", type=int, default=5)
    b.add_argument("--tmax", type=int, default=10**9)
    b.add_argument("--r", type=int, default=4)
    b.add_argument("--k", type=int, default=4)
    b.add_argument("--timeout", type=float, default=120.0)
    b.add_argument("--outdir", default=None)
    b.add_argument(
        "--free",
        type=int,
        default=None,
        help="free-multiples mode: points 0..(k-1)m+FREE-1, multiples of m coloured freely",
    )
    b.add_argument("--length", type=int, default=None, help="free-multiples mode with this length")
    c = sub.add_parser("repair", help="SAT completion of a seed colouring with free end windows")
    c.add_argument("--seed", required=True, help="record JSON whose colouring is the seed")
    c.add_argument("--length", type=int, required=True)
    c.add_argument("--offset", type=int, default=0)
    c.add_argument("--window", type=int, nargs="+", required=True)
    c.add_argument("--timeout", type=float, default=120.0)
    c.add_argument("--outdir", default=None)
    args = ap.parse_args(argv)

    if args.cmd == "repair":
        rec = json.loads(Path(args.seed).read_text())
        for w in args.window:
            t0 = time.time()
            status, col = repair(rec["colouring"], args.length, args.offset, w, rec["r"], rec["k"], args.timeout)
            print(f"repair r={rec['r']} k={rec['k']} N={args.length} offset={args.offset} window={w} {status} {time.time() - t0:.1f}s", flush=True)
            if status == "SAT" and col is not None:
                assert not has_mono_ap(col, rec["k"])
                if args.outdir:
                    out = Path(args.outdir) / f"repair_r{rec['r']}_k{rec['k']}_n{args.length}_w{w}.json"
                    out.write_text(json.dumps({"r": rec["r"], "k": rec["k"], "n": args.length, "colouring": col}) + "\n")
                    print(f"  wrote {out}", flush=True)
                break
        return 0

    if args.cmd == "rabung":
        col = rabung_colouring()
        if col is None:
            print("no colouring")
            return 1
        rec = {"r": 4, "k": 4, "n": len(col), "colouring": col}
        Path(args.out).write_text(json.dumps(rec) + "\n")
        print(f"wrote n = {len(col)} to {args.out}")
        return 0

    for m in args.m:
        if not is_prime(m):
            print(f"m={m} not prime, skipped")
            continue
        ts = args.t or [t for t in range(1, m) if (m - 1) % t == 0]
        for t in ts:
            if not (args.tmin <= t <= args.tmax) or (m - 1) % t:
                continue
            t0 = time.time()
            length = 0 if args.free is None else (args.k - 1) * m + args.free
            if args.length is not None:
                length = args.length
            status, cyc = solve_cosets(m, t, args.r, args.k, args.timeout, length)
            n_out = length or (args.k - 1) * m
            print(f"m={m} t={t} N={n_out} {status} {time.time() - t0:.1f}s", flush=True)
            if status == "SAT" and cyc is not None:
                if length:
                    rec = {"r": args.r, "k": args.k, "n": length, "colouring": cyc}
                else:
                    rec = periodic_record(cyc, args.r, args.k)
                assert not has_mono_ap(rec["colouring"], args.k)
                if args.outdir:
                    tag = "periodic" if not length else "free"
                    out = Path(args.outdir) / f"{tag}_r{args.r}_k{args.k}_m{m}_t{t}_n{n_out}.json"
                    out.write_text(json.dumps(rec) + "\n")
                    print(f"  wrote {out}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
