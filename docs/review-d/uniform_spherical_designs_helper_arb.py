"""Second interval proof for the certificates of uniform_spherical_designs and uniform_spherical_designs_high.

Written on 2026-12-25 for account D's review by a helper that ran on `claude-sonnet-5-6`. The reviewer (`claude-fable-5-2`)
read this docstring and the routines Group.dim, Group.harmonics, _prove, separated, small_design and records line by line
and found no error; the construction of the groups (quaternions, rotation, canonical) and the self-test were run, not read.
Imports nothing from problems/; reads the certificate and record files as data. Needs python-flint.
Ball arithmetic of python-flint (arb, acb_poly, arb_mat, acb_mat); no float enters any proved inequality.

    PY uniform_spherical_designs_helper_arb.py                 # every certificate and record of both folders
    PY uniform_spherical_designs_helper_arb.py FILE ...        # these certificates
    PY uniform_spherical_designs_helper_arb.py --self-test     # wrong inputs that must be refused

PROVED for an accepted certificate (G, t, k, centres, special flags, N): there is a spherical t-design on S^2 with
exactly N distinct points, the union of the named special orbits and of G x_i, i = 1..k, where the stereographic
coordinates of x_i lie within r = 2^-90 of the recorded ones. The certificate's "fixed" list is used only if the
first choice of coordinates to hold (the last ones) fails.

GROUP. Rotations of quaternions: T the 24 Hurwitz units, O those and the (+-1+-i) type ones, I the 120 icosians,
oriented so that the vertex set cyc(0, +-phi, +-1) is preserved. All matrices are exact over Q(sqrt 5); size,
orthogonality, determinant and closure are tested. The axes are computed from the matrices.

EQUATIONS. n(z) = (z^2 - 1, i (z^2 + 1), -2 z) is a null vector (n.n = 0). For real a put Q_a(z) = a.n(z), a binary
form of degree 2. For real vectors a_1..a_l let F = prod Q_{a_s} (degree 2l) and
    h_F(x) = < F, (x.n)^l >,   < f, g > = sum_k (-1)^k f_k g_{2l-k} / C(2l, k).
 (a) h_F is a harmonic polynomial of degree l in x, because Laplacian (x.n)^l = l (l-1) (n.n) (x.n)^(l-2) = 0.
 (b) h_F is real for real x: every Q_a has conj c_k = (-1)^(1+k) c_{2-k}, so a product of l of them has
     conj c_k = (-1)^(l+k) c_{2l-k}; put this for both arguments of < , > and reindex k -> 2l - k.
 (c) The pairing is SL_2-invariant and each rotation g of R^3 has M in SU(2) with Q_{g a}(M w) = Q_a(w)
     (classical). So h_F(g x) = h_{F'}(x), F' the product over the vectors g^-1 a_s. If the a_s represent a G-stable
     set of axes, g^-1 a_s = lambda_s a_sigma(s) and F' = (prod lambda_s) F. The product of the lambda_s is tested
     to be 1 exactly for every g. So h_F is G-invariant.
 The F used are monomials in the axis products: I: F6^a F10^b F15^e; O: F4^a (V3^2)^b (V3 E6)^e; T: V3^a F4^b E6^e;
 e in {0, 1}, index = l. For every l <= t their number is compared with m_l = dim of the G-invariant harmonics of
 degree l = (1/|G|) sum_g chi_l(g), chi_l the character of SO(3), an integer computed from the element orders.

SUFFICIENCY. A G-invariant X is a t-design iff sum_X h = 0 for every G-invariant harmonic h of degree 1..t
(harmonics of degree >= 1 have mean 0, constants are exact, and a polynomial of degree <= t on S^2 is a sum of
harmonics of degree <= t; averaging over G reduces to invariant ones). The test below shows that the Jacobian of
the chosen h_F (all l <= t) is nonsingular, so these functions are linearly independent; there are m_l of them in
degree l, hence they are a BASIS. No algebraic independence of the basic forms is assumed.
Dividing by |G|, the equations are  F_h(w) = sum_i h(x(w_i)) + sum_{special v} (|G v| / |G|) h(v) = 0.

BOUNDS. Unknowns: the recorded stereographic coordinates w = (u, v) of the x_i, x(w) = (2u, 2v, 1 - |w|^2) /
(1 + |w|^2); surplus coordinates are held at the recorded value.
 (d) sup over S^2 of |h_F| <= ||F|| 2^l / sqrt(C(2l, l)), ||F||^2 = sum |f_k|^2 / C(2l, k): Cauchy-Schwarz and the
     SU(2)-invariance of the norm, whose value on (x.n)^l is that at x = e3, namely 4^l / C(2l, l). Each h is scaled
     so that this bound M is about 1.
 (e) On a great circle h is a trigonometric polynomial of degree <= l, so by Bernstein its first and second
     derivatives are at most l M and l^2 M; hence |grad h| <= l M and the Hessian has norm <= l^2 M.
 (f) The chart is conformal with factor lambda = 2 / (1 + |w|^2) <= 2 and |grad log lambda| <= 1, so
     |x_a| = lambda and the tangential part of x_ab has length <= lambda. Therefore every second derivative of
     h(x(w)) is at most 4 l^2 M + 2 l M <= 6 l^2 M, and on the box |w - w0|_max <= r each entry of the Jacobian
     differs from its value J0 at the centre by at most 12 r l^2 M.  |x(w) - x(w0)| <= 2 sqrt(2) r < 3 r.

KRAWCZYK. With any matrix Y, if |Y F(0)|_a + r sum_b |1 - Y J|_ab < r for all rows a, for every J in the ball matrix
J0 +- 12 r l^2 M, then u -> u - Y F(u) maps the box into itself (mean value theorem row by row, Brouwer), and
||1 - Y J|| < 1 makes Y and J invertible; so F = 0 at a point of the box.

DISTINCT. All N centre images are rounded to multiples of 2^-40 with error <= 2 units, and every pair is shown to
be more than 2^-20 apart (sweep in one coordinate, integers). The true points move by less than 3 r.
"""

from __future__ import annotations

import copy
import json
import sys
import time
from fractions import Fraction as Fr
from itertools import permutations, product
from math import comb
from pathlib import Path

from flint import acb, acb_mat, acb_poly, arb, arb_mat, ctx, fmpq

ROOT = Path(__file__).resolve().parents[2] / "problems"
FOLDERS = ("uniform_spherical_designs", "uniform_spherical_designs_high")
EVAL_PREC = 420  # evaluation of forms and functions
ALG_PREC = 160  # linear algebra
R_LOG2 = 90
ORDER = {"T": 12, "O": 24, "I": 60}


class K:
    """p + q sqrt 5"""

    __slots__ = ("p", "q")

    def __init__(self, p=0, q=0):
        self.p, self.q = Fr(p), Fr(q)

    def __add__(self, o):
        o = k(o)
        return K(self.p + o.p, self.q + o.q)

    __radd__ = __add__

    def __neg__(self):
        return K(-self.p, -self.q)

    def __sub__(self, o):
        return self + (-k(o))

    def __rsub__(self, o):
        return k(o) - self

    def __mul__(self, o):
        o = k(o)
        return K(self.p * o.p + 5 * self.q * o.q, self.p * o.q + self.q * o.p)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = k(o)
        n = o.p * o.p - 5 * o.q * o.q
        return self * K(o.p / n, -o.q / n)

    def __eq__(self, o):
        o = k(o)
        return self.p == o.p and self.q == o.q

    def __hash__(self):
        return hash((self.p, self.q))

    def __bool__(self):
        return bool(self.p or self.q)

    def arb(self):
        v = q2a(self.p)
        return v + q2a(self.q) * arb(5).sqrt() if self.q else v


def k(v):
    return v if isinstance(v, K) else K(v)


def q2a(x):
    return arb(fmpq(x.numerator, x.denominator))


PHI = K(Fr(1, 2), Fr(1, 2))
IPHI = PHI - 1


def require(cond, what):
    if not cond:
        raise ValueError(what)


def parity(p):
    return sum(p[i] > p[j] for i in range(len(p)) for j in range(i + 1, len(p))) % 2


def quaternions(name, flip):
    out = []
    for i in range(4):
        for s in (1, -1):
            out.append(tuple(K(s if j == i else 0) for j in range(4)))
    out += [tuple(K(c) for c in s) for s in product((1, -1), repeat=4)]
    if name == "O":
        for i in range(4):
            for j in range(i + 1, 4):
                for s, u in product((1, -1), repeat=2):
                    out.append(tuple(K(s if c == i else u if c == j else 0) for c in range(4)))
    if name == "I":
        for perm in permutations(range(4)):
            if parity(perm) != flip:
                continue
            for s in product((1, -1), repeat=3):
                base = (K(0), K(s[0]), IPHI * s[1], PHI * s[2])
                out.append(tuple(base[perm[c]] for c in range(4)))
    return out


def rotation(q):
    a, b, c, d = q
    n = a * a + b * b + c * c + d * d
    m = (
        (a * a + b * b - c * c - d * d, 2 * (b * c - a * d), 2 * (b * d + a * c)),
        (2 * (b * c + a * d), a * a - b * b + c * c - d * d, 2 * (c * d - a * b)),
        (2 * (b * d - a * c), 2 * (c * d + a * b), a * a - b * b - c * c + d * d),
    )
    return tuple(tuple(x / n for x in row) for row in m)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def act(g, v):
    return tuple(dot(row, v) for row in g)


def mul(a, b):
    cols = list(zip(*b))
    return tuple(tuple(dot(r, c) for c in cols) for r in a)


IDENT = tuple(tuple(K(int(i == j)) for j in range(3)) for i in range(3))


def cyc(v):
    return [tuple(v[(i - s) % 3] for i in range(3)) for s in range(3)]


def canonical(v):
    """(representative of the line, lambda) with v = lambda * representative."""
    lam = next(c for c in v if c)
    return tuple(c / lam for c in v), lam


class Group:
    def __init__(self, name):
        self.name = name
        for flip in (0, 1):
            els = {rotation(q) for q in quaternions(name, flip)}
            if name != "I":
                break
            vert = {tuple(k(s) * c for c in v) for v in cyc((K(0), PHI, K(1))) + cyc((K(0), PHI, K(-1))) for s in (1, -1)}
            if all(act(g, v) in vert for g in els for v in vert):
                break
        else:
            raise ValueError("no icosian orientation preserves the vertex set")
        require(len(els) == ORDER[name] and IDENT in els, "group order")
        for g in els:
            require(mul(g, tuple(zip(*g))) == IDENT and dot(g[0], cross(g[1], g[2])) == 1, "not a rotation")
            require(all(mul(g, h) in els for h in els), "not closed")
        self.els = sorted(els, key=lambda g: [(c.p, c.q) for row in g for c in row])
        # element orders and axes
        self.orders = []
        line_order = {}
        for g in self.els:
            p, o = g, 1
            while p != IDENT:
                p, o = mul(p, g), o + 1
            self.orders.append(o)
            if o == 1:
                continue
            rows = [tuple(g[i][j] - (1 if i == j else 0) for j in range(3)) for i in range(3)]
            v = next(c for c in (cross(rows[0], rows[1]), cross(rows[0], rows[2]), cross(rows[1], rows[2])) if any(c))
            require(act(g, v) == v, "axis")
            line, _ = canonical(v)
            line_order[line] = max(o, line_order.get(line, 0))
        self.axes = {}
        for line, o in line_order.items():
            self.axes.setdefault(o, []).append(line)
        want = {"T": {2: 3, 3: 4}, "O": {2: 6, 3: 4, 4: 3}, "I": {2: 15, 3: 10, 5: 6}}[name]
        require({o: len(v) for o, v in self.axes.items()} == want, "axes")
        self._basic = None
        self._harm = {}

    def character(self, lines):
        """product of the lambda_s for every g; all 1 means h_F is invariant."""
        out = set()
        rep = set(lines)
        for g in self.els:
            tot, seen = K(1), set()
            for a in lines:
                line, lam = canonical(act(g, a))
                require(line in rep, "axis set not stable")
                seen.add(line)
                tot = tot * lam
            require(len(seen) == len(rep), "not a permutation")
            out.add((tot.p, tot.q))
        return out

    def dim(self, l):
        """(1/|G|) sum_g chi_l(g), chi_l(angle th) = sin((2l+1) th / 2) / sin(th / 2)."""
        count = {o: self.orders.count(o) for o in set(self.orders)}
        tot = 0
        for o, n in count.items():
            if o == 1:
                tot += n * (2 * l + 1)
            elif o == 2:
                tot += n * (-1) ** l
            elif o == 3:
                tot += n * (1, 0, -1)[l % 3]
            elif o == 4:
                tot += n * (1, 1, -1, -1)[l % 4]
            else:  # order 5: half of them by 72 and half by 144 degrees, chi sums 2, phi+(1-phi), 0, -1, -2
                require(o == 5 and n % 2 == 0, "order")
                tot += n // 2 * (2, 1, 0, -1, -2)[l % 5]
        require(tot % len(self.els) == 0, "character sum")
        return tot // len(self.els)

    def basic(self):
        """[(index l, list of the lines a_s)] for the basic invariant forms; the last one is used at most once."""
        ax = self.axes
        if self.name == "I":
            out = [ax[5], ax[3], ax[2]]
        elif self.name == "O":
            out = [ax[3], ax[4] + ax[4], ax[4] + ax[2]]
        else:
            six = [canonical(v)[0] for v in cyc((K(1), K(1), K(0))) + cyc((K(1), K(-1), K(0)))]
            out = [ax[2], ax[3], six]
        for lines in out:
            require(self.character(lines) == {(Fr(1), Fr(0))}, "a basic form is not invariant")
        return out

    def harmonics(self, t):
        """{l: (arb/acb matrix rows R with h(x) = R . coeffs((x.n)^l), bound M)} for l <= t."""
        ctx.prec = EVAL_PREC
        if self._basic is None:
            forms = []
            for lines in self.basic():
                f = acb_poly([1])
                for a in lines:
                    f = f * qpoly([c.arb() for c in a])
                forms.append((len(lines), f))
            self._basic = forms
        (d1, f1), (d2, f2), (d3, f3) = self._basic
        p1, p2 = [acb_poly([1])], [acb_poly([1])]
        while d1 * len(p1) <= t:
            p1.append(p1[-1] * f1)
        while d2 * len(p2) <= t:
            p2.append(p2[-1] * f2)
        for l in range(1, t + 1):
            if l in self._harm:
                continue
            forms = []
            for e in (0, 1):
                for b in range(l // d2 + 1):
                    rest = l - e * d3 - b * d2
                    if rest >= 0 and rest % d1 == 0:
                        f = p1[rest // d1] * p2[b]
                        forms.append(f * f3 if e else f)
            require(len(forms) == self.dim(l), f"degree {l}: {len(forms)} forms, dimension {self.dim(l)}")
            rows, bound = [], arb(0)
            binom = [comb(2 * l, j) for j in range(2 * l + 1)]
            for f in forms:
                c = pad(f, 2 * l + 1)
                norm2 = arb(0)
                for j, v in enumerate(c):
                    norm2 += (v.real * v.real + v.imag * v.imag) / binom[j]
                sup = norm2.sqrt() * arb(2) ** l / arb(binom[l]).sqrt()
                s = (1 / sup).mid()
                m = (s * sup).abs_upper()
                bound = bound.max(m) if rows else m
                rows.append([c[2 * l - j] * (s if j % 2 == 0 else -s) / binom[j] for j in range(2 * l + 1)])
            self._harm[l] = (rows, bound)
        return self._harm


def qpoly(a):
    """Q_a(z) = a . n(z), coefficients from z^0."""
    return acb_poly([acb(-a[0], a[1]), acb(-2 * a[2]), acb(a[0], a[1])])


def dpowers(a, t):
    q = qpoly(a)
    out = [acb_poly([1])]
    for _ in range(t):
        out.append(out[-1] * q)
    return out


def pad(f, n):
    c = f.coeffs()
    require(len(c) <= n, "degree")
    return c + [acb(0)] * (n - len(c))


GROUPS = {}


def group(name):
    if name not in GROUPS:
        GROUPS[name] = Group(name)
    return GROUPS[name]


def special_orbits(G, flags):
    """[(size, sorted orbit of an exact vector)] in the order of the certificate format."""
    o, z = K(1), K(0)
    reps = {
        "T": (((o, o, o), 4), ((-o, -o, -o), 4), ((o, z, z), 6)),
        "O": (((o, z, z), 6), ((o, o, o), 8), ((o, o, z), 12)),
        "I": (((z, PHI, o), 12), ((o, o, o), 20), ((o, z, z), 30)),
    }[G.name]
    out = []
    for flag, (v, size) in zip(flags, reps):
        if flag:
            orb = sorted({act(g, v) for g in G.els}, key=lambda w: [(c.p, c.q) for c in w])
            require(len(orb) == size, "special orbit size")
            out.append((size, orb))
    return out


def read(cert):
    require(isinstance(cert, dict), "not an object")
    name, t, kk, N, den = (cert.get(x) for x in ("group", "t", "k", "N", "den_log2"))
    require(isinstance(name, str) and name in ORDER, "group")
    require(all(type(x) is int for x in (t, kk, N, den)) and t >= 1 and kk >= 1 and den >= 0, "t, k, N, den_log2")
    uv, sp, fixed = cert.get("uv_num"), cert.get("special"), cert.get("fixed")
    require(all(type(x) is list and all(type(y) is int for y in x) for x in (uv, sp, fixed)), "lists of integers")
    require(len(uv) == 2 * kk and len(sp) == 3 and set(sp) <= {0, 1}, "lengths")
    return name, t, kk, N, den, uv, sp, fixed


def separated(points):
    """points: list of triples of balls; True if all pairs are more than 2^-20 apart."""
    ctx.prec = 100
    q = []
    for p in points:
        row = []
        for c in p:
            y = c * arb(2) ** 40
            f = int(y.mid().floor().unique_fmpz())
            require(bool(abs(y - f) < 2), "rounding")
            row.append(f)
        q.append(tuple(row))
    q.sort()
    thr = 1 << 20
    for i, a in enumerate(q):
        for j in range(i + 1, len(q)):
            b = q[j]
            if b[0] - a[0] > thr + 4:
                break
            if sum(max(0, abs(x - y) - 4) ** 2 for x, y in zip(a, b)) <= thr * thr:
                return False
    return True


def prove(cert):
    """None if proved, else the reason."""
    try:
        return _prove(cert)
    except (ValueError, ZeroDivisionError) as e:
        return str(e)


def _prove(cert):
    name, t, kk, N, den, uv, sp, fixed = read(cert)
    G = group(name)
    order = len(G.els)
    spec = special_orbits(G, sp)
    require(N == order * kk + sum(s for s, _ in spec), "N is not |G| k + special")
    n = sum(G.dim(l) for l in range(1, t + 1))
    require(1 <= n <= 2 * kk, f"{n} equations, {2 * kk} unknowns")
    harm = G.harmonics(t)

    ctx.prec = EVAL_PREC
    centres, tangents = [], []
    two = 1 << den
    for i in range(kk):
        u, v = Fr(uv[2 * i], two), Fr(uv[2 * i + 1], two)
        d = 1 + u * u + v * v
        p = (2 * u / d, 2 * v / d, (1 - u * u - v * v) / d)
        require(dot(p, p) == 1, "centre not on the sphere")
        pu = (2 * (1 - u * u + v * v) / d**2, -4 * u * v / d**2, -4 * u / d**2)
        pv = (-4 * u * v / d**2, 2 * (1 + u * u - v * v) / d**2, -4 * v / d**2)
        require(dot(p, pu) == 0 and dot(p, pv) == 0, "tangents")
        centres.append([q2a(c) for c in p])
        tangents.append(([q2a(c) for c in pu], [q2a(c) for c in pv]))
    pw = [dpowers(p, t) for p in centres]
    dq = [(qpoly(a), qpoly(b)) for a, b in tangents]
    # special orbits: one representative each, weight size / |G|
    spw, spnorm = [], []
    for size, orb in spec:
        v = [c.arb() for c in orb[0]]
        spw.append((Fr(size, order), dpowers(v, t)))
        spnorm.append(dot(orb[0], orb[0]).arb().sqrt())

    F, J, E = [], [], []
    r = arb(2) ** (-R_LOG2)
    for l in range(1, t + 1):
        rows, M = harm[l]
        if not rows:
            continue
        ctx.prec = EVAL_PREC
        m, width = len(rows), 2 * l + 1
        cols = [pad(pw[i][l], width) for i in range(kk)]
        for i in range(kk):
            base = pw[i][l - 1]
            cols.append(pad(base * dq[i][0], width))
            cols.append(pad(base * dq[i][1], width))
        for (weight, powers), nv in zip(spw, spnorm):
            s = q2a(weight) / nv**l
            cols.append([c * s for c in pad(powers[l], width)])
        R = acb_mat(m, width, [c for row in rows for c in row])
        W = acb_mat(width, len(cols), [cols[c][j] for j in range(width) for c in range(len(cols))])
        H = R * W
        for a in range(m):
            val = arb(0)
            for i in range(kk):
                require(H[a, i].imag.contains(0), "h not real")
                val += H[a, i].real
            for s in range(len(spw)):
                val += H[a, 3 * kk + s].real
            F.append(val)
            J.append([H[a, kk + c].real * l for c in range(2 * kk)])
            E.append(12 * r * l * l * M)
    require(len(F) == n, "equation count")

    reason = "Krawczyk test fails"
    choices = [set(range(n, 2 * kk))]
    if len(fixed) == 2 * kk - n and len(set(fixed)) == len(fixed) and set(fixed) <= set(range(2 * kk)):
        choices.append(set(fixed))
    for held in choices:
        ctx.prec = ALG_PREC
        keep = [c for c in range(2 * kk) if c not in held]
        J0 = arb_mat(n, n, [J[a][c] + 0 for a in range(n) for c in keep])
        ident = arb_mat(n, n, [int(a == b) for a in range(n) for b in range(n)])
        try:
            Y = J0.mid().solve(ident, algorithm="approx").mid()
        except ZeroDivisionError:
            reason = "singular Jacobian"
            continue
        A = ident - Y * J0
        z = Y * arb_mat(n, 1, F)
        Yabs = arb_mat(n, n, [Y[a, b].abs_upper() for a in range(n) for b in range(n)])
        spread = Yabs * arb_mat(n, 1, E)
        bad = None
        for a in range(n):
            s = arb(0)
            for b in range(n):
                s += A[a, b].abs_upper()
            if not bool(z[a, 0].abs_upper() + r * (s + n * spread[a, 0]) < r):
                bad = a
                break
        if bad is None:
            break
        reason = f"Krawczyk test fails in row {bad}"
    else:
        return reason

    ctx.prec = 100
    pts = [[dot_arb(row, p) for row in rows_] for p in centres for rows_ in rot_arb(G)]
    for size, orb in spec:
        for w in orb:
            nv = dot(w, w).arb().sqrt()
            pts.append([c.arb() / nv for c in w])
    require(len(pts) == N, "number of points")
    require(separated(pts), "points not separated")
    return None


def rot_arb(G):
    if not hasattr(G, "_rot"):
        ctx.prec = 100
        G._rot = [[[c.arb() for c in row] for row in g] for g in G.els]
    return G._rot


def dot_arb(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def small_design(name, t):
    """exact: a finite X is a t-design iff sum_{x,y} P_l(<x,y>) = 0 for l = 1..t."""
    o, z = K(1), K(0)
    pts = {
        "antipodal pair": [(z, z, o), (z, z, -o)],
        "tetrahedron": [(o, o, o), (o, -o, -o), (-o, o, -o), (-o, -o, o)],
        "octahedron": [tuple(k(s) * c for c in v) for v in cyc((o, z, z)) for s in (1, -1)],
        "icosahedron": [tuple(k(s) * c for c in v) for v in cyc((z, PHI, o)) + cyc((z, PHI, -o)) for s in (1, -1)],
    }[name]
    require(len(set(pts)) == len(pts), "points repeat")
    n2 = dot(pts[0], pts[0])
    require(all(dot(p, p) == n2 for p in pts), "not on one sphere")
    cos = [dot(a, b) / n2 for a in pts for b in pts]
    for l in range(1, t + 1):
        p0, p1 = [K(1)] * len(cos), list(cos)
        for m in range(1, l):
            p0, p1 = p1, [((2 * m + 1) * c * b - m * a) / (m + 1) for c, a, b in zip(cos, p0, p1)]
        require(sum(p1, K(0)) == 0, f"{name}: moment {l}")
    return len(pts)


def load(path):
    return json.loads(Path(path).read_text())


def self_test():
    ok = True
    names = ["uniform_spherical_designs/certificates/" + f for f in ("T013.json", "O009.json", "I011.json")]
    certs = {n.rsplit("/", 1)[1]: load(ROOT / n) for n in names}
    certs["T008.json"] = load(ROOT / "uniform_spherical_designs/certificates/T008.json")
    certs["I029.json"] = load(ROOT / "uniform_spherical_designs/certificates/I029.json")
    # machinery: h is invariant under every group element (at one point, to high precision)
    for name in "TOI":
        G = group(name)
        harm = G.harmonics(16)
        ctx.prec = EVAL_PREC
        x = (K(Fr(2, 7)), K(Fr(3, 7)), K(Fr(6, 7)))
        for l in (3, 4, 6, 9, 10, 12, 15, 16):
            rows, _ = harm[l]
            for g in G.els[:: max(1, len(G.els) // 12)]:
                a = pad(dpowers([c.arb() for c in x], l)[l], 2 * l + 1)
                b = pad(dpowers([c.arb() for c in act(g, x)], l)[l], 2 * l + 1)
                for row in rows:
                    diff = sum((c * (p - q) for c, p, q in zip(row, a, b)), acb(0))
                    if not (diff.real.contains(0) and diff.imag.contains(0) and diff.abs_upper() < arb("1e-60")):
                        print(f"SELF-TEST FAIL invariance {name} l={l}")
                        ok = False
    print("invariance of the h_F under the group: checked for T, O, I")

    def expect(label, cert, accept):
        nonlocal ok
        err = prove(cert)
        good = (err is None) == accept
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} {label}: {'accepted' if err is None else 'refused (' + err + ')'}", flush=True)

    for fn, c in certs.items():
        order = ORDER[c["group"]]
        expect(f"{fn} as recorded", c, True)
        for label, delta in (("1e-6", (1 << c["den_log2"]) // 10**6), ("2^-60", 1 << (c["den_log2"] - 60))):
            d = copy.deepcopy(c)
            d["uv_num"][0] += delta
            expect(f"{fn} centre moved by {label}", d, False)
        d = copy.deepcopy(c)
        d["t"] += 1
        expect(f"{fn} t raised by 1", d, False)
        d = copy.deepcopy(c)
        d["t"] += 2
        expect(f"{fn} t raised by 2", d, False)
        d = copy.deepcopy(c)
        if d["k"] > 1:
            d["k"] -= 1
            d["uv_num"] = d["uv_num"][:-2]
            d["N"] -= order
            d["fixed"] = [f for f in d["fixed"] if f < 2 * d["k"]]
            expect(f"{fn} one orbit left out", d, False)
            d = copy.deepcopy(c)
            d["uv_num"][-2:] = d["uv_num"][:2]
            expect(f"{fn} one orbit repeated in place of another", d, False)
        if any(c["special"]):
            d = copy.deepcopy(c)
            d["special"] = [0, 0, 0]
            d["N"] = order * d["k"]
            expect(f"{fn} special orbits left out", d, False)
        if c["group"] != "T":  # not for T: see below
            d = copy.deepcopy(c)
            other = {"O": "I", "I": "O"}[c["group"]]
            sizes = {"O": (6, 8, 12), "I": (12, 20, 30)}[other]
            d["group"] = other
            d["N"] = ORDER[other] * d["k"] + sum(s for s, f in zip(sizes, d["special"]) if f)
            expect(f"{fn} group {c['group']} replaced by {other}", d, False)
    # O and I contain T, and G x_i for a larger group G is a union of rotated copies of the T-design T x_i. So a T
    # certificate with no special orbit, read as an O or I certificate, states something TRUE and must be accepted.
    for fn in ("T008.json", "T013.json"):
        for other in ("O", "I"):
            d = copy.deepcopy(certs[fn])
            d["group"], d["N"] = other, ORDER[other] * d["k"]
            expect(f"{fn} read as an {other} certificate (a true statement)", d, True)
    print("self-test", "passed" if ok else "FAILED")
    return 0 if ok else 1


def records(proved):
    """every row of every record names a design proved here with degree >= t, the row's N and the bound."""
    ok = True
    for folder, fname, lo, hi, slack in (
        (FOLDERS[0], "result.json", 1, 100, 0),
        (FOLDERS[1], "result.json", 101, 125, 72),
        (FOLDERS[1], "result_half.json", 101, 125, 0),
    ):
        data = load(ROOT / folder / fname)
        rows = data["designs"]
        bad = []
        if [r["t"] for r in rows] != list(range(lo, hi + 1)):
            bad.append("degrees")
        for row in rows:
            t, d, N = row["t"], row["design"], row["N"]
            if d.endswith(".json"):
                got = proved.get((folder, d))
                if not got or got[0] < t or got[1] != N:
                    bad.append(t)
            else:
                need = small_design(d, t)
                if need != N:
                    bad.append(t)
            if 2 * N > (t + 1) ** 2 + slack:
                bad.append(("bound", t))
        ok &= not bad
        print(f"record {folder}/{fname}: {len(rows)} rows, t = {lo}..{hi}: {'all covered' if not bad else f'NOT covered: {bad}'}")
    return ok


def main(args):
    if args == ["--self-test"]:
        return self_test()
    files = [Path(a).resolve() for a in args] or [f for d in FOLDERS for f in sorted((ROOT / d / "certificates").glob("*.json"))]
    files.sort(key=lambda f: (load(f).get("k", 0) * load(f).get("t", 0), str(f)))
    proved, bad, start = {}, 0, time.time()
    for f in files:
        t0 = time.time()
        cert = load(f)
        err = prove(cert)
        bad += err is not None
        if err is None:
            proved[(f.parent.parent.name, f.name)] = (cert["t"], cert["N"])
        info = err or f"{cert['group']} t={cert['t']} N={cert['N']} k={cert['k']} special={cert['special']}"
        print(f"{'FAIL' if err else 'PROVED'} {f.parent.parent.name}/{f.name}: {info} [{time.time() - t0:.1f}s]", flush=True)
    print(f"{len(files) - bad} of {len(files)} certificates proved in {time.time() - start:.0f} s")
    if not args:
        bad += not records(proved)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
