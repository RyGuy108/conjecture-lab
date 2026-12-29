"""Independent check of the written proof in problems/symmetric_determinant_preservers/PROOF.md.

Run from the repo root:
    uv run python docs/review-d/symmetric_determinant_preservers_fable_check.py

The subject: maps phi (not assumed linear) of the symmetric n x n matrices over a field F into themselves with
    (1)  det(A + tB) = det(phi(A) + t phi(B))  for all A, B and all t in F.
PROOF.md says: for |F| = 3, n = 2, 3 these are the maps a P A P^T with a^n det(P)^2 = 1 (family 2); in characteristic 2
with |F| >= n they are family 2 and, for odd n over a perfect field, the maps P(kA + (1 + k) s s^T)P^T with
s_i = a_ii^(1/2), k != 0, 1, k^((n-1)/2) det P = 1 (family 3).

Everything here is computed from the definitions (matrix entries, the Leibniz sum for the determinant, the recursive
definition of the Pfaffian), with whole numbers only, in fields built in this file (2, 3, 4, 8, 16 elements) and in
the polynomial ring F_2[x] for the remarks on fields that are not perfect. Nothing is imported from the repository.
The recorded file problems/symmetric_determinant_preservers/result.json is read only to compare its numbers.

What is done:
  * all maps with (1) are found by search, with no assumption on the map, for (|F|, n) = (1,*), (2,2), (3,2), (4,2), (8,2),
    (3,3), (2,3), (4,3) and compared with the families. For the larger cases the search fixes the image of the
    identity matrix; this loses nothing, because the maps of the families (checked to have (1)) move the identity
    matrix to every possible image, and maps with (1) can be composed.
    Not done: (2,4), named in RESULT.md under dead ends; this search is too slow there (millions of partial images).
  * every displayed formula of PROOF.md, sections 2 to 5, is tested on all or on random matrices;
  * the steps of section 5 are run on the maps that the search found and on random maps of the families;
  * wrong variants must be noticed. A wrong variant that passes counts as a failure.

One line per check; the last line is "checks: N, failures: F"; exit code 1 if F > 0.
"""

from __future__ import annotations

import json
import random
import sys
from itertools import permutations, product
from pathlib import Path

RECORD = Path("problems/symmetric_determinant_preservers/result.json")
RNG = random.Random(20261228)
CHECKS = 0
FAILURES = 0
NOTICED = 0


def check(name: str, ok: bool) -> bool:
    global CHECKS, FAILURES
    CHECKS += 1
    if not ok:
        FAILURES += 1
    print(("ok    " if ok else "FAIL  ") + name, flush=True)
    return ok


def noticed(name: str, detected: bool) -> None:
    """A wrong variant: it must be detected."""
    global NOTICED
    if check("wrong variant noticed: " + name, detected):
        NOTICED += 1


# ---------------------------------------------------------------------------------------------------------------
# Fields
# ---------------------------------------------------------------------------------------------------------------


class Field:
    """The field with q = 2, 4, 8, 16 elements (bit vectors modulo an irreducible polynomial) or q = 3."""

    def __init__(self, q: int) -> None:
        self.q = q
        r = range(q)
        if q == 3:
            self.char = 3
            self.add = [[(x + y) % 3 for y in r] for x in r]
            self.mul = [[(x * y) % 3 for y in r] for x in r]
        else:
            self.char = 2
            self.bits = q.bit_length() - 1
            modulus = {1: 0b11, 2: 0b111, 3: 0b1011, 4: 0b10011}[self.bits]

            def times(x: int, y: int) -> int:
                out = 0
                while y:
                    if y & 1:
                        out ^= x
                    y >>= 1
                    x <<= 1
                    if x & q:
                        x ^= modulus
                return out

            self.add = [[x ^ y for y in r] for x in r]
            self.mul = [[times(x, y) for y in r] for x in r]
        self.neg = [row.index(0) for row in self.add]
        self.inv = [0] + [self.mul[x].index(1) if 1 in self.mul[x] else -1 for x in range(1, q)]
        if self.char == 2:
            self.sqrt = [-1] * q
            for x in r:
                self.sqrt[self.mul[x][x]] = x

    def power(self, x: int, e: int) -> int:
        out = 1
        for _ in range(e):
            out = self.mul[out][x]
        return out

    def is_field(self) -> bool:
        r, add, mul = range(self.q), self.add, self.mul
        ok = all(add[x][y] == add[y][x] and mul[x][y] == mul[y][x] for x in r for y in r)
        ok = ok and all(add[add[x][y]][z] == add[x][add[y][z]] and mul[mul[x][y]][z] == mul[x][mul[y][z]] for x in r for y in r for z in r)
        ok = ok and all(mul[x][add[y][z]] == add[mul[x][y]][mul[x][z]] for x in r for y in r for z in r)
        ok = ok and all(add[x][0] == x and mul[x][1] == x and add[x][self.neg[x]] == 0 for x in r)
        ok = ok and all(self.inv[x] > 0 and mul[x][self.inv[x]] == 1 for x in range(1, self.q))
        if self.char == 2:
            ok = ok and all(add[x][x] == 0 for x in r) and sorted(mul[x][x] for x in r) == list(r)
        return ok


PERMS: dict[int, list[tuple[tuple[int, ...], int]]] = {}
for _n in range(0, 6):
    PERMS[_n] = [(p, sum(p[i] > p[j] for i in range(_n) for j in range(i + 1, _n)) % 2) for p in permutations(range(_n))]

Matrix = tuple  # a tuple of rows, each a tuple of field elements


def det(F: Field, X: Matrix) -> int:
    """The Leibniz sum."""
    n, mul, add, neg = len(X), F.mul, F.add, F.neg
    total = 0
    for p, odd in PERMS[n]:
        term = 1
        for i in range(n):
            term = mul[term][X[i][p[i]]]
            if not term:
                break
        if term:
            total = add[total][neg[term] if odd else term]
    return total


def mat_mul(F: Field, X: Matrix, Y: Matrix) -> Matrix:
    add, mul = F.add, F.mul
    cols = list(zip(*Y))
    out = []
    for row in X:
        new = []
        for col in cols:
            s = 0
            for a, b in zip(row, col):
                s = add[s][mul[a][b]]
            new.append(s)
        out.append(tuple(new))
    return tuple(out)


def transpose(X: Matrix) -> Matrix:
    return tuple(zip(*X))


def mat_add(F: Field, X: Matrix, Y: Matrix) -> Matrix:
    add = F.add
    return tuple(tuple(add[a][b] for a, b in zip(r, s)) for r, s in zip(X, Y))


def mat_scale(F: Field, t: int, X: Matrix) -> Matrix:
    row = F.mul[t]
    return tuple(tuple(row[a] for a in r) for r in X)


def congruence(F: Field, P: Matrix, X: Matrix, a: int = 1) -> Matrix:
    """a P X P^T."""
    out = mat_mul(F, mat_mul(F, P, X), transpose(P))
    return out if a == 1 else mat_scale(F, a, out)


def identity(n: int) -> Matrix:
    return tuple(tuple(int(i == j) for j in range(n)) for i in range(n))


def unit(n: int, i: int, j: int) -> Matrix:
    """E_ii for i = j, else H_ij = E_ij + E_ji."""
    return tuple(tuple(int((r, c) in ((i, j), (j, i))) for c in range(n)) for r in range(n))


def inverse(F: Field, X: Matrix):
    """Gauss-Jordan; None if X is singular."""
    n, add, mul, neg, inv = len(X), F.add, F.mul, F.neg, F.inv
    rows = [list(X[i]) + [int(i == j) for j in range(n)] for i in range(n)]
    for c in range(n):
        piv = next((i for i in range(c, n) if rows[i][c]), None)
        if piv is None:
            return None
        rows[c], rows[piv] = rows[piv], rows[c]
        s = inv[rows[c][c]]
        rows[c] = [mul[s][x] for x in rows[c]]
        for i in range(n):
            if i != c and rows[i][c]:
                m = neg[rows[i][c]]
                rows[i] = [add[x][mul[m][y]] for x, y in zip(rows[i], rows[c])]
    return tuple(tuple(r[n:]) for r in rows)


def rank_of(F: Field, vectors) -> int:
    """The rank of a list of vectors over F."""
    add, mul, neg, inv = F.add, F.mul, F.neg, F.inv
    basis: dict[int, list[int]] = {}
    for v in vectors:
        v = list(v)
        while True:
            lead = next((i for i, x in enumerate(v) if x), None)
            if lead is None:
                break
            if lead in basis:
                m = neg[v[lead]]
                v = [add[x][mul[m][y]] for x, y in zip(v, basis[lead])]
            else:
                s = inv[v[lead]]
                basis[lead] = [mul[s][x] for x in v]
                break
    return len(basis)


def minor(X: Matrix, i: int, j: int) -> Matrix:
    return tuple(tuple(x for c, x in enumerate(row) if c != j) for r, row in enumerate(X) if r != i)


def random_matrix(F: Field, n: int) -> Matrix:
    return tuple(tuple(RNG.randrange(F.q) for _ in range(n)) for _ in range(n))


def random_invertible(F: Field, n: int) -> Matrix:
    while True:
        P = random_matrix(F, n)
        if det(F, P):
            return P


def random_symmetric(F: Field, n: int, sparse: bool = False) -> Matrix:
    m = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            if not sparse or RNG.randrange(2):
                m[i][j] = m[j][i] = RNG.randrange(F.q)
    return tuple(map(tuple, m))


# ---------------------------------------------------------------------------------------------------------------
# Characteristic 2: d, Q, wedge, Pfaffian, the maps of family 3
# ---------------------------------------------------------------------------------------------------------------


def diag(X: Matrix) -> tuple:
    return tuple(X[i][i] for i in range(len(X)))


def q_of(F: Field, X: Matrix) -> Matrix:
    """Q(A): the alternate matrix with the entries a_kk a_ll + a_kl^2."""
    n, mul = len(X), F.mul
    return tuple(tuple(0 if k == l else mul[X[k][k]][X[l][l]] ^ mul[X[k][l]][X[k][l]] for l in range(n)) for k in range(n))


def wedge(F: Field, u, v) -> Matrix:
    n, mul = len(u), F.mul
    return tuple(tuple(mul[u[k]][v[l]] ^ mul[u[l]][v[k]] for l in range(n)) for k in range(n))


def pfaffian(F: Field, X: Matrix) -> int:
    """Characteristic 2: the expansion along the first row, from the definition as a sum over perfect matchings."""
    n = len(X)
    if n == 0:
        return 1
    if n % 2:
        return 0
    total = 0
    for j in range(1, n):
        if X[0][j]:
            keep = [i for i in range(1, n) if i != j]
            total ^= F.mul[X[0][j]][pfaffian(F, tuple(tuple(X[r][c] for c in keep) for r in keep))]
    return total


def pf_vector(F: Field, X: Matrix) -> tuple:
    return tuple(pfaffian(F, minor(X, i, i)) for i in range(len(X)))


def f_form(F: Field, X: Matrix, d) -> int:
    total = 0
    for x, p in zip(d, pf_vector(F, X)):
        total ^= F.mul[x][p]
    return total


def from_d_q(F: Field, d, X: Matrix) -> Matrix:
    """The symmetric matrix with diagonal d and Q = X (a perfect field)."""
    n = len(d)
    return tuple(tuple(d[k] if k == l else F.sqrt[X[k][l] ^ F.mul[d[k]][d[l]]] for l in range(n)) for k in range(n))


def g_map(F: Field, k: int, X: Matrix) -> Matrix:
    """g(A) = kA + (1 + k) s s^T with s_i = a_ii^(1/2)."""
    n, mul = len(X), F.mul
    s = [F.sqrt[X[i][i]] for i in range(n)]
    return tuple(tuple(mul[k][X[i][j]] ^ mul[1 ^ k][mul[s[i]][s[j]]] for j in range(n)) for i in range(n))


def family3(F: Field, k: int, P: Matrix, X: Matrix) -> Matrix:
    return congruence(F, P, g_map(F, k, X))


def t_list(F: Field, A: Matrix, B: Matrix) -> tuple:
    """T(A, B): all det(A + tB), t in F."""
    return tuple(det(F, mat_add(F, A, mat_scale(F, t, B))) for t in range(F.q))


# Polynomials in t over F: lists of coefficients, lowest first.


def poly_mul(F: Field, a: list, b: list) -> list:
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] = F.add[out[i + j]][F.mul[x][y]]
    return out


def det_poly(F: Field, A: Matrix, B: Matrix) -> list:
    """The coefficients of det(A + tB) as a polynomial in t (Leibniz sum with polynomial entries)."""
    n = len(A)
    total = [0] * (n + 1)
    for p, odd in PERMS[n]:
        term = [1]
        for i in range(n):
            term = poly_mul(F, term, [A[i][p[i]], B[i][p[i]]])
        for e, x in enumerate(term):
            total[e] = F.add[total[e]][F.neg[x] if odd else x]
    return total


# ---------------------------------------------------------------------------------------------------------------
# The space of all symmetric matrices, as numbers, and the search for all maps with (1)
# ---------------------------------------------------------------------------------------------------------------


class Space:
    def __init__(self, F: Field, n: int, cache_rows: bool = True) -> None:
        self.F, self.n, self.q = F, n, F.q
        self.places = [(i, j) for i in range(n) for j in range(i, n)]
        self.size = F.q ** len(self.places)
        self.mats = [self.matrix(x) for x in range(self.size)]
        self.code = {m: x for x, m in enumerate(self.mats)}
        self.det = [det(F, m) for m in self.mats]
        self.scal = [[self.code[mat_scale(F, t, m)] for m in self.mats] for t in range(F.q)]
        self.rows: dict[int, list[int]] = {}
        self.cache_rows = cache_rows
        if F.char != 2:
            self.half = F.q ** (len(self.places) // 2)
            top = self.size // self.half
            self.sums = [[self.slow_sum(x, y) for y in range(top)] for x in range(top)]

    def matrix(self, x: int) -> Matrix:
        out = [[0] * self.n for _ in range(self.n)]
        for i, j in self.places:
            x, digit = divmod(x, self.q)
            out[i][j] = out[j][i] = digit
        return tuple(map(tuple, out))

    def slow_sum(self, x: int, y: int) -> int:
        out, place = 0, 1
        while x or y:
            out += self.F.add[x % self.q][y % self.q] * place
            x, y, place = x // self.q, y // self.q, place * self.q
        return out

    def plus(self, x: int, y: int) -> int:
        """The number of the sum of two matrices. In characteristic 2 the digits are bit groups, so it is x ^ y."""
        if self.F.char == 2:
            return x ^ y
        a, b = divmod(x, self.half)
        c, d = divmod(y, self.half)
        return self.sums[a][c] * self.half + self.sums[b][d]

    def sig(self, y: int, x: int) -> int:
        """det x, and det(y + t x), det(x + t y) for all t != 0, as one number: T(y, x) and T(x, y) without det y."""
        out, q, vals = self.det[x], self.q, self.det
        for t in range(1, q):
            out = (out * q + vals[self.plus(y, self.scal[t][x])]) * q + vals[self.plus(x, self.scal[t][y])]
        return out

    def row(self, y: int) -> list[int]:
        """sig(y, x) for all x."""
        got = self.rows.get(y)
        if got is not None:
            return got
        vals, q = self.det, self.q
        out = vals[:]
        if self.F.char == 2:
            for t in range(1, q):
                st = self.scal[t]
                ty = st[y]
                out = [(o * q + vals[y ^ sx]) * q + vals[x ^ ty] for x, (o, sx) in enumerate(zip(out, st))]
        else:
            plus = self.plus
            for t in range(1, q):
                st = self.scal[t]
                ty = st[y]
                out = [(o * q + vals[plus(y, sx)]) * q + vals[plus(x, ty)] for x, (o, sx) in enumerate(zip(out, st))]
        if self.cache_rows:
            self.rows[y] = out
        return out

    def choose_base(self, first: list[int]) -> list[int]:
        """Matrices b_1, ..., b_m such that x -> (sig(b_i, x))_i has no two equal values. `first` is taken as it is."""
        base, labels = [], [0] * self.size
        distinct = 1
        for b in first + list(range(self.size)):
            if distinct == self.size:
                break
            if b in base:
                continue
            pairs = list(zip(labels, self.row(b)))
            names: dict = {}
            new = [names.setdefault(p, len(names)) for p in pairs]
            if len(names) > distinct or b in first:
                base.append(b)
                labels, distinct = new, len(names)
        if distinct != self.size:
            raise AssertionError("no separating base")
        self.base = base
        self.base_rows = [self.row(b)[:] for b in base]
        self.base_key = {key: x for x, key in enumerate(zip(*self.base_rows))}
        return base

    def tuples(self, first_image=None) -> list[tuple[int, ...]]:
        """All (y_1, ..., y_m) that agree with T among each other like the base does: the only possible images of the base."""
        base, m = self.base, len(self.base)
        own = [self.sig(y, y) for y in range(self.size)]
        cands = [[y for y in range(self.size) if own[y] == own[b]] for b in base]
        if first_image is not None:
            cands[0] = [first_image] if first_image in cands[0] else []
        want = [[self.base_rows[i][base[j]] for j in range(m)] for i in range(m)]
        leaves: list[tuple[int, ...]] = []
        self.nodes = 0

        def go(i: int, images: list[int], cands: list[list[int]]) -> None:
            if i == m:
                leaves.append(tuple(images))
                return
            for y in cands[i]:
                self.nodes += 1
                r = self.row(y)
                nxt, ok = list(cands), True
                for j in range(i + 1, m):
                    w = want[i][j]
                    lst = [z for z in cands[j] if r[z] == w]
                    if not lst:
                        ok = False
                        break
                    nxt[j] = lst
                if ok:
                    go(i + 1, images + [y], nxt)

        go(0, [], cands)
        return leaves

    def complete(self, images: tuple[int, ...]):
        """The only map with (1) that can have these images of the base, or None.

        If phi has (1) and phi(b_i) = y_i, then sig(y_i, phi(x)) = sig(b_i, x) for all i. So z = phi(x) is sent back to x by
        z -> the x with (sig(b_i, x))_i = (sig(y_i, z))_i. This is a map of all matrices onto all matrices, so it is a bijection.
        """
        back = [self.base_key.get(key, -1) for key in zip(*[self.row(y) for y in images])]
        if -1 in back or len(set(back)) != self.size:
            return None
        phi = [0] * self.size
        for z, x in enumerate(back):
            phi[x] = z
        return phi

    def has_property(self, phi: list[int]) -> bool:
        """(1) for all A, B and t, from the table of determinants."""
        if [self.det[z] for z in phi] != self.det:
            return False
        for a in range(self.size):
            r, s = self.row(phi[a]), self.row(a)
            if [r[z] for z in phi] != s:
                return False
        return True

    def table_of(self, f) -> tuple[int, ...]:
        return tuple(self.code[f(m)] for m in self.mats)


def all_gl(F: Field, n: int):
    for entries in product(range(F.q), repeat=n * n):
        P = tuple(entries[n * i : n * (i + 1)] for i in range(n))
        d = det(F, P)
        if d:
            yield P, d


def family2_parameters(F: Field, n: int):
    """All (a, P) with a^n det(P)^2 = 1."""
    for P, d in all_gl(F, n):
        for a in range(1, F.q):
            if F.mul[F.power(a, n)][F.mul[d][d]] == 1:
                yield a, P


# ---------------------------------------------------------------------------------------------------------------
# The steps of section 5, run on one map
# ---------------------------------------------------------------------------------------------------------------


def run_steps(F: Field, n: int, phi, samples: list) -> str:
    """Steps 1 to 4 of section 5 for a map phi of characteristic 2, tested at the matrices `samples`.

    Returns "2" or "3" (the family that step 4 finds) or a text that begins with "fails".
    """
    mul = F.mul
    pairs = [(k, l) for k in range(n) for l in range(k + 1, n)]
    one = identity(n)
    # Step 1: G_ij = adj(phi(I + E_ii))_jj, and d(B) = G d(phi(B)).
    G = []
    for i in range(n):
        image = phi(mat_add(F, one, unit(n, i, i)))
        G.append(tuple(det(F, minor(image, j, j)) for j in range(n)))
    G = tuple(G)
    for B in samples:
        dp = diag(phi(B))
        if tuple(_dot(F, G[i], dp) for i in range(n)) != diag(B):
            return "fails in step 1: d(B) != G d(phi(B))"
    L = inverse(F, G)
    if L is None:
        return "fails in step 1: G is singular"
    LT = transpose(L)
    # Step 2: Q(phi(A)) = L T(Q(A)) L^T with T linear; T is read off at A = E_kl + E_lk.
    GT = transpose(G)
    T = {kl: mat_mul(F, mat_mul(F, G, q_of(F, phi(unit(n, *kl)))), GT) for kl in pairs}
    zero = tuple(tuple(0 for _ in range(n)) for _ in range(n))
    for A in samples:
        QA, image = q_of(F, A), zero
        for k, l in pairs:
            if QA[k][l]:
                image = mat_add(F, image, mat_scale(F, QA[k][l], T[(k, l)]))
        if q_of(F, phi(A)) != mat_mul(F, mat_mul(F, L, image), LT):
            return "fails in step 2: Q(phi(A)) != L T(Q(A)) L^T"
    # Step 3: T is a scalar r; r = 1 for even n; c r^((n-1)/2) = 1 for odd n.
    r = T[pairs[0]][pairs[0][0]][pairs[0][1]]
    if r == 0 or any(T[kl] != mat_scale(F, r, unit(n, *kl)) for kl in pairs):
        return "fails in step 3: T is not a scalar"
    c = det(F, L)
    if n % 2 == 0 and r != 1:
        return "fails in step 3: r != 1 for even n"
    if n % 2 == 1 and mul[c][F.power(r, (n - 1) // 2)] != 1:
        return "fails in step 3: c r^((n-1)/2) != 1"
    # Formula (8).
    for A in samples:
        image = phi(A)
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                total = 0
                for k in range(n):
                    total ^= mul[mul[L[i][k]][L[j][k]]][mul[A[k][k]][A[k][k]]]
                for k, l in pairs:
                    m = mul[L[i][k]][L[j][l]] ^ mul[L[i][l]][L[j][k]]
                    total ^= mul[r][mul[m][mul[A[k][l]][A[k][l]]]] ^ mul[1 ^ r][mul[m][mul[A[k][k]][A[l][l]]]]
                if mul[image[i][j]][image[i][j]] != total:
                    return "fails in formula (8)"
    # Step 4.
    if r != 1:
        P = tuple(tuple(F.sqrt[x] for x in row) for row in L)
        k = F.sqrt[r]
        if mul[F.power(k, (n - 1) // 2)][det(F, P)] != 1 or k in (0, 1):
            return "fails in step 4: the condition on k and P"
        if any(phi(A) != family3(F, k, P, A) for A in samples):
            return "fails in step 4: phi is not the map (3) built from L and r"
        return "3"
    b, P = [], [[0] * n for _ in range(n)]
    for k in range(n):
        lead = next(L[i][k] for i in range(n) if L[i][k])
        b.append(lead)
        for i in range(n):
            P[i][k] = F.sqrt[mul[L[i][k]][F.inv[lead]]]
    a = b[0]
    for k in range(n):
        g = F.sqrt[mul[b[k]][F.inv[a]]]
        for i in range(n):
            P[i][k] = mul[P[i][k]][g]
    P = tuple(map(tuple, P))
    if any(L[i][j] != mul[a][mul[P[i][j]][P[i][j]]] for i in range(n) for j in range(n)):
        return "fails in step 4: L != (a p_ij^2)"
    if mul[F.power(a, n)][mul[det(F, P)][det(F, P)]] != 1:
        return "fails in step 4: a^n det(P)^2 != 1"
    if any(phi(A) != congruence(F, P, A, a) for A in samples):
        return "fails in step 4: phi is not a P A P^T"
    return "2"


def _dot(F: Field, u, v) -> int:
    total = 0
    for x, y in zip(u, v):
        total = F.add[total][F.mul[x][y]]
    return total


# ---------------------------------------------------------------------------------------------------------------
# Linear algebra over F_2 with bit masks (for step 3)
# ---------------------------------------------------------------------------------------------------------------


def gf2_rank(rows) -> int:
    pivots: dict[int, int] = {}
    for row in rows:
        while row:
            h = row.bit_length() - 1
            if h in pivots:
                row ^= pivots[h]
            else:
                pivots[h] = row
                break
    return len(pivots)


def gf2_nullspace(rows, width: int) -> list[int]:
    """A basis of the x with <row, x> = 0 for all rows, by trying all x for small width, else by elimination."""
    pivots: dict[int, int] = {}
    for row in rows:
        while row:
            h = row.bit_length() - 1
            if h in pivots:
                row ^= pivots[h]
            else:
                pivots[h] = row
                break
    # reduce fully
    for h in sorted(pivots):
        for g in pivots:
            if g != h and pivots[g] >> h & 1:
                pivots[g] ^= pivots[h]
    free = [c for c in range(width) if c not in pivots]
    basis = []
    for c in free:
        x = 1 << c
        for h, row in pivots.items():
            if row >> c & 1:
                x |= 1 << h
        basis.append(x)
    return basis


# ---------------------------------------------------------------------------------------------------------------
# The checks
# ---------------------------------------------------------------------------------------------------------------


def checks_fields(fields: dict[int, Field]) -> None:
    for q, F in sorted(fields.items()):
        check(f"the tables for {q} elements are a field" + (", and every element is a square" if q != 3 else ""), F.is_field())


def checks_theorem_1(F3: Field, record) -> None:
    # Lemma 2.6 of the source, used in section 2.
    for n in (2, 3):
        sp = Space(F3, n)
        vectors = [[m[i][j] for i, j in sp.places] for x, m in enumerate(sp.mats) if sp.det[x]]
        check(f"|F| = 3, n = {n}: the invertible symmetric matrices span the space (rank {len(sp.places)})", rank_of(F3, vectors) == len(sp.places))
    # n = 2: all maps by search, no reduction.
    sp = Space(F3, 2)
    sp.choose_base([])
    found = set()
    for images in sp.tuples():
        phi = sp.complete(images)
        if phi is not None and sp.has_property(phi):
            found.add(tuple(phi))
    family = {sp.table_of(lambda m, a=a, P=P: congruence(F3, P, m, a)) for a, P in family2_parameters(F3, 2)}
    check(f"|F| = 3, n = 2: search finds {len(found)} maps with (1); they are exactly the {len(family)} maps a P A P^T (expected 48)", found == family and len(found) == 48)
    compare_record(record, 3, 2, len(found))
    changed = list(next(iter(family)))
    changed[5] = changed[5] + 1 if changed[5] + 1 < sp.size else 0
    noticed("|F| = 3, n = 2: a map of the family with one value changed does not have (1)", not sp.has_property(changed))
    noticed("|F| = 3, n = 2: A -> P A P^T with singular P does not have (1)", not sp.has_property(list(sp.table_of(lambda m: congruence(F3, ((1, 1), (1, 1)), m)))))
    # Step n = 2 of the proof: ab - c^2 = det(a E_11 + b E_22 + c S) for all a, b, c only for S = +-H_12.
    good = []
    for S in sp.mats:
        if all(
            F3.add[F3.mul[a][b]][F3.neg[F3.mul[c][c]]] == det(F3, mat_add(F3, ((a, 0), (0, b)), mat_scale(F3, c, S)))
            for a in range(3)
            for b in range(3)
            for c in range(3)
        ):
            good.append(S)
    check("section 2, n = 2: det(a E_11 + b E_22 + c S) = ab - c^2 for all a, b, c exactly for S = H_12 and S = -H_12", sorted(good) == sorted([((0, 1), (1, 0)), ((0, 2), (2, 0))]))

    # n = 3: search with phi(I) = I; the maps P A P^T move I to every matrix of determinant 1.
    sp = Space(F3, 3)
    one = sp.code[identity(3)]
    orbit, fixing = set(), []
    for P, d in all_gl(F3, 3):
        y = sp.code[congruence(F3, P, identity(3))]
        orbit.add(y)
        if y == one:
            fixing.append(P)
    possible = {y for y in range(sp.size) if sp.det[y] == 1}
    check(f"|F| = 3, n = 3: the maps P A P^T move I to each of the {len(possible)} matrices of determinant 1", orbit == possible)
    noticed("|F| = 3, n = 3: A -> -P A P^T (a = -1, so a^3 det(P)^2 = -1) does not keep the determinant", any(det(F3, congruence(F3, identity(3), m, 2)) != sp.det[x] for x, m in enumerate(sp.mats)))
    sp.choose_base([one])
    found = set()
    for images in sp.tuples(first_image=one):
        phi = sp.complete(images)
        if phi is not None and sp.has_property(phi):
            found.add(tuple(phi))
    family = {sp.table_of(lambda m, P=P: congruence(F3, P, m)) for P in fixing}
    total = len(possible) * len(found)
    check(
        f"|F| = 3, n = 3: search finds {len(found)} maps with (1) and phi(I) = I, exactly the maps P A P^T with P P^T = I; "
        f"so there are {len(possible)} * {len(found)} = {total} maps, all of the form a P A P^T (expected 5616)",
        found == family and total == 5616,
    )
    compare_record(record, 3, 3, total)
    # Rank 1 step: det(A + tB) has degree <= 1 in t for all A exactly if rank B <= 1.
    ok = True
    for x, B in enumerate(sp.mats):
        low = rank_of(F3, B) <= 1
        if low:
            flat = all(not any(det_poly(F3, A, B)[2:]) for A in sp.mats)
        else:
            flat = True
            for A in sp.mats:
                if any(det_poly(F3, A, B)[2:]):
                    flat = False
                    break
        ok = ok and flat == low
    check("section 2, n = 3: det(A + tB) has degree at most 1 in t for all A exactly if B has rank at most 1 (all B)", ok)
    # Step n = 3: the coefficient comparison, with the function equality on F^4 as the hypothesis.
    quads = list(product(range(3), repeat=4))
    ok, solutions = True, 0
    for i, j, k in ((0, 1, 2), (0, 2, 1), (1, 2, 0)):
        H = unit(3, i, j)
        for signs in product((1, 2), repeat=3):
            for S in sp.mats:
                holds = True
                for a, b, c, e in quads:
                    left = F3.mul[e][F3.add[F3.mul[a][b]][F3.neg[F3.mul[c][c]]]]
                    D = [[0] * 3 for _ in range(3)]
                    D[i][i], D[j][j], D[k][k] = F3.mul[a][signs[i]], F3.mul[b][signs[j]], F3.mul[e][signs[k]]
                    if det(F3, mat_add(F3, tuple(map(tuple, D)), mat_scale(F3, c, S))) != left:
                        holds = False
                        break
                expected = signs[k] == 1 and signs[i] == signs[j] and S in (H, mat_scale(F3, 2, H))
                solutions += holds
                ok = ok and holds == expected
    check(f"section 2, n = 3: e(ab - c^2) = det(a e_i E_ii + b e_j E_jj + e e_k E_kk + cS) for all a, b, c, e exactly if e_k = 1, e_i = e_j, S = +-H_ij ({solutions} solutions)", ok and solutions == 12)
    Hsum = mat_add(F3, mat_add(F3, unit(3, 0, 1), unit(3, 0, 2)), unit(3, 1, 2))
    check("section 2: det(H_12 + H_13 + H_23) = 2", det(F3, Hsum) == 2)


def compare_record(record, q: int, n: int, number: int) -> None:
    if record is None:
        return
    listed = [c[2] for c in record.get("counts", []) if c[:2] == [q, n]]
    check(f"result.json lists {listed[0] if listed else 'nothing'} maps for (q, n) = ({q}, {n}); found here: {number}", listed == [number])


def checks_formulas(fields: dict[int, Field]) -> None:
    """(5), (6), (7), section 4 and the formulas of steps 1 and 2, on random and sparse matrices."""
    ok5 = ok6a = ok6b = ok6c = ok7 = ok_s1 = ok_s2 = True
    for q in (2, 4, 8, 16):
        F = fields[q]
        mul = F.mul
        for n in (2, 3, 4, 5):
            for round_ in range(6 if n == 5 else 14):
                A = random_symmetric(F, n, sparse=round_ % 2 == 0)
                B = random_symmetric(F, n, sparse=round_ % 3 == 0)
                dA, dB, QA, QB = diag(A), diag(B), q_of(F, A), q_of(F, B)
                # (5)
                ok5 = ok5 and det(F, A) == (pfaffian(F, QA) if n % 2 == 0 else f_form(F, QA, dA))
                # (6)
                v = tuple(RNG.randrange(q) for _ in range(n))
                if n % 2:
                    ok6b = ok6b and f_form(F, mat_add(F, QA, wedge(F, dA, v)), dA) == f_form(F, QA, dA)
                W = wedge(F, dA, dB)
                for t in range(q):
                    S = mat_add(F, A, mat_scale(F, t, B))
                    t2 = mul[t][t]
                    ok6a = ok6a and q_of(F, S) == mat_add(F, mat_add(F, QA, mat_scale(F, t, W)), mat_scale(F, t2, QB))
                    if n % 2 == 0:
                        value = pfaffian(F, mat_add(F, mat_add(F, QA, mat_scale(F, t, W)), mat_scale(F, t2, QB)))
                    else:
                        value = f_form(F, mat_add(F, QA, mat_scale(F, t2, QB)), tuple(x ^ mul[t][y] for x, y in zip(dA, dB)))
                    ok6c = ok6c and det(F, S) == value
                # Step 1: the coefficient of t in det(A + tB) is sum adj(A)_ii b_ii; for A = I + E_ii it is b_ii.
                coeff = det_poly(F, A, B)[1]
                total = 0
                for i in range(n):
                    total ^= mul[det(F, minor(A, i, i))][B[i][i]]
                ok_s1 = ok_s1 and coeff == total
                i = RNG.randrange(n)
                ok_s1 = ok_s1 and det_poly(F, mat_add(F, identity(n), unit(n, i, i)), B)[1] == B[i][i]
                # Step 2: det(C + tA) = t^2 Q(A)_kl + O(t^3) for C = sum of E_ii, i != k, l.
                k, l = RNG.sample(range(n), 2)
                C = tuple(tuple(int(r == c and r not in (k, l)) for c in range(n)) for r in range(n))
                ok_s2 = ok_s2 and det_poly(F, C, A)[:3] == [0, 0, QA[k][l]]
                # (7): the coefficient of t^2 in det(B + tA) is linear in Q(A) and does not depend on d(A).
                if round_ < 6:
                    A2 = random_symmetric(F, n)
                    lam = RNG.randrange(q)
                    d3 = tuple(RNG.randrange(q) for _ in range(n))
                    A3 = from_d_q(F, d3, mat_add(F, QA, mat_scale(F, lam, q_of(F, A2))))
                    h1, h2, h3 = det_poly(F, B, A)[2], det_poly(F, B, A2)[2], det_poly(F, B, A3)[2]
                    ok7 = ok7 and q_of(F, A3) == mat_add(F, QA, mat_scale(F, lam, q_of(F, A2))) and h3 == h1 ^ mul[lam][h2]
    check("(5): det A = Pf(Q(A)) for even n, = f(Q(A), d(A)) for odd n (n = 2..5; 2, 4, 8, 16 elements)", ok5)
    check("(6): Q(A + tB) = Q(A) + t d(A)^d(B) + t^2 Q(B) for all t", ok6a)
    check("(6): f(Q + d^v, d) = f(Q, d) for odd n", ok6b)
    check("(6): det(A + tB) = Pf(Q(A) + t d(A)^d(B) + t^2 Q(B)) for even n, = f(Q(A) + t^2 Q(B), d(A) + t d(B)) for odd n, all t", ok6c)
    check("(7): the coefficient of t^2 of the polynomial det(B + tA) is a linear function of Q(A) alone", ok7)
    check("step 1: the coefficient of t in det(A + tB) is sum adj(A)_ii b_ii, and b_ii for A = I + E_ii", ok_s1)
    check("step 2: det(C + tA) = t^2 Q(A)_kl + O(t^3) for C = sum of the E_ii with i != k, l", ok_s2)


def checks_section_4(fields: dict[int, Field]) -> None:
    ok_d = ok_q = ok_scale = ok_prop = ok_nonadd = ok_comp = ok_commute = ok_family2 = ok_additive2 = True
    cases = [(4, 3), (8, 3), (16, 3), (8, 5), (4, 5), (16, 5)]
    for q, n in cases:
        F = fields[q]
        mul = F.mul
        for round_ in range(5 if n == 5 else 12):
            k = RNG.randrange(2, q)
            A, B = random_symmetric(F, n, sparse=round_ % 2 == 0), random_symmetric(F, n)
            gA, gB = g_map(F, k, A), g_map(F, k, B)
            ok_d = ok_d and diag(gA) == diag(A)
            ok_q = ok_q and q_of(F, gA) == mat_scale(F, mul[k][k], q_of(F, A))
            factor = F.power(k, n - 1)
            P = random_invertible(F, n)
            # make k^((n-1)/2) det P = 1 by scaling the first row of P
            want = F.inv[F.power(k, (n - 1) // 2)]
            scale = mul[want][F.inv[det(F, P)]]
            P = (tuple(mul[scale][x] for x in P[0]),) + P[1:]
            for t in range(q):
                ok_scale = ok_scale and det(F, mat_add(F, gA, mat_scale(F, t, gB))) == mul[factor][det(F, mat_add(F, A, mat_scale(F, t, B)))]
            ok_prop = ok_prop and t_list(F, family3(F, k, P, A), family3(F, k, P, B)) == t_list(F, A, B)
            # not additive at E_11, E_22: the difference is P (1 + k)(E_12 + E_21) P^T
            E1, E2 = unit(n, 0, 0), unit(n, 1, 1)
            diff = mat_add(F, family3(F, k, P, mat_add(F, E1, E2)), mat_add(F, family3(F, k, P, E1), family3(F, k, P, E2)))
            ok_nonadd = ok_nonadd and diff == congruence(F, P, mat_scale(F, 1 ^ k, unit(n, 0, 1))) and any(any(r) for r in diff)
            # closed under composition: (k, P) after (k2, P2) is (k k2, P P2); g commutes with congruence
            k2 = RNG.randrange(1, q)
            P2 = random_invertible(F, n)
            ok_commute = ok_commute and g_map(F, k, congruence(F, P2, A)) == congruence(F, P2, g_map(F, k, A))
            ok_comp = ok_comp and family3(F, k, P, family3(F, k2, P2, A)) == family3(F, mul[k][k2], mat_mul(F, P, P2), A)
            ok_comp = ok_comp and family3(F, k, P, family3(F, F.inv[k], inverse(F, P), A)) == A
    check("section 4: d(g(A)) = d(A) (n = 3, 5; 4, 8, 16 elements)", ok_d)
    check("section 4: Q(g(A)) = k^2 Q(A)", ok_q)
    check("section 4: det(g(A) + t g(B)) = k^(n-1) det(A + tB) for all t", ok_scale)
    check("section 4: the maps (3) with k^((n-1)/2) det P = 1 have (1) at random pairs, all t (n = 3, 5; 4, 8, 16 elements)", ok_prop)
    check("section 4: the maps (3) are not additive: phi(E_11 + E_22) - phi(E_11) - phi(E_22) = (1 + k) P (E_12 + E_21) P^T != 0", ok_nonadd)
    check("families: g(P A P^T) = P g(A) P^T", ok_commute)
    check("families: (k, P) after (k', P') is (k k', P P'), and (1/k, P^-1) is the inverse: closed under composition", ok_comp)
    for q, n in [(2, 2), (4, 2), (8, 2), (4, 3), (8, 3), (4, 4), (16, 4), (8, 5)]:
        F = fields[q]
        for _ in range(6):
            P = random_invertible(F, n)
            # a with a^n det(P)^2 = 1: take a = 1 and scale the first row of P by 1/det P (then det P = 1)
            P = (tuple(F.mul[F.inv[det(F, P)]][x] for x in P[0]),) + P[1:]
            a = RNG.randrange(1, q)
            # replace P by b^-1-scaled matrix so that a^n det(P)^2 = 1: need det P = a^(-n/2); use the square root
            target = F.inv[F.sqrt[F.power(a, n)]]
            P = (tuple(F.mul[target][x] for x in P[0]),) + P[1:]
            A, B = random_symmetric(F, n), random_symmetric(F, n)
            f2 = lambda m: congruence(F, P, m, a)  # noqa: E731
            ok_family2 = ok_family2 and t_list(F, f2(A), f2(B)) == t_list(F, A, B)
            ok_additive2 = ok_additive2 and f2(mat_add(F, A, B)) == mat_add(F, f2(A), f2(B))
    check("the maps (2) with a^n det(P)^2 = 1 have (1) at random pairs, all t (characteristic 2, n = 2..5)", ok_family2)
    check("the maps (2) are additive, so no map (3) with k != 1 is a map (2): the two families are different", ok_additive2 and ok_nonadd)


def checks_step_3(fields: dict[int, Field]) -> None:
    # Even n: Pf(Q + t u^v) = Pf(Q)(1 + t v^T Q^-1 u) for invertible alternate Q.
    ok = True
    tried = 0
    for q, n in [(2, 2), (4, 2), (8, 2), (2, 4), (4, 4), (8, 4), (16, 4)]:
        F = fields[q]
        mul = F.mul
        for _ in range(12):
            A = random_symmetric(F, n)
            Q = tuple(tuple(0 if i == j else A[i][j] for j in range(n)) for i in range(n))
            Qi = inverse(F, Q)
            if Qi is None:
                continue
            tried += 1
            u = tuple(RNG.randrange(q) for _ in range(n))
            v = tuple(RNG.randrange(q) for _ in range(n))
            bil = _dot(F, v, tuple(_dot(F, row, u) for row in Qi))
            for t in range(q):
                left = pfaffian(F, mat_add(F, Q, mat_scale(F, t, wedge(F, u, v))))
                ok = ok and left == mul[pfaffian(F, Q)][1 ^ mul[t][bil]]
    check(f"step 3, even n: Pf(Q + t u^v) = Pf(Q)(1 + t v^T Q^-1 u) for invertible alternate Q, all t ({tried} cases, n = 2, 4)", ok and tried > 20)
    # The invertible alternate matrices span Alt_n: n = 4 over 2 and 4 elements, all matrices.
    for q in (2, 4):
        F = fields[q]
        pairs = [(i, j) for i in range(4) for j in range(i + 1, 4)]
        vectors = []
        for entries in product(range(q), repeat=6):
            Q = [[0] * 4 for _ in range(4)]
            for (i, j), x in zip(pairs, entries):
                Q[i][j] = Q[j][i] = x
            if pfaffian(F, tuple(map(tuple, Q))):
                vectors.append(entries)
        check(f"step 3: the invertible alternate 4 x 4 matrices over {q} elements span Alt_4 ({len(vectors)} of {q**6} are invertible)", rank_of(F, vectors) == 6)
    # Odd n: Q pf(Q) = 0, and pf(Q) != 0 exactly if rank Q = n - 1.
    ok, seen_full, seen_low = True, 0, 0
    for q, n in [(2, 3), (4, 3), (8, 3), (2, 5), (4, 5), (8, 5)]:
        F = fields[q]
        for round_ in range(40):
            A = random_symmetric(F, n, sparse=round_ % 2 == 0)
            Q = tuple(tuple(0 if i == j else A[i][j] for j in range(n)) for i in range(n))
            if round_ % 4 == 3:  # rank at most 2
                Q = wedge(F, tuple(RNG.randrange(q) for _ in range(n)), tuple(RNG.randrange(q) for _ in range(n)))
            p = pf_vector(F, Q)
            full = rank_of(F, Q) == n - 1
            seen_full += full
            seen_low += not full
            ok = ok and all(_dot(F, row, p) == 0 for row in Q) and (any(p) == full)
    check(f"step 3, odd n: Q pf(Q) = 0, and pf(Q) != 0 exactly if rank Q = n - 1 (n = 3, 5; {seen_full} of rank n - 1, {seen_low} of lower rank)", ok and seen_full > 20 and seen_low > 20)
    # pf_i(L Q L^T) = c (L^-T pf(Q))_i, f(L Q L^T, L d) = c f(Q, d), Pf(L Q L^T) = c Pf(Q), (Lu)^(Lv) = L(u^v)L^T.
    ok = True
    for q, n in [(4, 2), (4, 3), (8, 3), (4, 4), (8, 4), (4, 5), (8, 5)]:
        F = fields[q]
        for _ in range(6):
            L = random_invertible(F, n)
            c = det(F, L)
            A = random_symmetric(F, n)
            Q = tuple(tuple(0 if i == j else A[i][j] for j in range(n)) for i in range(n))
            d = tuple(RNG.randrange(q) for _ in range(n))
            u = tuple(RNG.randrange(q) for _ in range(n))
            LQL = congruence(F, L, Q)
            Ld = tuple(_dot(F, row, d) for row in L)
            Lu = tuple(_dot(F, row, u) for row in L)
            ok = ok and wedge(F, Lu, Ld) == congruence(F, L, wedge(F, u, d))
            if n % 2:
                ok = ok and f_form(F, LQL, Ld) == F.mul[c][f_form(F, Q, d)]
            else:
                ok = ok and pfaffian(F, LQL) == F.mul[c][pfaffian(F, Q)]
    check("step 3: f(L Q L^T, L d) = det(L) f(Q, d), Pf(L Q L^T) = det(L) Pf(Q), (Lu)^(Lv) = L (u^v) L^T", ok)

    # The linear part of the argument for odd n, over F_2 with bit masks. The systems have coefficients in F_2, so their
    # ranks are the same over every field of characteristic 2.
    for n, weight in ((3, 3), (5, 5), (7, 2)):
        pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
        index = {p: i for i, p in enumerate(pairs)}
        D = len(pairs)

        def k_v(v: int) -> list[int]:
            rows = []
            for i in range(n):
                row = 0
                for b in range(n):
                    if b != i and v >> b & 1:
                        row |= 1 << index[(min(i, b), max(i, b))]
                rows.append(row)
            return gf2_nullspace(rows, D)

        equations = []
        spanned = True
        for v in range(1, 2**n):
            basis = k_v(v)
            spanned = spanned and len(basis) == (n - 1) * (n - 2) // 2
            if bin(v).count("1") > weight:
                continue
            for Qm in basis:
                for i in range(n):
                    eq = 0
                    for b in range(n):
                        if b != i and v >> b & 1:
                            I = index[(min(i, b), max(i, b))]
                            for J in range(D):
                                if Qm >> J & 1:
                                    eq |= 1 << (I * D + J)
                    equations.append(eq)
        nullity = D * D - gf2_rank(equations)
        which = "all v != 0" if weight == n else f"the v with at most {weight} entries 1"
        check(f"step 3, odd n = {n}: the linear maps T of Alt_n with T(K_v) in K_v for {which} in F_2^n are the scalars (solution space of dimension {nullity})", nullity == 1 and spanned)
    # K_v is spanned by its elements of rank n - 1 (n = 5, F_2, all v), and for Q of rank 2 the R with ker Q in ker R are the multiples of Q.
    F = fields[2]
    n = 5
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
    index = {p: i for i, p in enumerate(pairs)}

    def matrix_of(mask: int) -> Matrix:
        Q = [[0] * n for _ in range(n)]
        for (a, b), i in index.items():
            if mask >> i & 1:
                Q[a][b] = Q[b][a] = 1
        return tuple(map(tuple, Q))

    ok_span, ok_rank2, rank2_seen = True, True, 0
    by_kernel: dict[tuple, list[int]] = {}
    for mask in range(2 ** len(pairs)):
        Q = matrix_of(mask)
        kernel = tuple(v for v in range(1, 2**n) if all(sum(Q[i][b] for b in range(n) if v >> b & 1) % 2 == 0 for i in range(n)))
        by_kernel.setdefault(kernel, []).append(mask)
    for v in range(1, 2**n):
        members = [mask for kernel, masks in by_kernel.items() if v in kernel for mask in masks]
        full = [mask for kernel, masks in by_kernel.items() if kernel == (v,) for mask in masks]
        ok_span = ok_span and gf2_rank(full) == gf2_rank(members) == 6
    for kernel, masks in by_kernel.items():
        if len(kernel) == 7:  # rank 2
            rank2_seen += len(masks)
            inside = [mask for other, ms in by_kernel.items() if set(kernel) <= set(other) for mask in ms]
            ok_rank2 = ok_rank2 and sorted(inside) == sorted([0, masks[0]]) and len(masks) == 1
    check("step 3, n = 5 over F_2: every K_v has dimension 6 and is spanned by its elements of rank 4 (all 31 v)", ok_span)
    check(f"step 3, n = 5 over F_2: for Q of rank 2 the R with ker Q in ker R are 0 and Q (all {rank2_seen} such Q)", ok_rank2 and rank2_seen == 155)

    # Wrong T for odd n: pf_i(Q) = c pf_i(TQ) for all Q must fail unless T is a scalar r with c r^((n-1)/2) = 1.
    for q, n in [(4, 3), (4, 5), (8, 5)]:
        F = fields[q]
        mul = F.mul
        pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
        tests = []
        for _ in range(40):
            A = random_symmetric(F, n)
            tests.append(tuple(tuple(0 if i == j else A[i][j] for j in range(n)) for i in range(n)))

        def holds(T, c: int) -> bool:
            return all(pf_vector(F, Q) == tuple(mul[c][x] for x in pf_vector(F, T(Q))) for Q in tests)

        r = 2
        c_good = F.inv[F.power(r, (n - 1) // 2)]
        check(f"step 3, n = {n}, {q} elements: T = r with c r^((n-1)/2) = 1 gives pf_i(Q) = c pf_i(TQ)", holds(lambda Q: mat_scale(F, r, Q), c_good))
        every_c = range(1, q)

        def swap(Q):
            Q = [list(row) for row in Q]
            Q[0][1], Q[0][2] = Q[0][2], Q[0][1]
            Q[1][0], Q[2][0] = Q[2][0], Q[1][0]
            return tuple(map(tuple, Q))

        def one_entry(Q):
            Q = [list(row) for row in Q]
            Q[0][1] = Q[1][0] = mul[2][Q[0][1]]
            return tuple(map(tuple, Q))

        M = tuple(tuple((2 if i == 0 else 1) if i == j else 0 for j in range(n)) for i in range(n))
        shear = tuple(tuple(1 if i == j or (i, j) == (0, 1) else 0 for j in range(n)) for i in range(n))
        wrong = {
            "exchange of the entries 12 and 13": swap,
            "one entry multiplied by w": one_entry,
            "Q -> M Q M^T with M = diag(w, 1, ..., 1)": lambda Q: congruence(F, M, Q),
            "Q -> M Q M^T with M = I + E_12": lambda Q: congruence(F, shear, Q),
            "Q -> r Q with the wrong c": None,
        }
        for name, T in wrong.items():
            if T is None:
                bad = not any(holds(lambda Q: mat_scale(F, r, Q), c) for c in every_c if c != c_good)
            else:
                bad = not any(holds(T, c) for c in every_c)
            noticed(f"step 3, n = {n}, {q} elements: T = {name} does not give pf_i(Q) = c pf_i(TQ) for any c", bad)


def classify_small(fields: dict[int, Field], record) -> None:
    """All maps with (1) for (q, n) = (2, 2), (4, 2), by search without any reduction; then the steps of section 5 on each."""
    for q, n, expected in ((2, 2, 6), (4, 2, 60)):
        F = fields[q]
        sp = Space(F, n)
        sp.choose_base([])
        found = set()
        for images in sp.tuples():
            phi = sp.complete(images)
            if phi is not None and sp.has_property(phi):
                found.add(tuple(phi))
        family = {sp.table_of(lambda m, a=a, P=P: congruence(F, P, m, a)) for a, P in family2_parameters(F, n)}
        check(f"|F| = {q}, n = {n}: search finds {len(found)} maps with (1); they are exactly the {len(family)} maps a P A P^T (expected {expected})", found == family and len(found) == expected)
        compare_record(record, q, n, len(found))
        kinds = [run_steps(F, n, lambda m, phi=phi: sp.mats[phi[sp.code[m]]], sp.mats) for phi in sorted(found)]
        check(f"|F| = {q}, n = {n}: steps 1 to 4 of section 5 hold for each of these maps at all matrices and rebuild it as a map (2)", all(kind == "2" for kind in kinds))
        # wrong variants, each tested for all pairs of matrices
        some = sorted(family)[len(family) // 2]
        changed = list(some)
        changed[3] ^= 1
        noticed(f"|F| = {q}, n = {n}: a map of the family with one value changed does not have (1)", not sp.has_property(changed))
        if q == 4:
            wrong_scalar = sp.table_of(lambda m: congruence(F, identity(2), m, 2))
            noticed("|F| = 4, n = 2: A -> wA (a^n det(P)^2 = w^2 != 1) does not have (1)", not sp.has_property(list(wrong_scalar)))
            ok = True
            for k in (2, 3):
                P = ((F.inv[k], 0), (0, 1))  # then det(P g(A) P^T) = det A for all A
                table = list(sp.table_of(lambda m, k=k, P=P: family3(F, k, P, m)))
                keeps_det = [sp.det[z] for z in table] == sp.det
                ok = ok and keeps_det and not sp.has_property(table) and tuple(table) not in found
            noticed("|F| = 4, n = 2 (even): P(kA + (1 + k) s s^T)P^T with k det P = 1 keeps det A but does not have (1), for k = w and w + 1", ok)
            frob = list(sp.table_of(lambda m: tuple(tuple(F.mul[x][x] for x in row) for row in m)))
            noticed("|F| = 4, n = 2: A -> (a_ij^2) does not have (1)", not sp.has_property(frob))
        # A -> A + C keeps det(A + B) for all pairs (t = 1), since C + C = 0, but not det A.
        shifted = [x ^ 1 for x in range(sp.size)]
        at_one = all(sp.det[shifted[a] ^ shifted[b]] == sp.det[a ^ b] for a in range(sp.size) for b in range(sp.size))
        noticed(f"|F| = {q}, n = {n}: A -> A + E_11 has the condition for t = 1 and all pairs, but not (1)" + (" (it fails for t = 0 only)" if q == 2 else ""), at_one and not sp.has_property(shifted))
        if q == 2:
            # Every map that keeps det A (the condition for t = 0), one by one: 4^8 maps. Here t takes the values 0 and 1 only.
            classes = [[y for y in range(sp.size) if sp.det[y] == sp.det[x]] for x in range(sp.size)]
            direct, others = set(), []
            for phi in product(*classes):
                if all(sp.det[phi[a] ^ phi[b]] == sp.det[a ^ b] for a in range(sp.size) for b in range(a)):
                    direct.add(phi)
                else:
                    others.append(phi)
            check(f"|F| = 2, n = 2: of the {len(direct) + len(others)} maps that keep det A, tried one by one, exactly the 6 maps found by the search also keep det(A + B)", direct == found and len(direct) + len(others) == 4**8)
            noticed(f"|F| = 2, n = 2: each of the {len(others)} maps that keep det A but fail for t = 1 only is rejected by the test used for the larger cases", not any(sp.has_property(list(phi)) for phi in others))
    for q in (2, 4, 8):
        sp = Space(fields[q], 1)
        sp.choose_base([])
        found = {tuple(phi) for images in sp.tuples() if (phi := sp.complete(images)) is not None and sp.has_property(phi)}
        check(f"|F| = {q}, n = 1: the only map with (1) is the identity", found == {tuple(range(q))})


def classify_8_2(F: Field) -> None:
    """|F| = 8, n = 2: all maps with (1); the search fixes phi(I)."""
    n = 2
    sp = Space(F, n)
    one, alt = sp.code[identity(2)], sp.code[((0, 1), (1, 0))]
    orbit, fixing = set(), {}
    for a, P in family2_parameters(F, n):
        y = sp.code[congruence(F, P, identity(2), a)]
        orbit.add(y)
        if y == one:
            fixing[sp.table_of(lambda m, a=a, P=P: congruence(F, P, m, a))] = (a, P)
    possible = {y for y in range(sp.size) if sp.det[y] == 1}
    check(f"|F| = 8, n = 2: the maps (2) move I to each matrix of determinant 1 but H_12 ({len(orbit)} of {len(possible)})", orbit == possible - {alt} and len(orbit) == 63)
    sp.choose_base([one])
    found = set()
    for images in sp.tuples(first_image=one):
        phi = sp.complete(images)
        if phi is not None and sp.has_property(phi):
            found.add(tuple(phi))
    to_alt = [images for images in sp.tuples(first_image=alt) if (phi := sp.complete(images)) is not None and sp.has_property(phi)]
    total = len(orbit) * len(found) + len(to_alt)
    check(
        f"|F| = 8, n = 2: search finds {len(found)} maps with (1) and phi(I) = I, exactly the maps (2) that fix I, and {len(to_alt)} with phi(I) = H_12; "
        f"so there are {len(orbit)} * {len(found)} = {total} maps, all of the form a P A P^T (expected 504)",
        found == set(fixing) and not to_alt and total == 504,
    )
    kinds = [run_steps(F, n, lambda m, phi=phi: sp.mats[phi[sp.code[m]]], sp.mats) for phi in sorted(found)]
    check("|F| = 8, n = 2: steps 1 to 4 of section 5 hold for each of these maps at all matrices and rebuild it as a map (2)", all(kind == "2" for kind in kinds))


def classify_2_3(F: Field) -> None:
    """|F| = 2 < n = 3, outside Theorem 2: the numbers of section 6, and the maps for which (1) is an identity of polynomials."""
    n = 3
    sp = Space(F, n)
    one = sp.code[identity(3)]
    orbit, fixing = set(), set()
    family = set()
    for P, _ in all_gl(F, n):
        y = sp.code[congruence(F, P, identity(3))]
        orbit.add(y)
        table = sp.table_of(lambda m, P=P: congruence(F, P, m))
        family.add(table)
        if y == one:
            fixing.add(table)
    possible = {y for y in range(sp.size) if sp.det[y] == 1}
    check(f"|F| = 2, n = 3: the {len(family)} maps P A P^T move I to each of the {len(possible)} matrices of determinant 1", orbit == possible and len(family) == 168)
    sp.choose_base([one])
    found = []
    for images in sp.tuples(first_image=one):
        phi = sp.complete(images)
        if phi is not None and sp.has_property(phi):
            found.append(tuple(phi))
    total = len(possible) * len(found)
    check(
        f"section 6: |F| = 2, n = 3: search finds {len(found)} maps with (1) and phi(I) = I, so {len(possible)} * {len(found)} = {total} maps with (1) (PROOF.md: 40320), "
        f"of which {len(possible)} * {len(fixing)} = {len(possible) * len(fixing)} are maps (2) (PROOF.md: 168)",
        total == 40320 and len(possible) * len(fixing) == 168 and fixing <= set(found),
    )
    noticed("|F| = 2 < n = 3: there are maps with (1) that are not maps (2), so |F| >= n cannot be dropped", any(phi not in fixing for phi in found))
    shifted = [x ^ 1 for x in range(sp.size)]
    at_one = all(sp.det[shifted[a] ^ shifted[b]] == sp.det[a ^ b] for a in range(sp.size) for b in range(sp.size))
    noticed("|F| = 2, n = 3: A -> A + E_11 has the condition for t = 1 and all pairs, but not (1) (it fails for t = 0 only)", at_one and not sp.has_property(shifted))
    # With (1) as an identity of polynomials in t, section 5 applies as it stands (it uses |F| >= n only for this). Then r = 1 over F_2.
    polys = [[tuple(det_poly(F, A, B)) for B in sp.mats] for A in sp.mats]
    as_polynomials = [phi for phi in found if all(polys[phi[a]][phi[b]] == polys[a][b] for a in range(sp.size) for b in range(sp.size))]
    check(
        f"section 5 over F_2, n = 3: of the {len(found)} maps with phi(I) = I, those for which (1) is an identity of polynomials in t are exactly the {len(fixing)} maps (2)",
        set(as_polynomials) == fixing,
    )
    kinds = [run_steps(F, n, lambda m, phi=phi: sp.mats[phi[sp.code[m]]], sp.mats) for phi in as_polynomials]
    check("section 5 over F_2, n = 3: steps 1 to 4 hold for these maps and rebuild each as a map (2)", all(kind == "2" for kind in kinds))
    others = [phi for phi in found if phi not in fixing]
    failing = sum(run_steps(F, n, lambda m, phi=phi: sp.mats[phi[sp.code[m]]], sp.mats).startswith("fails") for phi in others[:200])
    noticed(f"|F| = 2 < n = 3: the steps of section 5 fail for maps with (1) that are not maps (2) ({failing} of the first {min(200, len(others))})", failing == min(200, len(others)) and failing > 0)


def classify_4_3(F: Field, record) -> None:
    """|F| = 4, n = 3: all maps with (1). The smallest case with the second family."""
    n = 3
    mul = F.mul
    sp = Space(F, n, cache_rows=False)
    vals, size = sp.det, sp.size
    one = sp.code[identity(3)]
    # The recorded example, for all pairs of matrices: phi(tB) = t phi(B) for all t, B; det(phi(A) + phi(B)) = det(A + B) for all A, B.
    k0, P0 = 2, ((3, 0, 0), (0, 1, 0), (0, 0, 1))
    if record is not None:
        k0, P0 = record["example"]["k"], tuple(map(tuple, record["example"]["p"]))
    phi0 = [sp.code[family3(F, k0, P0, m)] for m in sp.mats]
    homogeneous = all(phi0[sp.scal[t][b]] == sp.scal[t][phi0[b]] for t in range(4) for b in range(size))
    keeps = [vals[z] for z in phi0] == vals
    everything = range(size)
    pairs_ok = all(list(map(vals.__getitem__, map(b.__xor__, everything))) == list(map(vals.__getitem__, map(phi0[b].__xor__, phi0))) for b in everything)
    additive = all(phi0[b ^ x] == phi0[b] ^ phi0[x] for b in (sp.code[unit(3, 0, 0)],) for x in everything)
    check(f"|F| = 4, n = 3: the recorded map (k = {k0}, P = {[list(r) for r in P0]}) has (1) for all {size}^2 pairs and all t, and is not additive", homogeneous and keeps and pairs_ok and not additive)
    g_w = [sp.code[g_map(F, 2, m)] for m in sp.mats]
    g_w2 = [sp.code[g_map(F, 3, m)] for m in sp.mats]
    check("|F| = 4, n = 3: g with k = w + 1 is g with k = w applied twice, and three times is the identity (all matrices)", [g_w[z] for z in g_w] == g_w2 and [g_w[z] for z in g_w2] == list(everything))

    # Wrong variants, on all pairs with B fixed in a small list (enough to fail), or on the determinant alone.
    def fails_somewhere(table: list[int]) -> bool:
        if [vals[z] for z in table] != vals:
            return True
        for b in everything:
            row = sp.row(b)
            other = sp.row(table[b])
            if [other[z] for z in table] != row:
                return True
        return False

    noticed("|F| = 4, n = 3: the map (3) with k = w and P = I (k det P != 1) does not have (1)", fails_somewhere(g_w))
    noticed("|F| = 4, n = 3: k = 0, that is A -> s s^T, does not have (1)", fails_somewhere([sp.code[g_map(F, 0, m)] for m in sp.mats]))
    with_d = [sp.code[congruence(F, P0, tuple(tuple(mul[k0][m[i][j]] ^ mul[1 ^ k0][mul[m[i][i]][m[j][j]]] for j in range(3)) for i in range(3)))] for m in sp.mats]
    noticed("|F| = 4, n = 3: the map (3) with d d^T in place of s s^T does not have (1)", fails_somewhere(with_d))
    frob = [sp.code[tuple(tuple(mul[x][x] for x in row) for row in m)] for m in sp.mats]
    noticed("|F| = 4, n = 3: A -> (a_ij^2) does not have (1)", fails_somewhere(frob))

    def twisted(m):
        # (d, Q) -> (d, TQ) with T the exchange of the entries 12 and 13: T is not a scalar
        Qm = [list(row) for row in q_of(F, m)]
        Qm[0][1], Qm[0][2] = Qm[0][2], Qm[0][1]
        Qm[1][0], Qm[2][0] = Qm[2][0], Qm[1][0]
        return from_d_q(F, diag(m), tuple(map(tuple, Qm)))

    noticed("|F| = 4, n = 3: (d, Q) -> (d, TQ) with T not a scalar does not have (1)", fails_somewhere([sp.code[twisted(m)] for m in sp.mats]))
    noticed("|F| = 4, n = 3: A -> A + E_11 has the condition for t = 1 and all pairs (C + C = 0), but not (1)", fails_somewhere([x ^ 1 for x in everything]))
    changed = phi0[:]
    changed[1234] ^= 16
    noticed("|F| = 4, n = 3: the recorded map with one value changed does not have (1)", fails_somewhere(changed))

    # The maps of the families move I to every matrix of determinant 1 (breadth first, with a few generators).
    cyc = ((0, 1, 0), (0, 0, 1), (1, 0, 0))
    swp = ((0, 1, 0), (1, 0, 0), (0, 0, 1))
    generators = [
        lambda m: congruence(F, ((1, 1, 0), (0, 1, 0), (0, 0, 1)), m),
        lambda m: congruence(F, ((1, 2, 0), (0, 1, 0), (0, 0, 1)), m),
        lambda m: congruence(F, cyc, m),
        lambda m: congruence(F, swp, m),
        lambda m: family3(F, k0, P0, m),
    ]
    check("|F| = 4, n = 3: the four matrices used as generators have determinant 1", all(det(F, g(identity(3))) == 1 for g in generators[:4]) and det(F, cyc) == det(F, swp) == 1)
    orbit, frontier = {identity(3)}, [identity(3)]
    while frontier:
        new = []
        for m in frontier:
            for g in generators:
                image = g(m)
                if image not in orbit:
                    orbit.add(image)
                    new.append(image)
        frontier = new
    possible = {sp.mats[y] for y in everything if vals[y] == 1}
    check(f"|F| = 4, n = 3: maps of the two families move I to each of the {len(possible)} matrices of determinant 1", orbit == possible)

    # All possible images of a base under a map with (1) and phi(I) = I, and for each one a map of a family with these images.
    first = [one] + [sp.code[unit(3, i, i)] for i in range(3)] + [sp.code[unit(3, i, j)] for i in range(3) for j in range(i + 1, 3)]
    base = sp.choose_base(first)
    leaves = sp.tuples(first_image=one)
    kinds = {"2": 0, "3": 0, "none": 0}
    for images in leaves:
        image = dict(zip(base, images))
        cols = [diag(sp.mats[image[first[1 + k]]]) for k in range(3)]  # d(phi(E_kk)) = column k of L
        L = transpose(tuple(cols))
        P = tuple(tuple(F.sqrt[x] for x in row) for row in L)
        N = congruence(F, L, unit(3, 0, 1))
        Qimage = q_of(F, sp.mats[image[first[4]]])
        spot = next(((i, j) for i in range(3) for j in range(3) if N[i][j]), None)
        r = mul[Qimage[spot[0]][spot[1]]][F.inv[N[spot[0]][spot[1]]]] if spot else 0
        k = F.sqrt[r]
        good = k != 0 and det(F, P) != 0 and mul[k][det(F, P)] == 1 and all(sp.code[family3(F, k, P, sp.mats[b])] == y for b, y in image.items())
        kinds["none" if not good else ("2" if k == 1 else "3")] += 1
    total = len(possible) * len(leaves)
    check(
        f"|F| = 4, n = 3: a base of {len(base)} matrices has {len(leaves)} possible images under maps with (1) and phi(I) = I; each belongs to a map of a family: "
        f"{kinds['2']} maps (2), {kinds['3']} maps (3), {kinds['none']} others. So there are {len(possible)} * {len(leaves)} = {total} maps with (1) (expected 181440), "
        f"{len(possible) * kinds['2']} maps (2) and {len(possible) * kinds['3']} maps (3)",
        kinds["none"] == 0 and total == 181440 and kinds["3"] == 2 * kinds["2"] and len(possible) * kinds["2"] == 60480,
    )
    # Steps of section 5 on some maps of both families, all matrices.
    ok = True
    for k, P in [(1, ((1, 1, 0), (0, 1, 0), (0, 0, 1))), (k0, P0), (3, ((2, 1, 0), (0, 1, 1), (0, 0, 1))), (2, ((0, 3, 0), (1, 1, 0), (2, 0, 1)))]:
        want = "2" if k == 1 else "3"
        if mul[k][det(F, P)] != 1:
            ok = False
        table = [family3(F, k, P, m) for m in sp.mats]
        ok = ok and run_steps(F, n, lambda m, table=table: table[sp.code[m]], sp.mats) == want
    check("|F| = 4, n = 3: steps 1 to 4 of section 5 hold for four maps of the two families at all matrices and rebuild each from L and r", ok)


def checks_steps_random(fields: dict[int, Field]) -> None:
    """Steps 1 to 4 on random maps of the families in larger spaces, at random matrices."""
    ok2 = ok3 = True
    wrong_seen = True
    for q, n in [(8, 2), (16, 2), (8, 3), (16, 3), (4, 4), (8, 4), (16, 4), (8, 5), (16, 5)]:
        F = fields[q]
        mul = F.mul
        samples = [random_symmetric(F, n, sparse=i % 2 == 0) for i in range(12 if n == 5 else 40)]
        samples += [unit(n, i, j) for i in range(n) for j in range(i, n)] + [identity(n)]
        for _ in range(2 if n == 5 else 4):
            P = random_invertible(F, n)
            a = RNG.randrange(1, q)
            target = F.inv[F.sqrt[F.power(a, n)]]
            P = (tuple(mul[mul[target][F.inv[det(F, P)]]][x] for x in P[0]),) + P[1:]
            ok2 = ok2 and run_steps(F, n, lambda m: congruence(F, P, m, a), samples) == "2"
            if n % 2:
                k = RNG.randrange(2, q)
                want = F.inv[F.power(k, (n - 1) // 2)]
                P3 = (tuple(mul[mul[want][F.inv[det(F, P)]]][x] for x in P[0]),) + P[1:]
                ok3 = ok3 and run_steps(F, n, lambda m: family3(F, k, P3, m), samples) == "3"
                # wrong: the condition with k^(n-1) in place of k^((n-1)/2)
                want_bad = F.inv[F.power(k, n - 1)]
                if want_bad != want:
                    Pbad = (tuple(mul[mul[want_bad][F.inv[det(F, P)]]][x] for x in P[0]),) + P[1:]
                    bad_fails = any(t_list(F, family3(F, k, Pbad, X), family3(F, k, Pbad, Y)) != t_list(F, X, Y) for X in samples[:6] for Y in samples[:6])
                    wrong_seen = wrong_seen and bad_fails and run_steps(F, n, lambda m: family3(F, k, Pbad, m), samples).startswith("fails")
            else:
                # wrong: the formula of the second family for even n
                k = RNG.randrange(2, q)
                bad_fails = any(t_list(F, g_map(F, k, X), g_map(F, k, Y)) != tuple(mul[F.power(k, n)][x] for x in t_list(F, X, Y)) for X in samples[:8] for Y in samples[:8])
                wrong_seen = wrong_seen and bad_fails
    check("steps 1 to 4 of section 5 hold for random maps (2) at random matrices and rebuild them (n = 2..5; 4, 8, 16 elements)", ok2)
    check("steps 1 to 4 of section 5 hold for random maps (3) at random matrices and rebuild them (n = 3, 5; 8, 16 elements)", ok3)
    noticed("the map (3) with k^(n-1) det P = 1 in place of k^((n-1)/2) det P = 1 does not have (1), and g for even n does not multiply det(A + tB) by k^n", wrong_seen)


def checks_other_t(fields: dict[int, Field]) -> None:
    """Steps 2 and 3 say that a map with (1) is (d, Q) -> (L d, L T(Q) L^T) with T a scalar. Maps of this shape with another T must fail."""
    for q, n in [(4, 4), (8, 4), (8, 3), (8, 5)]:
        F = fields[q]
        mul = F.mul
        pairs = [(random_symmetric(F, n, sparse=i % 2 == 0), random_symmetric(F, n)) for i in range(30)]

        def keeps(T) -> bool:
            def phi(m):
                return from_d_q(F, diag(m), T(q_of(F, m)))

            return all(t_list(F, phi(A), phi(B)) == t_list(F, A, B) for A, B in pairs)

        def swap(Q):
            Q = [list(row) for row in Q]
            Q[0][1], Q[0][2] = Q[0][2], Q[0][1]
            Q[1][0], Q[2][0] = Q[2][0], Q[1][0]
            return tuple(map(tuple, Q))

        shear = tuple(tuple(1 if i == j or (i, j) == (0, 1) else 0 for j in range(n)) for i in range(n))
        check(f"|F| = {q}, n = {n}: (d, Q) -> (d, Q) is the identity map and has (1) (control for the next three)", keeps(lambda Q: Q))
        noticed(f"|F| = {q}, n = {n}: (d, Q) -> (d, wQ), a scalar with c r^((n-1)/2) != 1 (odd n) or r != 1 (even n), does not have (1)", not keeps(lambda Q: mat_scale(F, 2, Q)))
        noticed(f"|F| = {q}, n = {n}: (d, Q) -> (d, TQ) with T the exchange of two entries does not have (1)", not keeps(swap))
        noticed(f"|F| = {q}, n = {n}: (d, Q) -> (d, M Q M^T) with M = I + E_12 does not have (1)", not keeps(lambda Q: congruence(F, shear, Q)))
    # The second family over 8 and 16 elements, n = 3: more pairs, among them all pairs of the matrices E_ii, H_ij, I.
    ok = True
    for q in (8, 16):
        F = fields[q]
        n = 3
        special = [unit(n, i, j) for i in range(n) for j in range(i, n)] + [identity(n)]
        pairs = [(A, B) for A in special for B in special] + [(random_symmetric(F, n), random_symmetric(F, n)) for _ in range(120)]
        for k in (2, q - 1):
            P = random_invertible(F, n)
            P = (tuple(F.mul[F.mul[F.inv[k]][F.inv[det(F, P)]]][x] for x in P[0]),) + P[1:]
            ok = ok and F.mul[k][det(F, P)] == 1
            ok = ok and all(t_list(F, family3(F, k, P, A), family3(F, k, P, B)) == t_list(F, A, B) for A, B in pairs)
    check("the maps (3) over 8 and 16 elements, n = 3: (1) for all t at 169 pairs each (all pairs of E_ii, H_ij, I, and 120 random ones)", ok)


def checks_not_perfect() -> None:
    """F_2[x], inside the field F_2(x), which is not perfect. A polynomial is a bit mask; it is a square exactly if it has even powers only."""

    def times(a: int, b: int) -> int:
        out = 0
        while b:
            if b & 1:
                out ^= a
            a <<= 1
            b >>= 1
        return out

    def is_square(a: int) -> bool:
        return a & 0xAAAAAAAAAAAAAAAAAAAAAAAA == 0

    class Table:
        """table[a][b] for a ring that is too large for a list."""

        def __init__(self, f) -> None:
            self.f = f

        def __getitem__(self, a: int):
            return Table(lambda b: self.f(a, b)) if self.f.__code__.co_argcount == 2 else self.f(a)

    class Ring:
        char, q = 2, 0
        add = Table(lambda a, b: a ^ b)
        mul = Table(times)
        neg = Table(lambda a: a)

    R = Ring()
    ok5 = True
    for n in (2, 3, 4, 5):
        for _ in range(8):
            A = [[0] * n for _ in range(n)]
            for i in range(n):
                for j in range(i, n):
                    A[i][j] = A[j][i] = RNG.randrange(16)
            A = tuple(map(tuple, A))
            QA = q_of(R, A)
            ok5 = ok5 and det(R, A) == (pfaffian(R, QA) if n % 2 == 0 else f_form(R, QA, diag(A)))
    check("(5) over F_2[x] (inside a field that is not perfect): det A = Pf(Q(A)) or f(Q(A), d(A)), n = 2..5", ok5)
    # Step 4, r != 1: with L = I, (8) gives phi(A)_12^2 = r a_12^2 + (1 + r) a_11 a_22. At A = E_11 + u E_22 this is (1 + r) u.
    x = 2
    both = [r for r in range(2, 2**9) if is_square(times(1 ^ r, 1)) and is_square(times(1 ^ r, x))]
    noticed("step 4 over F_2(x): for every polynomial r != 0, 1 of degree at most 8, (1 + r)u is not a square for u = 1 or for u = x; so no second family there", not both)
    square_r = [r for r in range(2, 2**9) if is_square(r)]
    check("step 4 over F_2(x): this includes the squares r = k^2 (the formula (3) with k in F): (1 + k)^2 x is not a square", all(not is_square(times(1 ^ r, x)) for r in square_r) and len(square_r) > 10)
    # Family (2) with a scalar that is not a square, n = 2: phi(A) = x P A P^T with P = diag(1/x, 1) is [[a11/x, a12], [a12, x a22]].
    # On matrices with a11 divisible by x it has polynomial entries; (1) there, at t in F_2[x]:
    ok = True
    for _ in range(40):
        a11, a12, a22, b11, b12, b22, t = (RNG.randrange(32) for _ in range(7))
        left = times(times(a11, x) ^ times(t, times(b11, x)), a22 ^ times(t, b22)) ^ times(a12 ^ times(t, b12), a12 ^ times(t, b12))
        right = times(a11 ^ times(t, b11), times(a22, x) ^ times(t, times(b22, x))) ^ times(a12 ^ times(t, b12), a12 ^ times(t, b12))
        ok = ok and left == right
    check("family (2) over F_2(x), n = 2, with the scalar a = x, which is not a square: the map keeps det(A + tB)", ok)


def main() -> int:
    fields = {q: Field(q) for q in (2, 3, 4, 8, 16)}
    try:
        record = json.loads(RECORD.read_text())
    except (OSError, ValueError):
        record = None
    check(f"the recorded file {RECORD.as_posix()} was read", record is not None)
    checks_fields(fields)
    checks_theorem_1(fields[3], record)
    checks_formulas(fields)
    checks_section_4(fields)
    checks_step_3(fields)
    classify_small(fields, record)
    classify_8_2(fields[8])
    classify_2_3(fields[2])
    classify_4_3(fields[4], record)
    checks_steps_random(fields)
    checks_other_t(fields)
    checks_not_perfect()
    print(f"wrong variants noticed: {NOTICED}")
    print(f"checks: {CHECKS}, failures: {FAILURES}")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
