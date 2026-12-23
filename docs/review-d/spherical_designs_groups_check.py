"""Review check by account D (2026-12-23): the groups T, O, I built by a spherical-design verify.py
are orthogonal, of determinant 1, closed under products and of order 12, 24, 60.

The verify scripts never test this, and the proof needs it (invariance of the sphere, of its
measure and of x^2 + y^2 + z^2). The arithmetic is done here on pairs (p, q) = p + q sqrt 5, not
with the script's own number class.

Usage: uv run python docs/review-d/spherical_designs_groups_check.py [path to a verify.py]
(default: problems/symmetric_spherical_designs/verify.py; its six copies work the same way).
"""
import importlib.util, pathlib, sys
from fractions import Fraction as Fr
_default = pathlib.Path(__file__).resolve().parents[2] / "problems/symmetric_spherical_designs/verify.py"
spec = importlib.util.spec_from_file_location("V", sys.argv[1] if len(sys.argv) > 1 else _default); V = importlib.util.module_from_spec(spec); spec.loader.exec_module(V)
def pair(x):
    x = V.as_r5(x); return (Fr(x.p), Fr(x.q))
def mul(a, b): return (a[0]*b[0] + 5*a[1]*b[1], a[0]*b[1] + a[1]*b[0])
def add(a, b): return (a[0]+b[0], a[1]+b[1])
Z, ONE = (Fr(0), Fr(0)), (Fr(1), Fr(0))
def mm(A, B): 
    return tuple(tuple(__import__("functools").reduce(add, (mul(A[i][k], B[k][j]) for k in range(3)), Z) for j in range(3)) for i in range(3))
def det(A):
    m = lambda i, j: A[i][j]
    sub = lambda a, b: (a[0]-b[0], a[1]-b[1])
    return add(add(mul(m(0,0), sub(mul(m(1,1),m(2,2)), mul(m(1,2),m(2,1)))),
                   mul((-m(0,1)[0], -m(0,1)[1]), sub(mul(m(1,0),m(2,2)), mul(m(1,2),m(2,0))))),
               mul(m(0,2), sub(mul(m(1,0),m(2,1)), mul(m(1,1),m(2,0)))))
I3 = tuple(tuple(ONE if i == j else Z for j in range(3)) for i in range(3))
for name, order in (("T", 12), ("O", 24), ("I", 60)):
    G = [tuple(tuple(pair(x) for x in row) for row in g) for g in V.build_group(name)]
    S = set(G)
    assert len(G) == order == len(S), (name, len(G))
    for g in G:
        gt = tuple(tuple(g[j][i] for j in range(3)) for i in range(3))
        assert mm(g, gt) == I3, name
        assert det(g) == ONE, name
    assert all(mm(a, b) in S for a in G for b in G), name
    print(name, "order", order, ": every element orthogonal, det 1, set closed under products")
# invariance of x^2+y^2+z^2 follows; also the vertex orbit of I is a 12-point set of equal length (script checks)
