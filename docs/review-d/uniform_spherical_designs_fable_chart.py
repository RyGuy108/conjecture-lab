"""The chart of step 4 of the spherical design proof, exactly (account D, claude-fable-5-2, 2026-12-25).

    uv run python docs/review-d/uniform_spherical_designs_fable_chart.py

Step 4 of "The proof" in problems/uniform_spherical_designs/RESULT.md uses, for a unit vector p with an orthonormal
frame (p, e1, e2), the chart x(a, b) = ((1 - s) p + 2 a e1 + 2 b e2) / (1 + s), s = a^2 + b^2, and three facts on the
box |a|, |b| <= rho = 2^-100: x lies on the sphere, |x - p| < 3 rho, and dx/da - 2 e1 and dx/db - 2 e2 have length
below 5 rho. This script derives them with sympy polynomials and rational numbers only. In coordinates of the frame
x = ((1 - s), 2a, 2b) / (1 + s), and lengths do not depend on the frame because it is orthonormal.

It also checks, for the frame that verify.py writes down for a point given by stereographic coordinates (u, v), that
(p, e1, e2) is orthonormal as an identity in u and v. Nothing is loaded from problems/.
"""

import sys
from fractions import Fraction

import sympy as sp

a, b, u, v = sp.symbols("a b u v", real=True)
s = a * a + b * b
x = sp.Matrix([1 - s, 2 * a, 2 * b]) / (1 + s)
ok = True


def say(text, good):
    global ok
    ok = ok and bool(good)
    print(("ok   " if good else "FAIL ") + text)


say("|x|^2 = 1 as an identity in a, b", sp.simplify(x.dot(x) - 1) == 0)
dist2 = sp.simplify((x - sp.Matrix([1, 0, 0])).dot(x - sp.Matrix([1, 0, 0])))
say("|x - p|^2 = 4 s / (1 + s)", sp.simplify(dist2 - 4 * s / (1 + s)) == 0)
for name, var, unit in (("a", a, sp.Matrix([0, 1, 0])), ("b", b, sp.Matrix([0, 0, 1]))):
    diff = sp.diff(x, var) - 2 * unit
    length2 = sp.simplify(diff.dot(diff))
    other = b if var is a else a
    printed = (16 * var**2 + (2 * s * (1 + s) + 4 * var**2) ** 2 + 16 * var**2 * other**2) / (1 + s) ** 4
    say(f"|dx/d{name} - 2 e|^2 = (16 {name}^2 + (2 s (1 + s) + 4 {name}^2)^2 + 16 a^2 b^2) / (1 + s)^4", sp.simplify(length2 - printed) == 0)

# the bounds on the box: every term is increasing in |a|, |b| over a denominator >= 1, so the corner bounds them
rho = Fraction(1, 2**100)
top = 2 * rho * rho
say("|x - p|^2 <= 4 s <= 8 rho^2 < 9 rho^2 on the box", 4 * top < 9 * rho * rho)
say(
    "|dx/da - 2 e1|^2 <= 16 rho^2 + (2 s (1 + s) + 4 rho^2)^2 + 16 rho^4 < 25 rho^2 on the box (s <= 2 rho^2)",
    16 * rho**2 + (2 * top * (1 + top) + 4 * rho**2) ** 2 + 16 * rho**4 < 25 * rho**2,
)

# the frame of verify.py at p = (2u, 2v, 1 - u^2 - v^2) / (1 + u^2 + v^2)
d = 1 + u * u + v * v
p = sp.Matrix([2 * u, 2 * v, 1 - u * u - v * v]) / d
e1 = sp.Matrix([1 + v * v - u * u, -2 * u * v, -2 * u]) / d
e2 = sp.Matrix([-2 * u * v, 1 + u * u - v * v, -2 * v]) / d
gram = sp.simplify(sp.Matrix([[m.dot(n) for n in (p, e1, e2)] for m in (p, e1, e2)]))
say("(p, e1, e2) of verify.py is orthonormal as an identity in u, v", gram == sp.eye(3))
say("its determinant is 1", sp.simplify(sp.Matrix.hstack(p, e1, e2).det() - 1) == 0)
sys.exit(0 if ok else 1)
