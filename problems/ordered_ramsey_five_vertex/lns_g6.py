"""Search code (evidence only) for row 6 at n = 26: try to extend K_25 colourings.

Three modes, all for G6 = {12, 13, 23, 25, 34, 45} on 1 < ... < 5:

    python3 lns_g6.py extend W.txt
        Exact check: insert a new vertex at each of the 26 positions of the colouring W of
        ordered K_25, keep every old pair fixed, and decide by backtracking over the 25 new
        pairs whether some choice avoids a monochromatic G6.
    python3 lns_g6.py lns W.txt T SECONDS SEED CONFLICTS --cdcl PATH
        Large-neighbourhood search: insert a vertex at a random position, also free every pair
        at T random (or consecutive) old vertices, and solve the rest exactly with cdcl_ordered.
    python3 lns_g6.py toeplitz
        Exhaustive search over colourings with colour({i,j}) = f(j - i): prints, for n = 10, 11,
        ..., whether such a colouring of ordered K_n avoids G6, stopping at the first failure.
    python3 lns_g6.py walk W.txt SECONDS SEED --cdcl PATH
        Random walk through K_25 colourings (free 9 random vertices, re-solve with random
        phases), and after each step try every insertion position with 3 more old vertices free.

W.txt: n, then rows i = 1..n-1 with the colours of {i,j}, j > i (1 red, 0 blue): the layout of
the paper's ancillary file G6_K25.txt
(comment lines starting with # are skipped; a row may be one digit string). Build the solver with
    gcc -O2 -o /tmp/cdcl_ordered problems/ordered_ramsey_five_vertex/cdcl_ordered.c
Any colouring printed after SAT must be checked with verify.py before it is recorded.
"""

from __future__ import annotations

import argparse
import itertools
import random
import subprocess
import time

PATTERN = [(0, 1), (0, 2), (1, 2), (1, 4), (2, 3), (3, 4)]
PATTERN_ARG = "1-2,1-3,2-3,2-5,3-4,4-5"


def load(path):
    lines = [ln for ln in open(path).read().splitlines() if not ln.startswith("#")]
    t = " ".join(lines).split()
    if t[0] == "SAT":
        t = t[1:]
    n = int(t[0])
    digits = "".join(t[1:])  # rows may be space-separated or written as one string
    it = iter(int(ch) for ch in digits[:n * (n - 1) // 2])
    return n, {(i, j): next(it) for i in range(n) for j in range(i + 1, n)}


def write(path, n, c):
    with open(path, "w") as f:
        f.write(f"{n}\n")
        for i in range(n - 1):
            f.write(" ".join(str(c[(i, j)]) for j in range(i + 1, n)) + "\n")


def extend_exact(n, c, p):
    """True if the new vertex at position p (0..n) can be coloured with every old pair fixed."""
    N = n + 1
    mp = [i if i < p else i + 1 for i in range(n)]
    C = {(mp[i], mp[j]): v for (i, j), v in c.items()}
    var = {x: t for t, x in enumerate(x for x in range(N) if x != p)}
    by_last = [[] for _ in range(n)]
    for S in itertools.combinations(range(N), 5):
        if p not in S:
            continue
        r = S.index(p)
        fixed = {C[(S[a], S[b])] for a, b in PATTERN if r not in (a, b)}
        if len(fixed) == 1:
            free = tuple(sorted({var[S[b] if a == r else S[a]] for a, b in PATTERN if r in (a, b)}))
            by_last[free[-1]].append((fixed.pop(), free))
    a = [0] * n

    def rec(t):
        if t == n:
            return True
        for val in (0, 1):
            a[t] = val
            if all(any(a[x] != col for x in vs) for col, vs in by_last[t]) and rec(t + 1):
                return True
        return False

    return rec(0)


def solve(cdcl, N, fix, ph, conflicts):
    write("lns_fix.txt", N, fix)
    write("lns_phase.txt", N, ph)
    r = subprocess.run([cdcl, str(N), PATTERN_ARG, "5", "lns_fix.txt", str(conflicts),
                        str(random.randrange(10**9)), "lns_phase.txt"],
                       capture_output=True, text=True, check=False)
    return r.stdout


def insertion(n, c, p, T_old):
    """Fix/phase dicts for K_{n+1} with a new vertex at p; pairs at p or at T_old are free."""
    N = n + 1
    mp = [i if i < p else i + 1 for i in range(n)]
    T = {mp[i] for i in T_old} | {p}
    fix, ph = {}, {}
    for (i, j), v in c.items():
        a, b = mp[i], mp[j]
        fix[(a, b)] = 2 if (a in T or b in T) else v
        ph[(a, b)] = v
    for x in range(N):
        if x != p:
            e = (min(x, p), max(x, p))
            fix[e] = 2
            ph[e] = random.randint(0, 1)
    return N, fix, ph


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["extend", "lns", "walk", "toeplitz"])
    ap.add_argument("witness", nargs="?")
    ap.add_argument("rest", nargs="*")
    ap.add_argument("--cdcl", default="/tmp/cdcl_ordered")
    args = ap.parse_args()
    if args.mode == "toeplitz":
        for n in range(10, 40):
            ok = toeplitz(n)
            print(n, ok, flush=True)
            if not ok:
                return
    n, c = load(args.witness)
    if args.mode == "extend":
        for p in range(n + 1):
            print(p, extend_exact(n, c, p), flush=True)
        return
    if args.mode == "lns":
        t, secs, seed, conf = int(args.rest[0]), float(args.rest[1]), int(args.rest[2]), args.rest[3]
        random.seed(seed)
        t0, stats = time.time(), {}
        while time.time() - t0 < secs:
            p = random.randrange(n + 1)
            if random.random() < 0.5:
                lo = max(0, min(n - t, p - random.randrange(t + 1)))
                T = range(lo, lo + t)
            else:
                T = random.sample(range(n), t)
            out = solve(args.cdcl, *insertion(n, c, p, T), conf)
            res = out.split("\n")[0]
            stats[res] = stats.get(res, 0) + 1
            if res == "SAT":
                open(f"found_26_{seed}.txt", "w").write(out)
                print("FOUND", p, flush=True)
                break
        print(t, stats, flush=True)
        return
    secs, seed = float(args.rest[0]), int(args.rest[1])
    random.seed(seed)
    t0, moves, tests = time.time(), 0, 0
    while time.time() - t0 < secs:
        T = set(random.sample(range(n), 9))
        fix = {e: (2 if (e[0] in T or e[1] in T) else v) for e, v in c.items()}
        ph = {e: (random.randint(0, 1) if (e[0] in T or e[1] in T) else v) for e, v in c.items()}
        out = solve(args.cdcl, n, fix, ph, 100000)
        if not out.startswith("SAT"):
            continue
        _, c = load_text(out)
        moves += 1
        for p in range(n + 1):
            out = solve(args.cdcl, *insertion(n, c, p, random.sample(range(n), 3)), 50000)
            tests += 1
            if out.startswith("SAT"):
                open(f"found_26_{seed}.txt", "w").write(out)
                print("FOUND", p, flush=True)
                return
    print("walk steps", moves, "extension tests", tests, "no K_26 found")


def toeplitz(n):
    """True if some f: {1..n-1} -> {0,1} makes colour({i,j}) = f(j-i) avoid a monochromatic G6."""
    L = n - 1
    cons = [[] for _ in range(L + 1)]
    for g1, g2, g3, g4 in itertools.product(range(1, L + 1), repeat=4):
        if g1 + g2 + g3 + g4 <= L:  # gaps of a < b < c < d < e; the six G6 pairs' differences
            S = sorted({g1, g2, g3, g4, g1 + g2, g2 + g3 + g4})
            cons[S[-1]].append(S)
    f = [0] * (L + 1)

    def rec(d):
        if d > L:
            return True
        for v in (0, 1):
            f[d] = v
            if all(len({f[x] for x in S}) > 1 for S in cons[d]) and rec(d + 1):
                return True
        return False

    return rec(1)


def load_text(out):
    t = out.split()[1:]
    n = int(t[0])
    it = iter(map(int, t[1:]))
    return n, {(i, j): next(it) for i in range(n) for j in range(i + 1, n)}


if __name__ == "__main__":
    main()
