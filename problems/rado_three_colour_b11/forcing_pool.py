"""Polynomial forcing-set search for R3(a x + 11 y = 11 z) on one residue class a = 11m + r,
in the style of Chang-De Loera-Wesley and Khamseh-Safareh.

Elements are polynomials p(a) of degree <= 3 with 11*p in Z[a], integer-valued on the class.
We compute with a single huge generic a0 in the class: polynomial identities = numeric
equalities there (coefficients stay far below a0/2, so no carries).

Dead end so far (RESULT.md): every pool tried was 3-colourable. Reproduce with
    python3 problems/rado_three_colour_b11/forcing_pool.py 6 17 ROUNDS 200 BETA
(ROUNDS 1, BETA 11: 7,827 polynomials; ROUNDS 2, BETA 11: 77,651; ROUNDS 1, BETA 200: 24,858).
Needs `cadical` on PATH. This is search code: nothing here is a proof.
"""
import sys, subprocess, tempfile, os
from fractions import Fraction as F
r, a_min, rounds, MAXC, BETA = map(int, sys.argv[1:6])
A0 = 11 * 10**9 + r           # generic evaluation point in the class
def N(a): return a**3 + a**2 + 23 * a + 1
def coeffs(v):                 # 11*v in balanced base A0 -> 4 integer digits (u0..u3)
    u = 11 * v; d = []
    for _ in range(5):
        q, rem = divmod(u, A0)
        if rem > A0 // 2: rem -= A0; q += 1
        d.append(rem); u = q
    if u != 0 or d[4] != 0: return None
    return d[:4]
def ev(d, a): return F(d[0] + d[1]*a + d[2]*a*a + d[3]*a**3, 11)
AS = [a for a in range(a_min, a_min + 11 * 40, 11)]
def ok(v):
    d = coeffs(v)
    if d is None: return False
    if max(abs(c) for c in d) > MAXC: return False
    for a in AS:
        x = ev(d, a)
        if x.denominator != 1 or x < 1 or x > N(a): return False
    # leading behaviour of p and N - p for large a
    nd = [11 * c for c in (1, 23, 1, 1)]; diff = [nd[i] - d[i] for i in range(4)]
    for poly in (d, diff):
        for c in reversed(poly):
            if c: 
                if c < 0: return False
                break
    return True
def P(c0, c1=0, c2=0, c3=0): return F(c0 + c1*A0 + c2*A0**2 + c3*A0**3, 1)
a = A0
seeds = set()
for c in range(1, 40): seeds.add(c)
for c in (11, 121, 1331): seeds.add(c)
for i in range(0, 13):
    for j in range(-12, 13): seeds.add(i * a + j)
for v in (11*a, 121*a, 11*a*a + 11*a, a**3 + a*a + 12*a, a**3 + a*a + 23*a, N(a), a*a, 11*a*a, a**3):
    for j in range(-3, 4): seeds.add(v + j)
# residue-specific: (alpha*a + beta)/11 when integral on the class
for al in range(1, 23 if BETA > 11 else 12):
    for be in range(-BETA, BETA + 1):
        if (al * r + be) % 11 == 0: seeds.add((al * a + be) // 11)
S = {v for v in seeds if v >= 1 and ok(v)}
print("seeds", len(S), file=sys.stderr)
for rd in range(rounds):
    K = [x // 11 for x in S if x % 11 == 0 and x < 12 * a**3 // 11]
    new = set()
    for k in K:
        ak = a * k
        for y in S:
            for z in (y + ak, y - ak):
                if z not in S and z not in new and 1 <= z and ok(z): new.add(z)
    S |= new
    print("round", rd, "size", len(S), file=sys.stderr)

# 3-colourability of the hypergraph of polynomial identities a*x + 11*y = 11*z on the pool
vals = sorted(S)
idx = {v: i for i, v in enumerate(vals)}
edges = set()
for x in vals:
    if (A0 * x) % 11: continue
    s = A0 * x // 11
    for y in vals:
        z = y + s
        if z in idx: edges.add(tuple(sorted({idx[x], idx[y], idx[z]})))
edges = sorted(edges)
print(len(vals), "elements,", len(edges), "edges", file=sys.stderr)
cl = [[3*i+1, 3*i+2, 3*i+3] for i in range(len(vals))]
for e in edges:
    for c in range(3): cl.append([-(3*i+c+1) for i in e])
cl.append([1])   # WLOG element 0 has colour 0
with tempfile.TemporaryDirectory() as t:
    p = os.path.join(t, "f.cnf"); q = os.path.join(t, "f.lrat")
    with open(p, "w") as f:
        f.write(f"p cnf {3*len(vals)} {len(cl)}\n")
        for c in cl: f.write(" ".join(map(str, c)) + " 0\n")
    rc = subprocess.run(["cadical", "-q", "--lrat=true", "--binary=false", p, q], stdout=subprocess.DEVNULL).returncode
    print("SAT" if rc == 10 else "UNSAT" if rc == 20 else rc, file=sys.stderr)
