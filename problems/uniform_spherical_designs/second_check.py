"""Second checker for the spherical-design certificates: Arb balls (python-flint), zonal functions.

    uv run --with python-flint --with numpy python problems/uniform_spherical_designs/second_check.py CERTIFICATE ...

Exit 0 only if every file is proved.

Shares no code with verify.py. It reads the JSON files only. For a certificate (group G in {T, O, I}, t,
k points p_i, special orbits) it proves: there are x_i on S^2 near p_i such that the union X of the orbits
G x_i and the named special orbits has exactly N distinct points and is a spherical t-design.

 1. G: for T and O the signed permutation matrices of determinant 1 (for T only even permutations); for I the
    60 matrices that send an ordered pair of neighbouring icosahedron vertices to another such pair, over
    Q(sqrt 5). Tested: number of elements, g g^T = 1, det g = 1, closure.
 2. m_l = dimension of the G-invariant spherical harmonics of degree l = mean over G of the character
    chi_l(g) = 1 + 2 cos(th) + ... + 2 cos(l th), exact.
 3. For fixed rational points a_1, a_2, ... on S^2 the functions Z_{l,j}(x) = sum_g P_l(<g a_j, x>) are
    invariant harmonics; if the matrix [Z_{l,j}(a_i)]_{i,j <= m_l} has a determinant ball without 0, they
    are a basis of the invariant harmonics of degree l. So X is a t-design iff
    F_{l,j} = sum_{x in reps} Z_{l,j}(x) + sum_{special} P_l(<a_j, v>) = 0 for 1 <= l <= t, j <= m_l
    (sum over X of Z_{l,j} is |G| F_{l,j}; other harmonics follow by averaging over G).
 4. Unknowns: gnomonic chart x(a, b) = (p + a f1 + b f2) / sqrt(1 + (a^2 + b^2) |f1|^2), f1 = p x e, f2 = p x f1,
    e a coordinate axis. If there are more unknowns than equations, the last ones are held at 0 (this file's
    own choice; the certificate's "fixed" list is not used). Krawczyk test on |a|, |b| <= r = 2^-80.
 5. All N points: integer coordinates n / 2^30 with error <= 2 / 2^30; exact int64 squared distances of all
    pairs must exceed 2^20 / 2^60 (distance 2^-20), far more than any movement in the box.
"""

import json
import sys
import time
from fractions import Fraction as Fr
from itertools import permutations, product

import numpy as np
from flint import arb, arb_mat, ctx, fmpq

ctx.prec = 320
R = 80
SIZE = {"T": 12, "O": 24, "I": 60}


class Z5:
    """a + b sqrt 5"""

    __slots__ = ("a", "b")

    def __init__(s, a, b=0):
        s.a, s.b = Fr(a), Fr(b)

    def __add__(s, o):
        return Z5(s.a + o.a, s.b + o.b)

    def __sub__(s, o):
        return Z5(s.a - o.a, s.b - o.b)

    def __mul__(s, o):
        return Z5(s.a * o.a + 5 * s.b * o.b, s.a * o.b + s.b * o.a)

    def __eq__(s, o):
        return s.a == o.a and s.b == o.b

    def __hash__(s):
        return hash((s.a, s.b))

    def inv(s):
        n = s.a * s.a - 5 * s.b * s.b
        return Z5(s.a / n, -s.b / n)

    def arb(s):
        r = arb(fmpq(s.a.numerator, s.a.denominator))
        return r + arb(5).sqrt() * arb(fmpq(s.b.numerator, s.b.denominator)) if s.b else r


O0, O1, TAU = Z5(0), Z5(1), Z5(Fr(1, 2), Fr(1, 2))


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def mm(A, B):
    c = list(zip(*B))
    return tuple(tuple(dot(r, x) for x in c) for r in A)


def ico_vertices():
    out = []
    for s1, s2 in product((1, -1), repeat=2):
        a, b = TAU * Z5(s1), Z5(s2)
        out += [(O0, a, b), (b, O0, a), (a, b, O0)]
    return out


def group(name):
    if name in ("T", "O"):
        els = []
        for perm in permutations(range(3)):
            par = sum(perm[i] > perm[j] for i in range(3) for j in range(i + 1, 3)) % 2
            if name == "T" and par:
                continue
            for sg in product((1, -1), repeat=3):
                if (-1) ** par * sg[0] * sg[1] * sg[2] == 1:
                    els.append(tuple(tuple(Z5(sg[i] if perm[i] == j else 0) for j in range(3)) for i in range(3)))
    else:
        V = ico_vertices()
        best = TAU  # inner product of neighbouring vertices
        pairs = [(v, w) for v in V for w in V if dot(v, w) == best]
        if len(pairs) != 60:
            raise ValueError("icosahedron edges")

        def cols(v, w):
            c = cross(v, w)
            return tuple(tuple(x[i] for x in (v, w, c)) for i in range(3))

        A = cols(*pairs[0])
        d = dot(tuple(A[i][0] for i in range(3)), cross(tuple(A[i][1] for i in range(3)), tuple(A[i][2] for i in range(3))))
        c0, c1, c2 = (tuple(A[i][j] for i in range(3)) for j in range(3))
        Ai = tuple(tuple(x * d.inv() for x in r) for r in (cross(c1, c2), cross(c2, c0), cross(c0, c1)))
        els = [mm(cols(*p), Ai) for p in pairs]
    S = set(els)
    one = tuple(tuple(Z5(int(i == j)) for j in range(3)) for i in range(3))
    if len(S) != SIZE[name] or one not in S:
        raise ValueError("group size")
    for g in S:
        if mm(g, tuple(zip(*g))) != one or dot(g[0], cross(g[1], g[2])) != O1:
            raise ValueError("not a rotation")
        for h in S:
            if mm(g, h) not in S:
                raise ValueError("not closed")
    return els


def dims(G, t):
    tot = [O0] * (t + 1)
    for g in G:
        c2 = g[0][0] + g[1][1] + g[2][2] - O1
        a, b = Z5(2), c2  # 2 cos(l th)
        chi = O1
        for l in range(t + 1):
            if l:
                chi = chi + b
                a, b = b, c2 * b - a
            tot[l] = tot[l] + chi
    out = []
    for v in tot:
        q = v.a / len(G)
        if v.b or q.denominator != 1:
            raise ValueError("characters")
        out.append(int(q))
    return out


def axis_orbit(G, v):
    return sorted({tuple(dot(r, v) for r in g) for g in G}, key=lambda w: [(c.a, c.b) for c in w])


SPECIAL = {
    "T": (((1, 1, 1), 4), ((-1, -1, -1), 4), ((1, 0, 0), 6)),
    "O": (((1, 0, 0), 6), ((1, 1, 1), 8), ((1, 1, 0), 12)),
    "I": (None, ((1, 1, 1), 20), ((1, 0, 0), 30)),
}


def frarb(x):
    return arb(fmpq(x.numerator, x.denominator))


def aux_points(n):
    """rational points on S^2 from Pythagorean-type parameters; any choice is allowed."""
    out = []
    for j in range(n):
        u = Fr((37 * j * j + 101 * j + 19) % 211 - 105, 149)
        v = Fr((53 * j * j + 67 * j + 43) % 223 - 111, 131)
        d = 1 + u * u + v * v
        out.append((2 * u / d, (1 - u * u - v * v) / d, 2 * v / d))
    return out


CACHE = {}


def setup(name, t):
    """group, dims, aux orbits; Gram determinants tested for every l <= t."""
    if (name, t) in CACHE:
        return CACHE[(name, t)]
    G = CACHE.get(name) or group(name)
    CACHE[name] = G
    m = dims(G, t)
    M = max(m[1:])
    aux = aux_points(M)
    if any(dot(a, a) != 1 for a in aux):
        raise ValueError("aux point")
    orb = []
    for a in aux:
        az = tuple(Z5(c) for c in a)
        orb.append([tuple(dot(r, az).arb() for r in g) for g in G])
    auxb = [tuple(frarb(c) for c in a) for a in aux]
    K = {}
    for j in range(M):
        for i in range(M):
            top = max(l for l in range(1, t + 1) if m[l] > max(i, j))
            acc = [arb(0)] * (top + 1)
            for y in orb[j]:
                s = dot(y, auxb[i])
                p0, p1 = arb(1), s
                for l in range(1, top + 1):
                    acc[l] = acc[l] + p1
                    p0, p1 = p1, ((2 * l + 1) * s * p1 - l * p0) / (l + 1)
            for l in range(1, top + 1):
                if m[l] > max(i, j):
                    K[(l, i, j)] = acc[l]
    for l in range(1, t + 1):
        if m[l]:
            det = arb_mat([[K[(l, i, j)] for j in range(m[l])] for i in range(m[l])]).det()
            if det.contains(0):
                raise ValueError(f"degree {l}: Gram determinant not certified")
    CACHE[(name, t)] = (G, m, orb, auxb)
    return CACHE[(name, t)]


def check(cert):
    if not isinstance(cert, dict):
        return "not an object"
    name = cert.get("group")
    if not isinstance(name, str) or name not in SIZE:
        return "group"
    t, k, N, den = (cert.get(x) for x in ("t", "k", "N", "den_log2"))
    if any(type(x) is not int for x in (t, k, N, den)) or t < 1 or k < 1 or den < 0:
        return "t, k, N, den_log2"
    uv, sp = cert.get("uv_num"), cert.get("special")
    if type(uv) is not list or type(sp) is not list or any(type(x) is not int for x in uv + sp):
        return "uv_num, special: lists of integers"
    if len(uv) != 2 * k or len(sp) != 3 or not set(sp) <= {0, 1}:
        return "lengths"
    G, m, orb, auxb = setup(name, t)
    extra = []
    for q, flag in enumerate(sp):
        if flag:
            v, size = SPECIAL[name][q] or ((0, TAU, 1), 12)
            v = tuple(c if isinstance(c, Z5) else Z5(c) for c in v)
            o = axis_orbit(G, v)
            if len(o) != size:
                return "special orbit"
            nn = 1 / dot(v, v).arb().sqrt()
            extra += [tuple(c.arb() * nn for c in w) for w in o]
    if N != len(G) * k + len(extra):
        return "N"
    index = {}
    for l in range(1, t + 1):
        for j in range(m[l]):
            index[(l, j)] = len(index)
    n = len(index)
    if n < 1 or 2 * k < n:
        return f"{n} equations, {2 * k} unknowns"
    M = len(auxb)
    rows = [[index.get((l, j), -1) for l in range(t + 1)] for j in range(M)]
    tops = [max(l for l in range(t + 1) if rows[j][l] >= 0) for j in range(M)]
    F = [arb(0)] * n
    for j in range(M):
        for v in extra:
            s = dot(auxb[j], v)
            p0, p1 = arb(1), s
            for l in range(1, tops[j] + 1):
                if rows[j][l] >= 0:
                    F[rows[j][l]] += p1
                p0, p1 = p1, ((2 * l + 1) * s * p1 - l * p0) / (l + 1)
    J = [[arb(0)] * n for _ in range(n)]
    r = arb(2) ** (-R)
    pm = arb(0, 1)
    pts = []
    two = 1 << den
    # |P_l''| <= P_l''(1) on [-1, 1]
    lip = [arb(0, (l - 1) * l * (l + 1) * (l + 2) // 8) for l in range(t + 1)]
    for i in range(k):
        u, v = Fr(uv[2 * i], two), Fr(uv[2 * i + 1], two)
        d = 1 + u * u + v * v
        p = (2 * u / d, 2 * v / d, (1 - u * u - v * v) / d)
        if dot(p, p) != 1:
            return "centre not on the sphere"
        ax = min(range(3), key=lambda c: abs(p[c]))
        f1 = cross(p, tuple(int(c == ax) for c in range(3)))
        f2 = cross(p, f1)
        n1 = dot(f1, f1)
        if dot(f2, f2) != n1 or dot(f1, f2) != 0 or dot(p, f1) != 0 or dot(p, f2) != 0 or not 0 < n1 <= 1:
            return "chart frame"
        pb = tuple(frarb(c) for c in p)
        pts.append((tuple(Z5(c) for c in p)))
        # Over the box: D = 1 + (a^2+b^2) n1 in [1, 1 + 2 r^2]; x - p is at most 2r in every coordinate.
        a = b = r * pm
        nb = frarb(n1)
        Dm = 1 / (1 + (a * a + b * b) * nb).sqrt()
        f1b, f2b = tuple(frarb(c) for c in f1), tuple(frarb(c) for c in f2)
        num = [pb[c] + a * f1b[c] + b * f2b[c] for c in range(3)]
        xb = [q * Dm for q in num]
        dx = [
            (2 * i + e, [f[c] * Dm - num[c] * (w * nb) * Dm**3 for c in range(3)])
            for e, f, w in ((0, f1b, a), (1, f2b, b))
            if 2 * i + e < n
        ]
        for j in range(M):
            rj = rows[j]
            for y in orb[j]:
                s = dot(y, pb)
                move = arb(0, (dot(y, xb) - s).abs_upper())  # s(x) - s(p) over the box
                ds = [(c, dot(y, q)) for c, q in dx]
                p0, p1, q0, q1 = arb(1), s, arb(0), arb(1)  # P_{l-1}, P_l, P'_{l-1}, P'_l
                for l in range(1, tops[j] + 1):
                    e = rj[l]
                    if e >= 0:
                        F[e] += p1
                        dq = q1 + move * lip[l]
                        Je = J[e]
                        for c, w in ds:
                            Je[c] += dq * w
                    p2 = ((2 * l + 1) * s * p1 - l * p0) / (l + 1)
                    q0, q1 = q1, q0 + (2 * l + 1) * p1
                    p0, p1 = p1, p2
    JB = arb_mat(J)
    try:
        Y = JB.mid().inv().mid()
    except ZeroDivisionError:
        return "singular Jacobian"
    A = arb_mat(n, n, [int(x == y) for x in range(n) for y in range(n)]) - Y * JB
    z = Y * arb_mat(n, 1, F)
    for a in range(n):
        tot = z[a, 0].abs_upper()
        s = arb(0)
        for b in range(n):
            s += A[a, b].abs_upper()
        if not tot + r * s < r:
            return f"Krawczyk test fails in row {a}"
    # step 5
    allp = [tuple(dot(row, p).arb() for row in g) for p in pts for g in G] + extra
    if len(allp) != N:
        return "N points"
    Q = []
    for w in allp:
        q = []
        for c in w:
            y = c * (1 << 30)
            f = int(y.mid().floor().unique_fmpz())
            if not abs(y - f) < 2:
                return "rounding"
            q.append(f)
        Q.append(q)
    Q = np.array(Q, dtype=np.int64)
    for a in range(1, N):
        D = np.abs(Q[:a] - Q[a]) - 4
        D[D < 0] = 0  # at most 2^31, squares below 2^62 only if small: clip first
        D = np.minimum(D, 1 << 25)
        if int((D * D).sum(1).min()) <= 1 << 20:
            return "points not separated"
    return None


def main(args):
    if not args:
        print("no certificates given", file=sys.stderr)
        return 1
    bad = 0
    for f in args:
        t0 = time.time()
        try:
            c = json.load(open(f))
            err = check(c)
        except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError) as e:
            err = f"cannot check: {e!r}"
        bad += err is not None
        lab = "FAIL" if err else "PROVED"
        info = err or f"{c['group']} t={c['t']} N={c['N']} k={c['k']} special={c['special']}"
        print(f"{lab} {f.split('/')[-1]}: {info} [{time.time() - t0:.1f}s]", flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
