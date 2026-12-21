"""Pools of saturated two-level strength-2 arrays OA(n; 2^(n-1); 2) for tabu.c.

    python3 gen_pool.py 16 > pool16.txt   # all five Hadamard classes of order 16 (random
                                          # greedy generation), every normalising column
    python3 gen_pool.py 24 > pool24.txt   # Paley I (q = 23), H2 x Paley(12), Kronecker forms
    python3 gen_pool.py 32 > pool32.txt   # Sylvester, Paley I (q = 31), H2 x (order-16 classes)

A Hadamard matrix H gives one OA per column c: multiply each row by H[r][c] and drop c.
Designs are de-duplicated by an isomorphism invariant (sorted |J3| and |J4| profiles), so
the pool may hold a few isomorphic copies (harmless) but no exact duplicates.
Output: first line "K n m", then K designs, each n lines of m characters '+'/'-'.
"""
from __future__ import annotations

import itertools
import random
import sys
from collections import Counter


def sylvester(k):
    H = [[1]]
    for _ in range(k):
        H = [r + r for r in H] + [r + [-x for x in r] for r in H]
    return H


def kron(A, B):
    return [[a * b for a in ra for b in rb] for ra in A for rb in B]


def paley1(q):
    # q prime, q = 3 mod 4: order q + 1
    sq = {(x * x) % q for x in range(1, q)}
    chi = lambda x: 0 if x % q == 0 else (1 if x % q in sq else -1)
    Q = [[chi(j - i) for j in range(q)] for i in range(q)]
    n = q + 1
    S = [[0] * n for _ in range(n)]
    for j in range(1, n):
        S[0][j] = 1
        S[j][0] = -1
    for i in range(q):
        for j in range(q):
            S[i + 1][j + 1] = Q[i][j]
    return [[S[i][j] + (1 if i == j else 0) for j in range(n)] for i in range(n)]


def is_hadamard(H):
    n = len(H)
    return all(sum(H[i][k] * H[j][k] for k in range(n)) == (n if i == j else 0)
               for i in range(n) for j in range(i, n))


def random_h16(rng):
    vecs = []
    for comb in itertools.combinations(range(16), 8):
        v = [-1] * 16
        for i in comb:
            v[i] = 1
        vecs.append(v)
    while True:
        cand = vecs[:]
        cols = []
        while cand and len(cols) < 15:
            v = rng.choice(cand)
            cols.append(v)
            cand = [w for w in cand if sum(a * b for a, b in zip(v, w)) == 0]
        if len(cols) == 15:
            return [[1] + [c[r] for c in cols] for r in range(16)]


def designs_from(H):
    n = len(H)
    out = []
    for c in range(n):
        D = [[H[r][j] * H[r][c] for j in range(n) if j != c] for r in range(n)]
        out.append(D)
    return out


def invariant(D):
    n, m = len(D), len(D[0])
    cols = [[D[r][j] for r in range(n)] for j in range(m)]
    j3 = Counter(abs(sum(a * b * c for a, b, c in zip(cols[i], cols[j], cols[k])))
                 for i, j, k in itertools.combinations(range(m), 3))
    if m <= 15:
        j4 = Counter(abs(sum(a * b * c * d for a, b, c, d in zip(cols[i], cols[j], cols[k], cols[l])))
                     for i, j, k, l in itertools.combinations(range(m), 4))
    else:
        j4 = Counter()
    return (tuple(sorted(j3.items())), tuple(sorted(j4.items())))


def main():
    n = int(sys.argv[1])
    rng = random.Random(1)
    Hs = []
    if n == 16:
        Hs.append(sylvester(4))
        for _ in range(int(sys.argv[2]) if len(sys.argv) > 2 else 60):
            Hs.append(random_h16(rng))
    elif n == 24:
        Hs.append(paley1(23))
        Hs.append(kron(sylvester(1), paley1(11)))
    elif n == 32:
        Hs.append(sylvester(5))
        Hs.append(paley1(31))
        for _ in range(int(sys.argv[2]) if len(sys.argv) > 2 else 30):
            Hs.append(kron(sylvester(1), random_h16(rng)))
    for H in Hs:
        assert is_hadamard(H)
    pool, seen = [], set()
    for H in Hs:
        for D in designs_from(H):
            key = invariant(D)
            if key in seen:
                continue
            seen.add(key)
            pool.append(D)
    print(len(pool), n, n - 1)
    for D in pool:
        for r in D:
            print("".join("+" if x > 0 else "-" for x in r))
    print(f"{len(pool)} designs", file=sys.stderr)


if __name__ == "__main__":
    main()
