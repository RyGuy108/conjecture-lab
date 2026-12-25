"""Exact checks in Z[phi] (numbers a + b phi with phi^2 = phi + 1, python integers only): facts (F1) to (F5) of
PROOF_LOWFIELD.md on the vectors N_v, the adjacency matrix A, the mirrors of the chamber, and the matrices J, K."""


class Z:
    __slots__ = ("a", "b")

    def __init__(s, a, b=0):
        s.a, s.b = a, b

    def __add__(s, o):
        o = o if isinstance(o, Z) else Z(o)
        return Z(s.a + o.a, s.b + o.b)

    __radd__ = __add__

    def __neg__(s):
        return Z(-s.a, -s.b)

    def __sub__(s, o):
        return s + (-(o if isinstance(o, Z) else Z(o)))

    def __mul__(s, o):
        o = o if isinstance(o, Z) else Z(o)
        p = s.b * o.b
        return Z(s.a * o.a + p, s.a * o.b + s.b * o.a + p)

    __rmul__ = __mul__

    def __eq__(s, o):
        o = o if isinstance(o, Z) else Z(o)
        return (s.a, s.b) == (o.a, o.b)

    def __hash__(s):
        return hash((s.a, s.b))

    def __float__(s):
        return s.a + s.b * (1 + 5**0.5) / 2

    def __repr__(s):
        return f"{s.a}+{s.b}phi"


phi = Z(0, 1)
r5 = Z(-1, 2)
assert r5 * r5 == 5 and phi * phi == phi + 1
n2 = phi * phi + 1  # |raw N|^2
assert n2 == phi * r5  # so N_u.N_v=-1/sqrt5  <=>  raw product = -phi
R = []
for c in range(3):
    for s in (-1, 1):
        for t in (-1, 1):
            v = [Z(0), Z(s), t * phi]
            R.append(tuple(v[(i - c) % 3] for i in range(3)))  # np.roll(v,c)
dot = lambda x, y: sum((a * b for a, b in zip(x, y)), Z(0))
D = [[dot(x, y) for y in R] for x in R]
assert all(d in (n2, -n2, phi, -phi) for r in D for d in r)
A = [[int(D[i][j] == -phi) for j in range(12)] for i in range(12)]
assert all(sum(r) == 5 for r in A) and sum(map(sum, A)) == 60
# icosahedron graph: explicit isomorphism with the vertices 0,1..5,6..10,11 of the antiprism description
E = set()
for i in range(5):
    for a, b in (
        (0, 1 + i),
        (11, 6 + i),
        (1 + i, 1 + (i + 1) % 5),
        (6 + i, 6 + (i + 1) % 5),
        (1 + i, 6 + i),
        (1 + i, 6 + (i + 1) % 5),
    ):
        E.add(frozenset((a, b)))


def iso(m):
    if len(m) == 12:
        return m
    k = len(m)
    for v in range(12):
        if v not in m and all((A[v][m[j]] == 1) == (frozenset((k, j)) in E) for j in range(k)):
            r = iso(m + [v])
            if r:
                return r


assert iso([]) and len(E) == 30
# A N=-sqrt5 N ; sum N N^T=4 I ; sum N=0
for i in range(12):
    for c in range(3):
        assert sum((A[i][j] * R[j][c] for j in range(12)), Z(0)) == -(r5 * R[i][c])
for c in range(3):
    assert sum((R[j][c] for j in range(12)), Z(0)) == 0
    for d in range(3):
        assert sum((R[j][c] * R[j][d] for j in range(12)), Z(0)) == (4 * n2 if c == d else 0)
# minimal polynomial (x-5)(x+1)(x^2-5): the spectrum of A is 5, +-sqrt5, -1; multiplicity of -sqrt5 is 3 (traces)
I = [[int(i == j) for j in range(12)] for i in range(12)]
mm = lambda X, Y: [[sum(X[i][k] * Y[k][j] for k in range(12)) for j in range(12)] for i in range(12)]
lin = lambda X, c: [[X[i][j] + c * I[i][j] for j in range(12)] for i in range(12)]
A2 = mm(A, A)
assert not any(map(any, mm(mm(lin(A, -5), lin(A, 1)), lin(A2, -5))))
tr = [12, 0, 60, sum(mm(A2, A)[i][i] for i in range(12))]
assert 1 + 3 + 3 + 5 == 12 and 5 - 5 == tr[1] and 25 + 30 + 5 == tr[2] and 125 - 5 == tr[3]


# N_v N_v^T span Sym(3): a 6x6 determinant is nonzero
def det(M):
    if len(M) == 1:
        return M[0][0]
    return sum(
        ((-1) ** j * (M[0][j] * det([r[:j] + r[j + 1 :] for r in M[1:]])) for j in range(len(M)) if not M[0][j] == 0),
        Z(0),
    )


ax = []
for v in R:
    if not any(all(a == -b for a, b in zip(v, w)) for w in ax):
        ax.append(v)
assert (
    len(ax) == 6
    and not det([[v[a] * v[b] for a, b in ((0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2))] for v in ax]) == 0
)
# mirrors u=0, w=0 and the plane with normal n=(phi^2,phi,-1): reflections permute the N_v; angles pi/2, pi/5, pi/3
S = set(R)
assert {(-a, b, c) for a, b, c in R} == S and {(a, -b, c) for a, b, c in R} == S
n = (phi * phi, phi, Z(-1))
nn = dot(n, n)
assert nn == 4 * phi * phi
for v in R:  # v - 2 (v.n)/(n.n) n , times n.n
    k = 2 * dot(v, n)
    w = tuple(nn * a - k * b for a, b in zip(v, n))
    assert w in {tuple(nn * a for a in x) for x in R}
# |n|=2 phi: cos with (1,0,0) is phi/2=cos(pi/5), with (0,1,0) is 1/2=cos(pi/3)
i1 = phi - 1
i2 = Z(2, -1)
assert phi * i1 == 1 and phi * phi * i2 == 1
e3 = (i2, Z(0), Z(1))
e5 = (Z(0), i1, Z(1))
assert dot(n, e3) == 0 and dot(n, e5) == 0
assert (Z(0), Z(1), phi) in S  # e5 = (1/phi)(0,1,phi) is a vertex direction
# 3-fold rotation about e3 = product of the reflections in w=0 and in n; layers and the matrices J, K
z = [dot(v, e3) for v in R]
lev = sorted(set(z), key=float)
assert len(lev) == 4 and all(z.count(l) == 3 for l in lev) and lev[0] == -lev[3] and lev[1] == -lev[2]
L = [[v for v in range(12) if z[v] == l] for l in lev]
J = [[0, 1, 2, 2], [1, 2, 0, 2], [2, 0, 2, 1], [2, 2, 1, 0]]
K = [[0, -1, -1, 1], [-1, -1, 0, -1], [-1, 0, -1, -1], [1, -1, -1, 0]]
ee = dot(e3, e3)
p = [tuple(ee * R[v][c] - z[v] * e3[c] for c in range(3)) for v in range(12)]  # ee*(projection orthogonal to e3)
rho2 = [dot(p[l[0]], p[l[0]]) for l in L]
assert all(dot(p[v], p[v]) == rho2[i] for i in range(4) for v in L[i])
assert rho2[1] == phi * phi * rho2[0] and rho2[2] == rho2[1] and rho2[3] == rho2[0]  # radii 1:phi:phi:1
rho = [Z(1), phi, phi, Z(1)]
for i in range(4):
    for v in L[i]:
        for j in range(4):
            nb = [u for u in L[j] if A[v][u]]
            assert len(nb) == J[i][j]
            for c in range(3):
                assert (
                    rho[i] * sum((p[u][c] for u in nb), Z(0)) == K[i][j] * rho[j] * p[v][c]
                )  # sum of unit azimuth vectors = K_ij * unit azimuth vector
    for c in range(3):
        assert sum((p[v][c] for v in L[i]), Z(0)) == 0
print("exact checks passed; layers", L)
