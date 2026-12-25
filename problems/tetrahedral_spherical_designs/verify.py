"""Re-check the certificates for tetrahedral spherical t-designs on S^2, by a method independent of search.py.

Run from the repo root:
    uv run python problems/tetrahedral_spherical_designs/verify.py           # all certificates
    uv run python problems/tetrahedral_spherical_designs/verify.py PATH ...  # given certificate files

A certificate gives t and k rational points p_1..p_k on S^2 (stereographic images of dyadic
(u, v), so exactly on the sphere). The claimed design is X = union of the orbits T p_i under
the chiral tetrahedral rotation group T (order 12), N = 12k points.

What is proved, for each certificate:
1. The T-invariant polynomials of degree <= t, restricted to S^2, are spanned by the
   products f3^b f4^c f6^e with 1 <= 3b+4c+6e <= t (plus constants), where f3 = xyz,
   f4 = x^4+y^4+z^4, f6 = (x^2-y^2)(y^2-z^2)(z^2-x^2). Checked degree by degree: the number
   of T-invariant polynomials of degree d (exact trace count over the group) equals the
   number of products f2^a f3^b f4^c f6^e of degree d (e <= 1), and those products are
   linearly independent (full rank modulo a prime). The count of such exponents must be
   exactly 2k (a square system).
2. Krawczyk test, in Cartesian coordinates with the sphere equations added (3k unknowns,
   3k equations: sum_i q(x_i) = k * mean_{S^2}(q) for each product q, and |x_i|^2 = 1), on
   the box of half-width rho = 2^-RHO_LOG2 around the certificate points. F at the centre
   is computed exactly in rationals; the Jacobian on the box is enclosed with outward-
   rounded fixed-point integer interval arithmetic (scale 2^-PREC). If
   |Y F(c)| + rho * sum_b |I - Y J(B)|_ab < rho for every row a (Y any matrix), the system
   has exactly one solution in the box.
3. The 12k centre points are pairwise at squared distance >= d0 (exact rationals), and
   2 * sqrt(3) * rho < sqrt(d0), so the exact solution also has 12k distinct points.
By Sobolev's theorem (a T-invariant point set integrates every polynomial of degree <= t
exactly iff it does so for the T-invariant ones), the exact solution is a spherical t-design
with N = 12k points. Exact and interval arithmetic only (Y comes from an exact rational
inverse of the midpoint Jacobian, rounded to integers / 2^60); no floating point.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import prod
from pathlib import Path

HERE = Path(__file__).parent
CERT_DIR = HERE.joinpath("certificates")
# (t, N) this problem claims; a run without arguments must prove exactly these
EXPECTED = {(8, 36),
            (10, 60),
            (12, 84),
            (14, 108),
            (16, 144),
            (17, 156),
            (18, 180)}
RHO_LOG2 = 80
PREC = 600
PRIME = 2_147_483_647

GROUP = [
    (perm, s)
    for perm in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]
    for s in [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
]


def exponents(t: int) -> list[tuple[int, int, int]]:
    return sorted(
        (b, c, e)
        for e in range(2)
        for c in range(t // 4 + 1)
        for b in range(t // 3 + 1)
        if 1 <= 3 * b + 4 * c + 6 * e <= t
    )


# ---------- exact polynomials as dicts {(a,b,c): coefficient} ----------
def pmul(p: dict, q: dict) -> dict:
    r: dict = {}
    for a, ca in p.items():
        for b, cb in q.items():
            key = (a[0] + b[0], a[1] + b[1], a[2] + b[2])
            r[key] = r.get(key, 0) + ca * cb
    return {key: v for key, v in r.items() if v}


def ppow(p: dict, n: int) -> dict:
    r = {(0, 0, 0): 1}
    for _ in range(n):
        r = pmul(r, p)
    return r


F2 = {(2, 0, 0): 1, (0, 2, 0): 1, (0, 0, 2): 1}
F3 = {(1, 1, 1): 1}
F4 = {(4, 0, 0): 1, (0, 4, 0): 1, (0, 0, 4): 1}
F6 = pmul(
    pmul({(2, 0, 0): 1, (0, 2, 0): -1}, {(0, 2, 0): 1, (0, 0, 2): -1}),
    {(0, 0, 2): 1, (2, 0, 0): -1},
)


def product_poly(a: int, b: int, c: int, e: int) -> dict:
    return pmul(pmul(pmul(ppow(F2, a), ppow(F3, b)), ppow(F4, c)), ppow(F6, e))


def odd_dfact(n: int) -> int:
    return prod(range(n, 0, -2)) if n > 0 else 1


def sphere_mean(p: dict) -> Fraction:
    total = Fraction(0)
    for (a, b, c), coef in p.items():
        if a % 2 == 0 and b % 2 == 0 and c % 2 == 0:
            total += coef * Fraction(
                odd_dfact(a - 1) * odd_dfact(b - 1) * odd_dfact(c - 1),
                odd_dfact(a + b + c + 1),
            )
    return total


# ---------- step 1: invariant ring check ----------
def invariant_dimension(d: int) -> int:
    """dim of T-invariant homogeneous polynomials of degree d = (1/12) sum_g trace(g on degree-d monomials)."""
    total = 0
    mons = [(a, b, d - a - b) for a in range(d + 1) for b in range(d + 1 - a)]
    for perm, s in GROUP:
        # g maps x_r -> s_r x_{perm[r]}; monomial prod x_r^{m_r} -> prod (s_r x_{perm[r]})^{m_r}
        for m in mons:
            image = [0, 0, 0]
            for r in range(3):
                image[perm[r]] += m[r]
            if tuple(image) == m:
                total += prod(s[r] ** m[r] for r in range(3))
    assert total % 12 == 0
    return total // 12


def rank_mod_p(rows: list[list[int]]) -> int:
    rows = [[v % PRIME for v in r] for r in rows]
    rank, ncols = 0, len(rows[0]) if rows else 0
    for col in range(ncols):
        piv = next((i for i in range(rank, len(rows)) if rows[i][col]), None)
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        inv = pow(rows[rank][col], PRIME - 2, PRIME)
        rows[rank] = [v * inv % PRIME for v in rows[rank]]
        for i in range(len(rows)):
            if i != rank and rows[i][col]:
                f = rows[i][col]
                rows[i] = [(v - f * w) % PRIME for v, w in zip(rows[i], rows[rank])]
        rank += 1
    return rank


def check_group_and_generators() -> str | None:
    """GROUP is a group of 12 signed permutations (so orthogonal), and F3, F4, F6 are invariant under it."""
    maps = {(perm, s) for perm, s in GROUP}
    if len(maps) != 12 or any(sorted(p) != [0, 1, 2] or any(abs(v) != 1 for v in s) for p, s in maps):
        return "GROUP is not a set of 12 signed permutations"
    for p, s in GROUP:
        for q, u in GROUP:  # x_r -> s_r x_p(r) after x_r -> u_r x_q(r)
            if (tuple(q[p[r]] for r in range(3)), tuple(s[r] * u[p[r]] for r in range(3))) not in maps:
                return "GROUP is not closed"
        for f in (F3, F4, F6):
            image: dict = {}
            for m, c in f.items():
                key = [0, 0, 0]
                for r in range(3):
                    key[p[r]] += m[r]
                image[tuple(key)] = image.get(tuple(key), 0) + c * prod(s[r] ** m[r] for r in range(3))
            if image != f:
                return "a generator is not T-invariant"
    return None


def check_invariant_basis(t: int) -> str | None:
    err = check_group_and_generators()
    if err:
        return err
    for d in range(1, t + 1):
        prods = [
            (a, b, c, e)
            for e in range(2)
            for c in range(d // 4 + 1)
            for b in range(d // 3 + 1)
            for a in range(d // 2 + 1)
            if 2 * a + 3 * b + 4 * c + 6 * e == d
        ]
        dim = invariant_dimension(d)
        if len(prods) != dim:
            return f"degree {d}: {len(prods)} products but invariant dimension {dim}"
        if dim == 0:
            continue
        mons = [(a, b, d - a - b) for a in range(d + 1) for b in range(d + 1 - a)]
        polys = [product_poly(*pr) for pr in prods]
        if rank_mod_p([[p.get(m, 0) for m in mons] for p in polys]) != dim:
            return f"degree {d}: products are not independent"
    return None


# ---------- fixed-point interval arithmetic: value = n / 2^PREC ----------
class IV:
    __slots__ = ("hi", "lo")

    def __init__(self, lo: int, hi: int) -> None:
        self.lo, self.hi = lo, hi

    @staticmethod
    def of(x: Fraction | int) -> IV:
        x = Fraction(x)
        n = x.numerator << PREC
        return IV(n // x.denominator, -((-n) // x.denominator))

    def __add__(self, o: IV) -> IV:
        return IV(self.lo + o.lo, self.hi + o.hi)

    def __sub__(self, o: IV) -> IV:
        return IV(self.lo - o.hi, self.hi - o.lo)

    def __neg__(self) -> IV:
        return IV(-self.hi, -self.lo)

    def __mul__(self, o: IV) -> IV:
        ps = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return IV(min(ps) >> PREC, -((-max(ps)) >> PREC))

    def scale(self, n: int) -> IV:
        return IV(min(self.lo * n, self.hi * n), max(self.lo * n, self.hi * n))

    def mag(self) -> int:
        return max(abs(self.lo), abs(self.hi))


def ipow(x: IV, n: int) -> IV:
    r = IV(1 << PREC, 1 << PREC)
    for _ in range(n):
        r = r * x
    return r


def gradients(x: IV, y: IV, z: IV, ex: list) -> list[tuple[IV, IV, IV]]:
    """interval gradients of f3^b f4^c f6^e at the box point (x, y, z), one per exponent."""
    a, b_, c_ = x * x - y * y, y * y - z * z, z * z - x * x
    f3, f4, f6 = x * y * z, ipow(x, 4) + ipow(y, 4) + ipow(z, 4), a * b_ * c_
    g3 = (y * z, x * z, x * y)
    g4 = (ipow(x, 3).scale(4), ipow(y, 3).scale(4), ipow(z, 3).scale(4))
    g6 = (
        (x * b_ * (c_ - a)).scale(2),
        (y * c_ * (a - b_)).scale(2),
        (z * a * (b_ - c_)).scale(2),
    )
    one = IV(1 << PREC, 1 << PREC)
    p3 = [one]
    p4 = [one]
    for _ in range(max(b for b, _, _ in ex) + 1):
        p3.append(p3[-1] * f3)
    for _ in range(max(c for _, c, _ in ex) + 1):
        p4.append(p4[-1] * f4)
    out = []
    zero = IV(0, 0)
    for b, c, e in ex:
        p6 = f6 if e else one
        gx, gy, gz = zero, zero, zero
        if b:
            w = (p3[b - 1] * p4[c] * p6).scale(b)
            gx, gy, gz = gx + w * g3[0], gy + w * g3[1], gz + w * g3[2]
        if c:
            w = (p3[b] * p4[c - 1] * p6).scale(c)
            gx, gy, gz = gx + w * g4[0], gy + w * g4[1], gz + w * g4[2]
        if e:
            w = p3[b] * p4[c]
            gx, gy, gz = gx + w * g6[0], gy + w * g6[1], gz + w * g6[2]
        out.append((gx, gy, gz))
    return out


def qvalue(p: tuple, b: int, c: int, e: int):
    x, y, z = p
    v = (x * y * z) ** b * (x**4 + y**4 + z**4) ** c
    if e:
        v *= (x * x - y * y) * (y * y - z * z) * (z * z - x * x)
    return v


def rational_inverse(m: list[list[Fraction]]) -> list[list[Fraction]]:
    """Exact inverse by Gauss-Jordan elimination over the rationals (ZeroDivisionError if singular)."""
    n = len(m)
    a = [[*row, *(Fraction(int(i == j)) for j in range(n))] for i, row in enumerate(m)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(a[r][col]))
        if a[piv][col] == 0:
            raise ZeroDivisionError("singular Jacobian")
        a[col], a[piv] = a[piv], a[col]
        inv_p = Fraction(1) * Fraction(a[col][col].denominator, a[col][col].numerator)
        a[col] = [x * inv_p for x in a[col]]
        for r in range(n):
            if r != col and a[r][col]:
                f = a[r][col]
                a[r] = [x - f * y for x, y in zip(a[r], a[col])]
    return [row[n:] for row in a]


def check_certificate(cert: dict) -> str | None:
    t, k = cert["t"], cert["k"]
    ints = [t, k, cert["N"], cert["den_log2"], *cert["uv_num"]]
    if not all(type(v) is int for v in ints) or t < 1 or k < 1 or cert["den_log2"] < 0:
        return (
            "t, k, N, den_log2 and uv_num must be integers (exact dyadic coordinates)"
        )
    ex = exponents(t)
    if len(ex) != 2 * k or cert["N"] != 12 * k:
        return f"t={t}: {len(ex)} equations, need 2k = {2 * k} and N = 12k"
    err = check_invariant_basis(t)
    if err:
        return f"t={t}: {err}"
    den = 1 << cert["den_log2"]
    uv = [Fraction(n, den) for n in cert["uv_num"]]
    if len(uv) != 2 * k:
        return f"t={t}: need {2 * k} stereographic coordinates"
    pts = []
    for i in range(k):
        u, v = uv[2 * i], uv[2 * i + 1]
        d = 1 + u * u + v * v
        inv_d = Fraction(d.denominator, d.numerator)
        pts.append((2 * u * inv_d, 2 * v * inv_d, (1 - u * u - v * v) * inv_d))
    mus = [sphere_mean(product_poly(0, b, c, e)) for b, c, e in ex]
    n = 3 * k
    # exact F at the centre
    fc = [
        sum(qvalue(p, b, c, e) for p in pts) - k * mu for (b, c, e), mu in zip(ex, mus)
    ]
    fc += [p[0] ** 2 + p[1] ** 2 + p[2] ** 2 - 1 for p in pts]
    if any(fc[2 * k :]):
        return f"t={t}: a centre point is not on the sphere"
    # interval Jacobian on the box
    rho = Fraction(1, 1 << RHO_LOG2)
    jb = [[IV(0, 0)] * n for _ in range(n)]
    jc = [[Fraction(0)] * n for _ in range(n)]
    for i, p in enumerate(pts):
        box = [IV.of(p[r] - rho) for r in range(3)]
        box = [IV(box[r].lo, IV.of(p[r] + rho).hi) for r in range(3)]
        for j, g in enumerate(gradients(*box, ex)):
            for r in range(3):
                jb[j][3 * i + r] = g[r]
                jc[j][3 * i + r] = Fraction(
                    (g[r].lo + g[r].hi) >> (PREC - 127), 1 << 128
                )
        for r in range(3):
            jb[2 * k + i][3 * i + r] = IV.of(2 * p[r] - 2 * rho) + IV(
                0, IV.of(4 * rho).hi
            )
            jc[2 * k + i][3 * i + r] = 2 * p[r]
    y_exact = rational_inverse(jc)
    scale = 1 << 60
    y_int = [[(y.numerator * scale) // y.denominator for y in row] for row in y_exact]
    one = 1 << PREC
    for a in range(n):
        yf = sum(Fraction(y_int[a][b], scale) * fc[b] for b in range(n))
        row_mag = 0
        for b in range(n):
            lo = hi = 0
            for c in range(n):
                yv = y_int[a][c]
                if yv:
                    lo_c, hi_c = jb[c][b].lo * yv, jb[c][b].hi * yv
                    lo += min(lo_c, hi_c)
                    hi += max(lo_c, hi_c)
            # (Y J)_ab in [lo, hi] / (scale * 2^PREC); entry of I - Y J
            ident = one * scale if a == b else 0
            m_lo, m_hi = ident - hi, ident - lo
            row_mag += max(abs(m_lo), abs(m_hi))
        bound = abs(yf) + rho * Fraction(row_mag, scale << PREC)
        if bound >= rho:
            return f"t={t}: Krawczyk test fails in row {a} (bound is {(bound * 100) // rho}% of rho)"
    # distinct points
    allpts = [
        (s[0] * p[perm[0]], s[1] * p[perm[1]], s[2] * p[perm[2]])
        for p in pts
        for perm, s in GROUP
    ]
    d0 = min(
        sum((a - b) ** 2 for a, b in zip(allpts[i], allpts[j]))
        for i in range(len(allpts))
        for j in range(i)
    )
    if not (48 * rho * rho < d0 and d0 > 0):  # (2*sqrt(3)*rho)^2 < d0 with margin
        return f"t={t}: points not separated"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    paths = [Path(a) for a in args] or sorted(CERT_DIR.glob("*.json"))
    seen = []
    if not paths:
        print("verify.py: FAIL: no certificates", file=sys.stderr)
        return 1
    proved = []
    for path in paths:
        try:
            cert = json.loads(path.read_text())
            err = check_certificate(cert)
        except (
            OSError,
            ValueError,
            KeyError,
            TypeError,
            ZeroDivisionError,
        ) as e:
            err = f"cannot check {path}: {e!r}"
        if err:
            print(f"verify.py: FAIL: {path.name}: {err}", file=sys.stderr)
            return 1
        print(
            f"{path.name}: t = {cert['t']}, N = {cert['N']}: exact T-symmetric t-design exists (Krawczyk, box 2^-{RHO_LOG2})"
        )
        seen.append((cert["t"], cert["N"]))
        proved.append(f"CLAIM: there is a spherical {cert['t']}-design on S^2 with {cert['N']} points")
    if not args and (len(seen) != len(EXPECTED) or set(seen) != EXPECTED):
        print(f"verify.py: FAIL: proved {sorted(seen)}, claimed {sorted(EXPECTED)}", file=sys.stderr)
        return 1
    for line in proved:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
