"""Exact checks behind PROOF.md: Magnetic n-vortices of degree n >= 3 become degenerate at some coupling.

Run from the repo root:
    uv run python problems/magnetic_vortex_degeneracy/verify.py            # the recorded result
    uv run python problems/magnetic_vortex_degeneracy/verify.py PATH       # another input, e.g. a control

The record (result.json) holds the numbers of one certificate: the cubic P of the barrier
g = rho^3 P(rho^2) (Lemma 9 of PROOF.md), its end point s_end, the threshold lambda0 with
eps >= 1/(2 sqrt(lambda0)), the test function b = rho (1 - s/40)^4 of mode n + 1 (Lemma 10),
the coefficients of the barrier residual, and the value of the integral J that bounds the
quadratic form. This script recomputes all of it with Fractions:
  1. eps, lambda0 and the shape of the record;
  2. P > 0 on [0, s_end], g(R)^2 >= 1, and residual < 0 on [0, s_end], by Sturm sequences;
  3. J exactly, J equal to the recorded value, J < 0;
  4. the identities (I1) to (I8) of PROOF.md, by expansion in a Laurent polynomial ring over Q.
It does NOT check the analysis: that these facts imply the theorems is the written proof.
Own polynomial, Sturm and Laurent code; no floating point, no computer algebra system.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"n_min", "lambda0", "eps", "mode_offset", "barrier", "test_function", "residual", "J"}


class Bad(Exception):
    """The record is malformed or does not certify the claim."""


def need(ok: bool, message: str) -> None:
    if not ok:
        raise Bad(message)


# ---- polynomials in s over Q: lists of Fractions, lowest degree first --------------------

def trim(p: list[Fraction]) -> list[Fraction]:
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def add(p: list[Fraction], q: list[Fraction], c: Fraction | int = 1) -> list[Fraction]:
    """p + c q."""
    n = max(len(p), len(q))
    return trim([(p[i] if i < len(p) else Fraction(0)) + c * (q[i] if i < len(q) else 0) for i in range(n)])


def mul(p: list[Fraction], q: list[Fraction]) -> list[Fraction]:
    out = [Fraction(0)] * (len(p) + len(q))
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return trim(out)


def power(p: list[Fraction], k: int) -> list[Fraction]:
    out = [Fraction(1)]
    for _ in range(k):
        out = mul(out, p)
    return out


def shift(p: list[Fraction], k: int) -> list[Fraction]:
    """s^k p."""
    return trim([Fraction(0)] * k + p)


def diff(p: list[Fraction]) -> list[Fraction]:
    return trim([i * p[i] for i in range(1, len(p))])


def at(p: list[Fraction], x: Fraction) -> Fraction:
    v = Fraction(0)
    for c in reversed(p):
        v = v * x + c
    return v


def integral(p: list[Fraction], a: Fraction, b: Fraction) -> Fraction:
    anti = [Fraction(0)] + [Fraction(c, i + 1) for i, c in enumerate(p)]
    return at(anti, b) - at(anti, a)


def remainder(p: list[Fraction], q: list[Fraction]) -> list[Fraction]:
    p = trim(p)
    while len(p) >= len(q):
        c, k = Fraction(p[-1], q[-1]), len(p) - len(q)
        p = add(p, shift(q, k), -c)
    return p


def sturm_roots(p: list[Fraction], a: Fraction, b: Fraction) -> int:
    """Number of distinct real roots of p in [a, b]; needs p(a) != 0 and p(b) != 0."""
    p = trim(p)
    need(bool(p) and a < b and at(p, a) != 0 and at(p, b) != 0, "Sturm count: a root at an end point")
    chain = [p, diff(p)]
    while chain[-1]:
        chain.append([-c for c in remainder(chain[-2], chain[-1])])
    chain.pop()

    def changes(x: Fraction) -> int:
        signs = [v > 0 for v in (at(q, x) for q in chain) if v != 0]
        return sum(1 for u, v in zip(signs, signs[1:]) if u != v)

    return changes(a) - changes(b)


def negative_on(p: list[Fraction], a: Fraction, b: Fraction) -> bool:
    return at(p, a) < 0 and at(p, b) < 0 and sturm_roots(p, a, b) == 0


# ---- the certificate ---------------------------------------------------------------------

def barrier_residual(n: int, eps: Fraction, p: list[Fraction]) -> list[Fraction]:
    """rho^-n (Delta g - (n^2/s - 2 n eps - 1 + g^2) g) for g = rho^n P(s), s = rho^2; (I7)."""
    r = shift([4 * c for c in diff(diff(p))], 1)
    r = add(r, diff(p), 4 * n + 4)
    r = add(r, p, 1 + 2 * n * eps)
    return add(r, shift(power(p, 3), n), -1)


def form_bound(n: int, ell: int, lam: int, eps: Fraction, p: list[Fraction], s1: Fraction,
               s2: Fraction, k: int) -> Fraction:
    """J = int over [0, s2] of the upper bound in Lemma 10, for b = rho^ell q, q = (1 - s/s2)^k,
    with U^2 <= s^n P^2 on [0, s1] and U^2 <= 1 on [s1, s2]."""
    zero = Fraction(0)
    q = power([Fraction(1), -Fraction(1, s2)], k)
    q2 = mul(q, q)
    grad = add([ell * c for c in q], shift(diff(q), 1), 2)
    kinetic = shift(mul(grad, grad), ell - 1)
    angular = shift(mul(power([Fraction(ell), eps], 2), q2), ell - 1)
    mass = shift(q2, ell)
    core = shift(mul(mul(p, p), q2), n + ell)
    return (integral(add(kinetic, angular), zero, s2) - integral(mass, zero, s2)
            + (2 + Fraction(1, lam)) * (integral(core, zero, s1) + integral(mass, s1, s2)))


# ---- Laurent polynomials over Q ----------------------------------------------------------

class Lp:
    """A Laurent polynomial: {((name, exponent), ...): coefficient}, names sorted, exponents != 0."""

    def __init__(self, terms: dict | None = None) -> None:
        self.t = {k: v for k, v in (terms or {}).items() if v != 0}

    @staticmethod
    def of(x: "Lp | Fraction | int") -> "Lp":
        return x if isinstance(x, Lp) else Lp({(): Fraction(x)})

    def __add__(self, other: "Lp | Fraction | int") -> "Lp":
        out = dict(self.t)
        for k, v in Lp.of(other).t.items():
            out[k] = out.get(k, Fraction(0)) + v
        return Lp(out)

    __radd__ = __add__

    def __neg__(self) -> "Lp":
        return Lp({k: -v for k, v in self.t.items()})

    def __sub__(self, other: "Lp | Fraction | int") -> "Lp":
        return self + (-Lp.of(other))

    def __rsub__(self, other: "Lp | Fraction | int") -> "Lp":
        return Lp.of(other) - self

    def __mul__(self, other: "Lp | Fraction | int") -> "Lp":
        out: dict = {}
        for k1, v1 in self.t.items():
            for k2, v2 in Lp.of(other).t.items():
                e = dict(k1)
                for name, x in k2:
                    e[name] = e.get(name, 0) + x
                key = tuple(sorted((name, x) for name, x in e.items() if x != 0))
                out[key] = out.get(key, Fraction(0)) + v1 * v2
        return Lp(out)

    __rmul__ = __mul__

    def zero(self) -> bool:
        return not self.t


def var(name: str, e: int = 1) -> Lp:
    return Lp({((name, e),): Fraction(1)})


HALF = Fraction(1, 2)
r, ri = var("r"), var("r", -1)
U, Ui, X = var("U"), var("U", -1), var("X")  # X = U'
P, Pi, B = var("P"), var("P", -1), var("B")  # P = n(1 - V)/r, B = nV'/r
c, cp = var("c"), var("d")                   # chi, chi'
lam, m = var("lam"), var("m")
RULES = {
    "r": Lp.of(1),
    "U": X,
    "X": P * P * U - HALF * lam * (1 - U * U) * U - ri * X,
    "P": -B - ri * P,
    "B": -(U * U * P),
    "c": cp,
    "d": (m * m * ri * ri + U * U) * c - ri * cp,
    "lam": Lp(),
    "m": Lp(),
}


def der(f: Lp) -> Lp:
    """d/dr along the vortex equations and the equation of chi."""
    out = Lp()
    for key, v in f.t.items():
        for name, e in key:
            rest = Lp({key: v}) * var(name, -1)
            out = out + e * rest * RULES[name]
    return out


def lap(f: Lp) -> Lp:
    return der(der(f)) + ri * der(f)


def profile_identities() -> dict[str, Lp]:
    out = {}
    e = X - P * U
    alpha = ri * ri * (1 + r * P) * (1 + r * X * Ui) + U * U + B
    out["I1"] = lap(e) - alpha * e - Ui * e * der(e) - (lam - 1) * U * U * X
    ham = HALF * (X * X - P * P * U * U + B * B) - Fraction(1, 8) * lam * (1 - U * U) * (1 - U * U)
    out["I2a"] = der(ham) - ri * (P * P * U * U - X * X)
    out["I2b"] = der(B - HALF * (1 - U * U)) - U * e
    out["I3"] = lap(P) - (ri * ri + U * U) * P
    v11 = P * P + HALF * lam * (3 * U * U - 1)
    out["I4a"] = -lap(r * X) + v11 * r * X - 2 * P * U * r * B - lam * U * (1 - U * U)
    out["I4b"] = -lap(r * B) + (ri * ri + U * U) * r * B - 2 * P * U * r * X - 2 * P * U * U
    # the matrix W_m of Lemma 7 and the vector y of Lemma 11
    d2 = m * m * ri * ri + P * P
    d3 = (m * m + 1) * ri * ri + U * U
    w = [[d2 + HALF * lam * (3 * U * U - 1), -2 * m * P * ri, -2 * P * U, Lp()],
         [-2 * m * P * ri, d2 + HALF * lam * (U * U - 1) + U * U, Lp(), -2 * X],
         [-2 * P * U, Lp(), d3, -2 * m * ri * ri],
         [Lp(), -2 * X, -2 * m * ri * ri, d3]]
    z = -(cp + m * ri * c)
    h = c * Pi
    y = [X * h, U * c, z, z]
    ly = [-lap(y[i]) + sum((w[i][j] * y[j] for j in range(4)), Lp()) for i in range(4)]
    out["I5a"] = der(z) - (m - 1) * ri * z + U * U * c
    for i in (1, 2, 3):
        out[f"I5b row {i + 1}"] = ly[i]
    f = X * X - P * P * U * U
    out["I6"] = (r * y[0] * ly[0] - r * f * (der(h) * der(h) + (m * m - 1) * ri * ri * h * h)
                 + der(r * f * h * der(h)))
    return out


def barrier_identity(n: int) -> Lp:
    """(I7) for a general cubic: g = R^n (a0 + a1 R^2 + a2 R^4 + a3 R^6), variable R = rho = "r"."""
    eps = var("eps")
    a = [var(f"a{i}") for i in range(4)]

    def d(p: Lp) -> Lp:
        out = Lp()
        for key, v in p.t.items():
            e = dict(key).get("r", 0)
            out = out + e * Lp({key: v}) * ri
        return out

    def pw(k: int) -> Lp:
        return var("r", k) if k else Lp.of(1)

    pol = sum((a[i] * pw(2 * i) for i in range(4)), Lp())
    p1 = sum((i * a[i] * pw(2 * i - 2) for i in range(1, 4)), Lp())
    p2 = sum((i * (i - 1) * a[i] * pw(2 * i - 4) for i in range(2, 4)), Lp())
    g = pw(n) * pol
    left = d(d(g)) + ri * d(g) - (n * n * ri * ri - 2 * n * eps - 1 + g * g) * g
    right = (4 * pw(2) * p2 + (4 * n + 4) * p1 + (1 + 2 * n * eps) * pol - pw(2 * n) * pol * pol * pol)
    return left - pw(n) * right


def block_identities() -> dict[str, Lp]:
    """(I8): the angular mean of the density of the quadratic form on J_m u, u_j and its conjugate
    v_j being independent symbols and E = exp(i m theta); then the rotation to y."""
    en, ei = var("E"), var("E", -1)
    u = [Lp()] + [var(f"u{j}") for j in range(1, 5)]
    v = [Lp()] + [var(f"v{j}") for j in range(1, 5)]
    h, hb = u[1] * en + v[2] * ei, v[1] * ei + u[2] * en     # xi exp(-i n theta) and its conjugate
    x, xb = u[4] * en + v[3] * ei, v[4] * ei + u[3] * en     # c exp(-i theta) = i x

    def mean(f: Lp) -> Lp:
        return Lp({k: w for k, w in f.t.items() if "E" not in dict(k)})

    re2 = Fraction(1, 4) * (h + hb) * (h + hb)               # Re(h)^2, Im(h)^2
    im2 = -Fraction(1, 4) * (h - hb) * (h - hb)
    # C_r = Re(i x) = (i/2)(x - xb), C_t = Im(i x) = (x + xb)/2, Im h = (h - hb)/(2i), Re h = (h + hb)/2
    cross = X * Fraction(1, 4) * (x - xb) * (h - hb) - P * U * Fraction(1, 4) * (x + xb) * (h + hb)
    zeroth = mean(HALF * lam * (U * U - 1) * h * hb + U * U * x * xb + lam * U * U * re2 + U * U * im2
                  + 4 * cross)
    al, be = (lam + HALF) * U * U - HALF * lam, HALF * (lam - 1) * U * U
    pm, mm = X - P * U, -X - P * U
    v0 = [[al, be, pm, mm], [be, al, mm, pm], [pm, mm, U * U, Lp()], [mm, pm, Lp(), U * U]]
    matrix = sum((v0[i][j] * u[j + 1] * v[i + 1] for i in range(4) for j in range(4)), Lp())
    out = {"I8a": zeroth - matrix}
    # u1 = (y1 - y2)/sqrt2, u2 = (y1 + y2)/sqrt2, u3 = (y3 + y4)/sqrt2, u4 = (y3 - y4)/sqrt2
    ang = [(m + r * P) * (m + r * P), (m - r * P) * (m - r * P), (m - 1) * (m - 1), (m + 1) * (m + 1)]
    full = [[v0[i][j] + (ri * ri * ang[i] if i == j else 0) for j in range(4)] for i in range(4)]
    rot = [[1, -1, 0, 0], [1, 1, 0, 0], [0, 0, 1, 1], [0, 0, 1, -1]]  # times 1/sqrt2
    d2 = m * m * ri * ri + P * P
    d3 = (m * m + 1) * ri * ri + U * U
    w = [[d2 + HALF * lam * (3 * U * U - 1), -2 * m * P * ri, -2 * P * U, Lp()],
         [-2 * m * P * ri, d2 + HALF * lam * (U * U - 1) + U * U, Lp(), -2 * X],
         [-2 * P * U, Lp(), d3, -2 * m * ri * ri],
         [Lp(), -2 * X, -2 * m * ri * ri, d3]]
    for i in range(4):
        for j in range(4):
            got = sum((HALF * rot[k][i] * rot[l][j] * full[k][l] for k in range(4) for l in range(4)), Lp())
            out[f"I8b {i + 1}{j + 1}"] = got - w[i][j]
    return out


def check_identities() -> None:
    found = profile_identities() | block_identities() | {"I7": barrier_identity(3)}
    wrong = [name for name, f in found.items() if not f.zero()]
    need(not wrong, f"identities that fail: {wrong}")


# ---- reading and checking a record -------------------------------------------------------

def no_reals(token: str) -> int:
    raise ValueError(f"non-integer number {token} in the record")


def frac(x: object) -> Fraction:
    need(isinstance(x, list) and len(x) == 2 and all(type(t) is int for t in x) and x[1] > 0,
         f"not a fraction [p, q]: {x}")
    return Fraction(x[0], x[1])


def integer(x: object, lo: int, hi: int, what: str) -> int:
    need(type(x) is int and lo <= x <= hi, f"{what} must be an integer in [{lo}, {hi}]")
    return x


def check(rec: object) -> list[str]:
    need(isinstance(rec, dict) and set(rec) == KEYS, f"keys must be exactly {sorted(KEYS)}")
    need(isinstance(rec["barrier"], dict) and set(rec["barrier"]) == {"P", "s_end"}, "barrier: P and s_end")
    need(isinstance(rec["test_function"], dict) and set(rec["test_function"]) == {"support", "power"},
         "test_function: support and power")
    n = integer(rec["n_min"], 3, 3, "n_min")
    ell = integer(rec["mode_offset"], 1, 1000, "mode_offset")
    lam0 = integer(rec["lambda0"], 1, 10**6, "lambda0")
    eps = frac(rec["eps"])
    need(eps > 0 and 4 * lam0 * eps * eps >= 1, "eps must be at least 1/(2 sqrt(lambda0))")
    need(isinstance(rec["barrier"]["P"], list) and len(rec["barrier"]["P"]) == 4, "P must be a cubic")
    p = trim([frac(x) for x in rec["barrier"]["P"]])
    s1 = Fraction(integer(rec["barrier"]["s_end"], 1, 1000, "s_end"))
    s2 = Fraction(integer(rec["test_function"]["support"], 1, 1000, "support"))
    k = integer(rec["test_function"]["power"], 2, 20, "power")
    need(s1 <= s2, "s_end must be at most the support")
    need(n - eps * s1 > 0, "n - eps s must stay positive on [0, s_end]")
    zero = Fraction(0)
    # Lemma 9
    need(negative_on([-x for x in p], zero, s1), "P is not positive on [0, s_end]")
    need(s1**n * at(p, s1) ** 2 >= 1, "g(R)^2 < 1")
    res = barrier_residual(n, eps, p)
    need(isinstance(rec["residual"], list) and [frac(x) for x in rec["residual"]] == res,
         "recorded residual coefficients differ from the recomputed ones")
    need(negative_on(res, zero, s1), "the barrier inequality fails on [0, s_end]")
    # Lemma 10
    j = form_bound(n, ell, lam0, eps, p, s1, s2, k)
    need(frac(rec["J"]) == j, f"recorded J differs from the recomputed {j}")
    need(j < 0, "J is not negative: the certificate shows nothing")
    need(ell == 1, "the claim is for mode n + 1 (mode_offset 1)")
    # the claims, with the numbers of the record
    den = 1
    while any((den * x).denominator != 1 for x in p):
        den *= 10
        need(den <= 10**12, "P must have decimal coefficients")
    poly = ""
    for i, x in enumerate(p):
        size, body = abs(den * x), "" if i == 0 else "s" if i == 1 else f"s^{i}"
        mono = " ".join(t for t in ("" if size == 1 and i else str(size), body) if t)
        poly += (" - " if x < 0 else " + ") + mono if poly else ("-" if x < 0 else "") + mono
    c0 = 1 + 2 * n * eps
    return [
        f"for P(s) = ({poly})/{den}: P > 0 on [0, {s1}], {s1}^{n} P({s1})^2 >= 1, and "
        f"4 s P'' + {4 * n + 4} P' + ({c0}) P - s^{n} P^3 < 0 on [0, {s1}]",
        f"with the same P and q = (1 - s/{s2})^{k}: J = int_0^{s2} ((q + 2 s q')^2 + (1 + ({eps}) s)^2 q^2 - s q^2) ds"
        f" + ({2 + Fraction(1, lam0)}) (int_0^{s1} s^{n + 1} P^2 q^2 ds + int_{s1}^{s2} s q^2 ds) equals {j}, which is negative",
        "the identities (I1) to (I8) of PROOF.md hold in the ring of Laurent polynomials over Q",
    ]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rec = json.loads(path.read_text(), parse_float=no_reals, parse_constant=no_reals)
        claims = check(rec)
        check_identities()
    except (OSError, ValueError, KeyError, TypeError, Bad) as exc:
        print(f"verify.py: REJECTED {path.name}: {exc}", file=sys.stderr)
        return 1
    print(f"verify.py: OK {path.name}")
    for text in claims:
        print(f"CLAIM: {text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
