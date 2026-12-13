#!/usr/bin/env python3
"""Find a (2,3,r) triangle subgroup (A4 r=3, S4 r=4, A5 r=5) inside PSL(2,p) acting on the projective line (points 0..p-1, inf=p).
usage: tri.py p r extra out"""
import sys, random
p, r, extra, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
INF = p
def mob(M):
    a, b, c, d = M; perm = []
    for x in range(p + 1):
        if x == INF: num, den = a, c
        else: num, den = (a*x + b) % p, (c*x + d) % p
        perm.append(INF if den == 0 else num * pow(den, p-2, p) % p)
    return perm
def order(P):
    Q = P[:]; o = 1; I = list(range(p+1))
    while Q != I: Q = [P[y] for y in Q]; o += 1
    return o
def comp(P, Q): return [Q[P[x]] for x in range(p+1)]  # P then Q
rnd = random.Random(1)
def rand_psl():
    while True:
        a, b, c = (rnd.randrange(p) for _ in range(3))
        if a == 0: continue
        d = (1 + b*c) * pow(a, p-2, p) % p
        return mob((a, b, c, d))
while True:
    A = rand_psl()
    if order(A) == 2: break
for _ in range(200000):
    B = rand_psl()
    if order(B) == 3 and order(comp(A, B)) == r: break
else: sys.exit("not found")
fix = list(range(p+1, p+1+extra))
with open(out, "w") as f:
    f.write(f"{p+1+extra} 2\n")
    for P in (A, B): f.write(" ".join(map(str, P + fix)) + "\n")
print("ok")
