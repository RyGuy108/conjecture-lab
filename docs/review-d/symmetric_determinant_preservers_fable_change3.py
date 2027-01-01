"""Task H1b, part 1: symmetric_determinant_preservers, the changed sentences.

Own code, exact arithmetic in GF(2^m) (ints and tables) and in GF(2)[x] (ints as
bit masks).  Nothing is imported from the repository.

Checks
  A. (5): det A = Pf(Q(A)) (even n), det A = f(Q(A), d(A)) (odd n).
  B. adj(X) for alternate X: alternate for even n; = p p^T for odd n, with the
     three reasons of the new text (diagonal = p_i^2, symmetric, 2x2 minors 0),
     split by the rank of X; and det A = det X + s^T adj(X) s.
  C. Step 3: Pf(Q + t u^v) = Pf(Q)(1 + t v^T Q^-1 u); the invertible alternate
     matrices span Alt_n; (pf_i(Q)) spans ker Q at rank n - 1; K_v is spanned by
     its elements of rank n - 1; for rank 2 the R with ker Q in ker R are K Q.
  D. Step 4: (8) on maps (2) and (3); the map with d -> L d, Q -> r L Q L^T is
     the map (3) with P = sqrt(L), k = sqrt(r), and k^((n-1)/2) det P = 1.
  E. Step 4 over the field GF(2)(x), which is not perfect: for r != 1 some value
     of (8) is not a square (so no map exists), found at u = 1 or u = x.
  F. Counts of all maps with (1), nothing assumed: (q, n) = (2, 2), (4, 2), (2, 3).
"""
import itertools
import random
import sys
import time

random.seed(20270101)
T0 = time.time()
checks = 0
fails = 0


def ok(cond, msg):
    global checks, fails
    checks += 1
    if not cond:
        fails += 1
        print("FAIL:", msg)


# ---------------------------------------------------------------- GF(2^m)
class GF:
    POLY = {1: 0b11, 2: 0b111, 3: 0b1011, 4: 0b10011}

    def __init__(self, m):
        self.m = m
        self.q = 1 << m
        poly = self.POLY[m]
        q = self.q
        self.mul = [[0] * q for _ in range(q)]
        for a in range(q):
            for b in range(q):
                r = 0
                aa, bb = a, b
                while bb:
                    if bb & 1:
                        r ^= aa
                    bb >>= 1
                    aa <<= 1
                    if aa & q:
                        aa ^= poly
                self.mul[a][b] = r
        self.inv = [0] * q
        for a in range(1, q):
            for b in range(1, q):
                if self.mul[a][b] == 1:
                    self.inv[a] = b
        self.sqrt = [0] * q
        for a in range(q):
            self.sqrt[self.mul[a][a]] = a
        # every element is a square exactly once
        assert sorted(self.mul[a][a] for a in range(q)) == list(range(q))

    def power(self, a, e):
        r = 1
        for _ in range(e):
            r = self.mul[r][a]
        return r


def det(F, M):
    n = len(M)
    if n == 0:
        return 1
    if n == 1:
        return M[0][0]
    mul = F.mul
    if n == 2:
        return mul[M[0][0]][M[1][1]] ^ mul[M[0][1]][M[1][0]]
    r = 0
    for j in range(n):
        if M[0][j]:
            minor = [row[:j] + row[j + 1:] for row in M[1:]]
            r ^= mul[M[0][j]][det(F, minor)]
    return r


def adj(F, M):
    n = len(M)
    A = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            minor = [row[:i] + row[i + 1:] for k, row in enumerate(M) if k != j]
            A[i][j] = det(F, minor)  # characteristic 2: no signs
    return A


def pf(F, M):
    n = len(M)
    if n == 0:
        return 1
    if n % 2:
        return 0
    r = 0
    for j in range(1, n):
        if M[0][j]:
            keep = [k for k in range(n) if k != 0 and k != j]
            sub = [[M[a][b] for b in keep] for a in keep]
            r ^= F.mul[M[0][j]][pf(F, sub)]
    return r


def pf_i(F, M, i):
    keep = [k for k in range(len(M)) if k != i]
    return pf(F, [[M[a][b] for b in keep] for a in keep])


def Qmat(F, A):
    n = len(A)
    return [[0 if k == l else F.mul[A[k][k]][A[l][l]] ^ F.mul[A[k][l]][A[k][l]]
             for l in range(n)] for k in range(n)]


def diag(A):
    return [A[i][i] for i in range(len(A))]


def f_odd(F, Q, d):
    r = 0
    for i in range(len(Q)):
        if d[i]:
            r ^= F.mul[d[i]][pf_i(F, Q, i)]
    return r


def matmul(F, A, B):
    n, m, p = len(A), len(B), len(B[0])
    C = [[0] * p for _ in range(n)]
    for i in range(n):
        for j in range(p):
            s = 0
            for k in range(m):
                s ^= F.mul[A[i][k]][B[k][j]]
            C[i][j] = s
    return C


def transpose(A):
    return [list(r) for r in zip(*A)]


def rank(F, rows):
    rows = [list(r) for r in rows]
    rk = 0
    ncol = len(rows[0]) if rows else 0
    for c in range(ncol):
        piv = None
        for i in range(rk, len(rows)):
            if rows[i][c]:
                piv = i
                break
        if piv is None:
            continue
        rows[rk], rows[piv] = rows[piv], rows[rk]
        iv = F.inv[rows[rk][c]]
        rows[rk] = [F.mul[iv][x] for x in rows[rk]]
        for i in range(len(rows)):
            if i != rk and rows[i][c]:
                fac = rows[i][c]
                rows[i] = [x ^ F.mul[fac][y] for x, y in zip(rows[i], rows[rk])]
        rk += 1
    return rk


def inverse(F, M):
    d = det(F, M)
    a = adj(F, M)
    iv = F.inv[d]
    return [[F.mul[iv][x] for x in row] for row in a]


def sym_from(n, diagv, upper):
    A = [[0] * n for _ in range(n)]
    it = iter(upper)
    for i in range(n):
        A[i][i] = diagv[i]
        for j in range(i + 1, n):
            A[i][j] = A[j][i] = next(it)
    return A


def all_sym(F, n):
    for dv in itertools.product(range(F.q), repeat=n):
        for up in itertools.product(range(F.q), repeat=n * (n - 1) // 2):
            yield sym_from(n, dv, up)


def all_alt(F, n):
    z = [0] * n
    for up in itertools.product(range(F.q), repeat=n * (n - 1) // 2):
        yield sym_from(n, z, up)


def rand_sym(F, n):
    return sym_from(n, [random.randrange(F.q) for _ in range(n)],
                    [random.randrange(F.q) for _ in range(n * (n - 1) // 2)])


def rand_alt(F, n):
    return sym_from(n, [0] * n, [random.randrange(F.q) for _ in range(n * (n - 1) // 2)])


def wedge(F, u, v):
    n = len(u)
    return [[F.mul[u[k]][v[l]] ^ F.mul[u[l]][v[k]] for l in range(n)] for k in range(n)]


def add(A, B):
    return [[x ^ y for x, y in zip(r, s)] for r, s in zip(A, B)]


def scal(F, c, A):
    return [[F.mul[c][x] for x in r] for r in A]


fields = {q: GF(m) for m, q in ((1, 2), (2, 4), (3, 8), (4, 16))}

# ---------------------------------------------------------------- A and B
print("A/B. (5), adj(X), det A = det X + s^T adj(X) s")


def check5(F, A):
    """Returns the rank class of X; checks (5) and every reason of its proof."""
    n = len(A)
    d = diag(A)
    s = [F.sqrt[x] for x in d]
    X = [[A[k][l] ^ F.mul[s[k]][s[l]] for l in range(n)] for k in range(n)]
    Q = Qmat(F, A)
    good = all(X[k][k] == 0 for k in range(n))
    good &= all(F.mul[X[k][l]][X[k][l]] == Q[k][l] for k in range(n) for l in range(n))
    aX = adj(F, X)
    dX = det(F, X)
    dA = det(F, A)
    sas = 0
    for k in range(n):
        for l in range(n):
            sas ^= F.mul[F.mul[s[k]][aX[k][l]]][s[l]]
    good &= dA == dX ^ sas                      # det A = det X + s^T adj(X) s
    good &= aX == transpose(aX)                 # adj(X) symmetric
    if n % 2 == 0:
        good &= all(aX[k][k] == 0 for k in range(n))   # adj(X) alternate
        pX = pf(F, X)
        good &= dX == F.mul[pX][pX]
        good &= F.mul[pX][pX] == pf(F, Q)        # squaring each term
        good &= dA == pf(F, Q)                   # (5), even n
    else:
        good &= dX == 0
        p = [pf_i(F, X, i) for i in range(n)]
        good &= all(aX[i][i] == F.mul[p[i]][p[i]] for i in range(n))
        for i in range(n):
            for j in range(n):
                # 2x2 minor of adj(X) on rows/columns i, j is 0 (rank at most 1)
                good &= F.mul[aX[i][i]][aX[j][j]] == F.mul[aX[i][j]][aX[i][j]]
                good &= aX[i][j] == F.mul[p[i]][p[j]]   # adj(X) = p p^T
        good &= all(F.mul[p[i]][p[i]] == pf_i(F, Q, i) for i in range(n))
        good &= dA == f_odd(F, Q, d)             # (5), odd n
    return good


plan = [  # (q, n, exhaustive or number of random samples)
    (2, 2, None), (2, 3, None), (2, 4, None), (2, 5, 1500),
    (4, 2, None), (4, 3, None), (4, 4, 8000), (4, 5, 1000),
    (8, 2, None), (8, 3, 20000), (8, 4, 5000), (8, 5, 600),
    (16, 3, 3000), (16, 4, 1500),
]
for q, n, samples in plan:
    F = fields[q]
    cnt = 0
    good = True
    gen = all_sym(F, n) if samples is None else (rand_sym(F, n) for _ in range(samples))
    for A in gen:
        cnt += 1
        good &= check5(F, A)
    ok(good, f"(5) over GF({q}), n={n}")
    print(f"  GF({q}) n={n}: {cnt} symmetric matrices ({'all' if samples is None else 'random'})")

# adj(X) over all alternate X, with the ranks that occur
for q, n, samples in [(2, 2, None), (2, 3, None), (2, 4, None), (2, 5, None),
                      (4, 2, None), (4, 3, None), (4, 4, None), (4, 5, 1500),
                      (8, 2, None), (8, 3, None), (8, 4, 8000), (8, 5, 800)]:
    F = fields[q]
    ranks = {}
    good = True
    gen = all_alt(F, n) if samples is None else (rand_alt(F, n) for _ in range(samples))
    extra = []
    if samples is not None and n == 5:
        # alternate matrices of low rank, which random sampling seldom meets
        for _ in range(400):
            u = [random.randrange(F.q) for _ in range(n)]
            v = [random.randrange(F.q) for _ in range(n)]
            extra.append(wedge(F, u, v))
    for X in itertools.chain(gen, extra):
        rk = rank(F, X)
        ranks[rk] = ranks.get(rk, 0) + 1
        aX = adj(F, X)
        good &= aX == transpose(aX)
        if n % 2 == 0:
            good &= all(aX[k][k] == 0 for k in range(n))
        else:
            p = [pf_i(F, X, i) for i in range(n)]
            good &= aX == [[F.mul[p[i]][p[j]] for j in range(n)] for i in range(n)]
            good &= (rk == n - 1) == any(p)
            if rk == n - 1:      # (pf_i) spans the kernel
                good &= all(x == 0 for x in matmul(F, X, [[c] for c in p]) for x in x)
    ok(good, f"adj(X) over GF({q}), n={n}")
    print(f"  GF({q}) n={n}: alternate X by rank {dict(sorted(ranks.items()))}"
          f" ({'all' if samples is None else 'random + low rank'})")

# ---------------------------------------------------------------- C
print(f"  [{time.time() - T0:.1f} s]", flush=True)
print("C. Step 3")
for q, n in [(2, 2), (4, 2), (8, 2), (4, 4), (8, 4), (16, 4), (2, 4)]:
    F = fields[q]
    good = True
    cnt = 0
    for _ in range(400 if n == 4 else 60):
        Qm = rand_alt(F, n)
        if det(F, Qm) == 0:
            continue
        cnt += 1
        Qi = inverse(F, Qm)
        u = [random.randrange(F.q) for _ in range(n)]
        v = [random.randrange(F.q) for _ in range(n)]
        W = wedge(F, u, v)
        vQu = 0
        for a in range(n):
            for b in range(n):
                vQu ^= F.mul[F.mul[v[a]][Qi[a][b]]][u[b]]
        # identity in t: degree at most n/2 in t; test at all t of GF(16) via
        # an embedding is not available for every q, so test at all t of F and
        # also the exact statement "coefficient of t^2 is 0" through Pf(W) = 0.
        for t in range(F.q):
            lhs = pf(F, add(Qm, scal(F, t, W)))
            rhs = F.mul[pf(F, Qm)][1 ^ F.mul[t][vQu]]
            good &= lhs == rhs
        good &= pf(F, W) == 0 if n == 4 else True   # u^v has rank at most 2
    ok(good and cnt > 0, f"Pf(Q + t u^v) over GF({q}), n={n}")
print("  Pf(Q + t u^v) = Pf(Q)(1 + t v^T Q^-1 u): n = 2, 4 over GF(2), 4, 8, 16")


def alt_vec(M):
    n = len(M)
    return [M[i][j] for i in range(n) for j in range(i + 1, n)]


for q, n in [(2, 2), (4, 2), (8, 2), (4, 4), (8, 4), (2, 4)]:
    F = fields[q]
    if q ** (n * (n - 1) // 2) <= 5000:
        inv = [alt_vec(X) for X in all_alt(F, n) if det(F, X)]
    else:
        inv = []
        while len(inv) < 400:
            X = rand_alt(F, n)
            if det(F, X):
                inv.append(alt_vec(X))
    dim = rank(F, inv)
    full = n * (n - 1) // 2
    if q >= n or n == 2:
        ok(dim == full, f"invertible alternate span, GF({q}) n={n}")
    print(f"  span of the invertible alternate matrices, GF({q}) n={n}: dimension {dim} of {full}"
          + ("" if q >= n else "  (|F| < n, outside Theorem 2; for information)"))

# K_v is spanned by its elements of rank n - 1 (n = 3: q = 4, 8; n = 5: q = 8, 16)
for q, n in [(4, 3), (8, 3), (8, 5), (16, 5), (2, 3)]:
    F = fields[q]
    good = True
    for trial in range(6):
        v = [0] * n
        while not any(v):
            v = [random.randrange(F.q) for _ in range(n)]
        elems = []
        if q ** (n * (n - 1) // 2) <= 5000:
            for X in all_alt(F, n):
                if all(x == 0 for x in matmul(F, X, [[c] for c in v]) for x in x) \
                        and rank(F, X) == n - 1:
                    elems.append(alt_vec(X))
        else:
            # Q = G^T Y G kills v when G v = 0; take G with kernel K v
            tries = 0
            while len(elems) < 40 and tries < 4000:
                tries += 1
                G = [[random.randrange(F.q) for _ in range(n)] for _ in range(n - 1)]
                # make G v = 0: subtract the component along a pivot of v
                pv = next(i for i in range(n) if v[i])
                for row in G:
                    s = 0
                    for a in range(n):
                        if a != pv:
                            s ^= F.mul[row[a]][v[a]]
                    row[pv] = F.mul[s][F.inv[v[pv]]]
                Y = rand_alt(F, n - 1)
                X = matmul(F, matmul(F, transpose(G), Y), G)
                if rank(F, X) == n - 1:
                    assert all(x == 0 for x in matmul(F, X, [[c] for c in v]) for x in x)
                    elems.append(alt_vec(X))
        dim = rank(F, elems) if elems else 0
        want = (n - 1) * (n - 2) // 2
        if q >= n:
            good &= dim == want
        elif trial == 0:
            print(f"  (for information, |F| < n) GF({q}) n={n}: K_v rank-(n-1) span {dim} of {want}")
    if q >= n:
        ok(good, f"K_v spanned by rank n-1, GF({q}) n={n}")
print("  K_v is spanned by its elements of rank n - 1: n = 3 over GF(4), GF(8); n = 5 over GF(8), GF(16)")

# rank 2: the R with ker Q inside ker R are the multiples of Q
for q, n in [(2, 3), (4, 3), (2, 5), (4, 4)]:
    F = fields[q]
    good = True
    for _ in range(3):
        while True:
            u = [random.randrange(F.q) for _ in range(n)]
            v = [random.randrange(F.q) for _ in range(n)]
            Qm = wedge(F, u, v)
            if rank(F, Qm) == 2:
                break
        # kernel of Q by brute force
        ker = [w for w in itertools.product(range(F.q), repeat=n)
               if all(x == 0 for x in matmul(F, Qm, [[c] for c in w]) for x in x)]
        mult = {tuple(alt_vec(scal(F, c, Qm))) for c in range(F.q)}
        found = set()
        for R in all_alt(F, n):
            if all(all(x == 0 for x in matmul(F, R, [[c] for c in w]) for x in x) for w in ker[:60]):
                if all(all(x == 0 for x in matmul(F, R, [[c] for c in w]) for x in x) for w in ker):
                    found.add(tuple(alt_vec(R)))
        good &= found == mult
    ok(good, f"rank 2, GF({q}) n={n}")
print("  rank 2: {R : ker Q in ker R} = K Q, n = 3, 4, 5")

# ---------------------------------------------------------------- D
print(f"  [{time.time() - T0:.1f} s]", flush=True)
print("D. Step 4: (8), and the map from (L, r) is the map (3)")


def rand_gl(F, n):
    while True:
        P = [[random.randrange(F.q) for _ in range(n)] for _ in range(n)]
        if det(F, P):
            return P


def map3(F, k, P, A):
    n = len(A)
    s = [F.sqrt[A[i][i]] for i in range(n)]
    g = [[F.mul[k][A[i][j]] ^ F.mul[1 ^ k][F.mul[s[i]][s[j]]] for j in range(n)] for i in range(n)]
    return matmul(F, matmul(F, P, g), transpose(P))


def map2(F, a, P, A):
    return scal(F, a, matmul(F, matmul(F, P, A), transpose(P)))


def rhs8(F, L, r, A, i, j):
    n = len(A)
    mul = F.mul
    v = 0
    for k in range(n):
        v ^= mul[mul[L[i][k]][L[j][k]]][mul[A[k][k]][A[k][k]]]
    for k in range(n):
        for l in range(k + 1, n):
            M = mul[L[i][k]][L[j][l]] ^ mul[L[i][l]][L[j][k]]
            v ^= mul[r][mul[M][mul[A[k][l]][A[k][l]]]]
            v ^= mul[1 ^ r][mul[M][mul[A[k][k]][A[l][l]]]]
    return v


def from_dQ(F, dv, Q):
    """The symmetric matrix with diagonal dv and Q-matrix Q (unique, F perfect)."""
    n = len(dv)
    return [[dv[k] if k == l else F.sqrt[Q[k][l] ^ F.mul[dv[k]][dv[l]]] for l in range(n)]
            for k in range(n)]


for q, n, nL, nA in [(4, 3, 60, 60), (8, 3, 40, 60), (16, 3, 20, 40), (8, 5, 6, 12), (16, 5, 4, 8)]:
    F = fields[q]
    good = True
    half = (n - 1) // 2
    seen_r = set()
    for _ in range(nL):
        L = rand_gl(F, n)
        c = det(F, L)
        # the r with c r^((n-1)/2) = 1: all of them
        rs = [r for r in range(1, F.q) if F.mul[c][F.power(r, half)] == 1]
        for r in rs:
            seen_r.add(r == 1)
            P = [[F.sqrt[x] for x in row] for row in L]
            k = F.sqrt[r]
            good &= det(F, L) == F.mul[det(F, P)][det(F, P)]       # det L = det(P)^2
            good &= F.mul[F.power(k, half)][det(F, P)] == 1         # k^((n-1)/2) det P = 1
            for _ in range(nA):
                A = rand_sym(F, n)
                dv = [x[0] for x in matmul(F, L, [[x] for x in diag(A)])]
                Qn = scal(F, r, matmul(F, matmul(F, L, Qmat(F, A)), transpose(L)))
                B = from_dQ(F, dv, Qn)               # the only matrix with this (d, Q)
                if r != 1:
                    good &= k not in (0, 1)
                    good &= B == map3(F, k, P, A)
                else:
                    good &= B == map3(F, 1, P, A) == matmul(F, matmul(F, P, A), transpose(P))
                for i in range(n):
                    for j in range(n):
                        if i != j:
                            good &= F.mul[B[i][j]][B[i][j]] == rhs8(F, L, r, A, i, j)
    ok(good, f"Step 4 over GF({q}), n={n}")
    print(f"  GF({q}) n={n}: {nL} matrices L, every r with c r^((n-1)/2) = 1, {nA} A each;"
          f" r = 1 met: {True in seen_r}, r != 1 met: {False in seen_r}")

# (8) on maps (2) with a != 1 (then L = a (p_ij^2), r = 1)
for q, n in [(4, 2), (8, 2), (4, 3), (8, 4)]:
    F = fields[q]
    good = True
    for _ in range(30):
        P = rand_gl(F, n)
        a = random.randrange(1, F.q)
        L = [[F.mul[a][F.mul[x][x]] for x in row] for row in P]
        for _ in range(30):
            A = rand_sym(F, n)
            B = map2(F, a, P, A)
            good &= diag(B) == [x[0] for x in matmul(F, L, [[x] for x in diag(A)])]
            good &= Qmat(F, B) == matmul(F, matmul(F, L, Qmat(F, A)), transpose(L))
            for i in range(n):
                for j in range(n):
                    if i != j:
                        good &= F.mul[B[i][j]][B[i][j]] == rhs8(F, L, 1, A, i, j)
    ok(good, f"(8) on maps (2), GF({q}) n={n}")
print("  (8) and d, Q of a P A P^T: n = 2, 3, 4")

# ---------------------------------------------------------------- E
print(f"  [{time.time() - T0:.1f} s]", flush=True)
print("E. Step 4 over GF(2)(x): r != 1 forces a value of (8) that is not a square")
# polynomials over GF(2) as ints (bit k = coefficient of x^k)


def pmul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        b >>= 1
    return r


EVEN_MASK = int("01" * 400, 2)          # bits at even places


def is_square_poly(a):
    # in GF(2)[x] a polynomial is a square iff it has only even powers;
    # GF(2)[x] is integrally closed, so this is also "a square in GF(2)(x)".
    return a & ~EVEN_MASK == 0


def psq(a):
    r = 0
    k = 0
    while a:
        if a & 1:
            r |= 1 << (2 * k)
        a >>= 1
        k += 1
    return r


def pdet(M):
    n = len(M)
    if n == 1:
        return M[0][0]
    r = 0
    for j in range(n):
        if M[0][j]:
            r ^= pmul(M[0][j], pdet([row[:j] + row[j + 1:] for row in M[1:]]))
    return r


X_ = 0b10
stats = {"diag": 0, "u=1": 0, "u=x": 0}
good = True
inst = 0
for n in (3, 5):
    for kind in ("random", "squares"):
        for _ in range(150 if n == 3 else 40):
            while True:
                L = [[random.randrange(8) for _ in range(n)] for _ in range(n)]
                if kind == "squares":
                    L = [[psq(x) for x in row] for row in L]
                if pdet(L):
                    break
            r = random.randrange(2, 16)
            if kind == "squares":
                r = psq(r)
                if r == 1:
                    r = 0b100
            assert r not in (0, 1)
            inst += 1
            witness = None
            # A = E_kk
            for i in range(n):
                for j in range(n):
                    if i != j and witness is None:
                        for k in range(n):
                            if not is_square_poly(pmul(L[i][k], L[j][k])):
                                witness = "diag"
                                break
            if witness is None:
                some_M = False
                for i in range(n):
                    for j in range(i + 1, n):
                        for k in range(n):
                            for l in range(k + 1, n):
                                M = pmul(L[i][k], L[j][l]) ^ pmul(L[i][l], L[j][k])
                                if M:
                                    some_M = True
                                for u, name in ((1, "u=1"), (X_, "u=x")):
                                    val = pmul(L[i][k], L[j][k]) ^ pmul(pmul(L[i][l], L[j][l]), psq(u)) \
                                        ^ pmul(pmul(1 ^ r, M), u)
                                    third = pmul(pmul(1 ^ r, M), u)
                                    # the new sentence: the first two terms are squares, so
                                    # val is a square exactly if the third term is
                                    good &= is_square_poly(val) == is_square_poly(third)
                                    if not is_square_poly(val) and witness is None:
                                        witness = name
                good &= some_M            # some M_(ij,kl) != 0, as L is invertible
            good &= witness is not None
            if witness:
                stats[witness] += 1
ok(good, "GF(2)(x): no map with r != 1")
print(f"  {inst} pairs (L, r) with r != 0, 1 over GF(2)[x], n = 3, 5: a non-square value of (8) found"
      f" at A = E_kk in {stats['diag']}, at u = 1 in {stats['u=1']}, at u = x in {stats['u=x']} cases")

# ---------------------------------------------------------------- F
print(f"  [{time.time() - T0:.1f} s]", flush=True)
print("F. Counts of all maps with (1), nothing assumed")


def count_maps(F, n):
    """All maps phi of S_n(F) into itself with (1), nothing assumed.

    Images of a prefix W are found by backtracking.  W is chosen so that a
    matrix is known from its determinants against W; a full map is then forced
    wherever the images of W separate too (else all candidates are tried), and
    every full map is tested on ALL pairs (numpy is used only to compare tables
    of small whole numbers, which is exact).
    """
    import numpy as np
    S = list(all_sym(F, n))
    N = len(S)

    def key(A):
        return tuple(tuple(r) for r in A)

    dets = {key(A): det(F, A) for A in S}
    code = {}
    D = [[0] * N for _ in range(N)]
    for a in range(N):
        for b in range(N):
            prof = tuple(dets[key(add(S[a], scal(F, t, S[b])))] for t in range(F.q))
            D[a][b] = code.setdefault(prof, len(code))
    Dn = np.array(D, dtype=np.int64)

    def profile(c, imgs):
        return (D[c][c],) + tuple(D[c][w] for w in imgs) + tuple(D[w][c] for w in imgs)

    # greedy prefix W that separates all matrices
    W = []
    while len({profile(a, W) for a in range(N)}) < N:
        best = max(range(N), key=lambda w: len({profile(a, W + [w]) for a in range(N)}))
        W.append(best)
    rest = [a for a in range(N) if a not in W]
    want_prof = {a: profile(a, W) for a in range(N)}
    total = 0
    sols = set()
    img = {}

    def finish():
        nonlocal total
        imgs = [img[w] for w in W]
        table = {}
        for c in range(N):
            table.setdefault(profile(c, imgs), []).append(c)
        choices = []
        for a in rest:
            cands = table.get(want_prof[a], [])
            if not cands:
                return
            choices.append(cands)
        for w in W:                       # the prefix itself must fit its profile
            if profile(img[w], imgs) != want_prof[w]:
                return
        for pick in itertools.product(*choices):
            phi = [0] * N
            for w in W:
                phi[w] = img[w]
            for a, c in zip(rest, pick):
                phi[a] = c
            ph = np.array(phi)
            if np.array_equal(Dn[np.ix_(ph, ph)], Dn):
                total += 1
                sols.add(tuple(phi))

    def rec(pos):
        if pos == len(W):
            finish()
            return
        a = W[pos]
        for c in range(N):
            if D[c][c] != D[a][a]:
                continue
            if all(D[c][img[b]] == D[a][b] and D[img[b]][c] == D[b][a] for b in W[:pos]):
                img[a] = c
                rec(pos + 1)
                del img[a]

    rec(0)
    idx = {key(A): a for a, A in enumerate(S)}
    set2 = set()
    for Pflat in itertools.product(range(F.q), repeat=n * n):
        P = [list(Pflat[i * n:(i + 1) * n]) for i in range(n)]
        dP = det(F, P)
        if not dP:
            continue
        for a_ in range(1, F.q):
            if F.mul[F.power(a_, n)][F.mul[dP][dP]] == 1:
                set2.add(tuple(idx[key(map2(F, a_, P, A))] for A in S))
    return total, len(set2), len(set2 & sols)


for q, n, want, want2 in [(2, 2, 6, 6), (4, 2, 60, 60), (2, 3, 40320, 168)]:
    t1 = time.time()
    total, n2, both = count_maps(fields[q], n)
    ok(total == want and n2 == want2 and both == n2, f"count (q, n) = ({q}, {n}): {total}, {n2}")
    print(f"  (q, n) = ({q}, {n}): {total} maps with (1); {n2} different maps (2), all among them"
          f"  [{time.time() - t1:.1f} s]")

print(f"{checks} checks, {fails} failures, {time.time() - T0:.1f} s")
print("OK" if fails == 0 else "FAIL")
sys.exit(0 if fails == 0 else 1)
