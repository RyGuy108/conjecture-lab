"""Helper H1a, polynomial_preserving_maps: the changed sentences of PROOF.md (section 1, q >= 3; section 3).

Exact arithmetic in finite fields built here (elements are ints, digits in base p are the coefficients of a
polynomial modulo an irreducible polynomial found by trial division).  Nothing is imported from the repository.

Part 1  K with q^2 elements, F = {z : z^q = z}, every w in K outside F: N = z^(q+1) for z = x_1 + x_2 w is
        x_1^2 + (w + w^q) x_1 x_2 + w^(q+1) x_2^2 with coefficients in F, zero only at 0; P = N^(q-1); the map phi;
        the formal gradients; rad P; for even q the coefficient r is not 0.   q = 3, 4, 5, 7, 8, 9.
Part 2  Section 3: the images of the two points and of their sum under phi = D phi_k, from the definitions,
        and a random sample of the equation P(phi(X) + c phi(Y)) = P(X + cY).
"""
import itertools
import random
import sys

random.seed(20270101)
FAIL = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + (" : " + detail if detail else ""))
    if not ok:
        FAIL.append(name)


class Field:
    def __init__(self, p, d):
        self.p, self.d, self.size = p, d, p ** d
        self.mod = self._irreducible()
        n = self.size
        self.addt = [[self._add(a, b) for b in range(n)] for a in range(n)]
        self.mult = [[0] * n for _ in range(n)]
        for a in range(n):
            for b in range(a, n):
                self.mult[a][b] = self.mult[b][a] = self._mul(a, b)
        self.negt = [next(b for b in range(n) if self.addt[a][b] == 0) for a in range(n)]
        self.invt = [None] + [next(b for b in range(1, n) if self.mult[a][b] == 1) for a in range(1, n)]

    def _digits(self, a, length=None):
        out = []
        while a:
            out.append(a % self.p)
            a //= self.p
        return out + [0] * ((length or 0) - len(out))

    def _undigits(self, ds):
        return sum(x * self.p ** i for i, x in enumerate(ds))

    def _polymod(self, a, m):
        a = list(a)
        dm = len(m) - 1
        inv = pow(m[-1], -1, self.p)
        for i in range(len(a) - 1, dm - 1, -1):
            f = a[i] * inv % self.p
            if f:
                for j in range(dm + 1):
                    a[i - dm + j] = (a[i - dm + j] - f * m[j]) % self.p
        return a[:dm]

    def _irreducible(self):
        p, d = self.p, self.d
        if d == 1:
            return [0, 1]
        for low in itertools.product(range(p), repeat=d):
            m = list(low) + [1]
            ok = True
            for dd in range(1, d // 2 + 1):
                for lowd in itertools.product(range(p), repeat=dd):
                    div = list(lowd) + [1]
                    if not any(self._polymod(m, div)):
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                return m
        raise ValueError("no irreducible polynomial")

    def _add(self, a, b):
        da, db = self._digits(a, self.d), self._digits(b, self.d)
        return self._undigits([(x + y) % self.p for x, y in zip(da, db)])

    def _mul(self, a, b):
        da, db = self._digits(a, self.d), self._digits(b, self.d)
        prod = [0] * (2 * self.d - 1)
        for i, x in enumerate(da):
            for j, y in enumerate(db):
                prod[i + j] = (prod[i + j] + x * y) % self.p
        if self.d == 1:
            return prod[0] % self.p
        return self._undigits(self._polymod(prod, self.mod))

    def add(self, *xs):
        r = 0
        for x in xs:
            r = self.addt[r][x]
        return r

    def mul(self, *xs):
        r = 1
        for x in xs:
            r = self.mult[r][x]
        return r

    def sub(self, a, b):
        return self.addt[a][self.negt[b]]

    def power(self, a, e):
        r = 1
        for _ in range(e):
            r = self.mult[r][a]
        return r

    def times(self, n, a):
        """n * a for a whole number n >= 0 (repeated addition)."""
        r = 0
        for _ in range(n % self.p):
            r = self.addt[r][a]
        return r


def field_axioms(k):
    n = k.size
    ok = all(k.addt[a][0] == a and k.mult[a][1] == a for a in range(n))
    ok &= all(k.invt[a] is not None for a in range(1, n))
    sample = [(random.randrange(n), random.randrange(n), random.randrange(n)) for _ in range(400)]
    ok &= all(k.mul(a, k.add(b, c)) == k.add(k.mul(a, b), k.mul(a, c)) and k.mul(a, k.mul(b, c)) == k.mul(k.mul(a, b), c)
              for a, b, c in sample)
    return ok


def rank2(vectors, k):
    """Rank of a list of vectors of length 2 over k."""
    nz = [v for v in vectors if v != (0, 0)]
    if not nz:
        return 0
    a = nz[0]
    for b in nz:
        if k.sub(k.mul(a[0], b[1]), k.mul(a[1], b[0])) != 0:
            return 2
    return 1


# ---------------------------------------------------------------- Part 1
def part1(p, d):
    q = p ** d
    k = Field(p, 2 * d)
    ok_field = field_axioms(k)
    f_el = [z for z in range(k.size) if k.power(z, q) == z]
    ok_field &= len(f_el) == q and all(k.add(a, b) in f_el and k.mul(a, b) in f_el for a in f_el for b in f_el)
    check("q=%d: K with q^2 elements, F = fixed points of z -> z^q has q elements and is closed" % q, ok_field)
    fset = set(f_el)
    pts = [(a, b) for a in f_el for b in f_el]
    ok_coeff = ok_form = ok_zero = ok_p = ok_r = ok_grad = ok_gradformula = ok_rad = ok_deg = True
    ws = [w for w in range(k.size) if w not in fset]
    r_zero_odd = 0
    for w in ws:
        # 1, w is a basis of K over F: the q^2 values x_1 + x_2 w are different
        ok_form &= len({k.add(a, k.mul(b, w)) for a, b in pts}) == q * q
        r, s = k.add(w, k.power(w, q)), k.power(w, q + 1)
        ok_coeff &= r in fset and s in fset
        nval = {}
        for a, b in pts:
            z = k.add(a, k.mul(b, w))
            lhs = k.power(z, q + 1)
            ok_form &= k.power(z, q) == k.add(a, k.mul(b, k.power(w, q)))
            rhs = k.add(k.mul(a, a), k.mul(r, a, b), k.mul(s, b, b))
            ok_form &= lhs == rhs and lhs in fset
            nval[(a, b)] = rhs
            ok_zero &= (rhs == 0) == ((a, b) == (0, 0))
        if p == 2:
            ok_r &= r != 0
        else:
            r_zero_odd += r == 0
        # x -> gradient of N at x is (2 x_1 + r x_2, r x_1 + 2 s x_2); invertible iff 4s - r^2 != 0
        two = k.times(2, 1)
        detg = k.sub(k.mul(two, two, s), k.mul(r, r))
        ok_grad &= detg != 0
        # P = N^(q-1) as a formal polynomial with coefficients in F: dict (i, j) -> coefficient of x_1^i x_2^j
        poly = {(0, 0): 1}
        for _ in range(q - 1):
            new = {}
            for (i, j), c in poly.items():
                for (di, dj), c2 in (((2, 0), 1), ((1, 1), r), ((0, 2), s)):
                    key = (i + di, j + dj)
                    new[key] = k.add(new.get(key, 0), k.mul(c, c2))
            poly = {key: c for key, c in new.items() if c}
        ok_deg &= bool(poly) and all(i + j == 2 * (q - 1) for i, j in poly) and 2 * (q - 1) >= q

        def ev(pl, a, b):
            return k.add(*[k.mul(c, k.power(a, i), k.power(b, j)) for (i, j), c in pl.items()]) if pl else 0

        d1 = {(i - 1, j): k.times(i, c) for (i, j), c in poly.items() if i and k.times(i, c)}
        d2 = {(i, j - 1): k.times(j, c) for (i, j), c in poly.items() if j and k.times(j, c)}
        grads = []
        for a, b in pts:
            pv = ev(poly, a, b)
            ok_p &= pv == (0 if (a, b) == (0, 0) else 1) and pv == k.power(nval[(a, b)], q - 1)
            g = (ev(d1, a, b), ev(d2, a, b))
            grads.append(g)
            if (a, b) != (0, 0):
                fac = k.mul(k.times(q - 1, 1), k.power(nval[(a, b)], q - 2))
                gn = (k.add(k.mul(two, a), k.mul(r, b)), k.add(k.mul(r, a), k.mul(two, s, b)))
                ok_gradformula &= g == (k.mul(fac, gn[0]), k.mul(fac, gn[1])) and g != (0, 0)
        ok_grad &= rank2(grads, k) == 2
        # rad P from the definition
        pfun = {pt: ev(poly, *pt) for pt in pts}
        rad = [u for u in pts if all(pfun[(k.add(a[0], k.mul(c, u[0])), k.add(a[1], k.mul(c, u[1])))] == pfun[a]
                                     for a in pts for c in f_el)]
        ok_rad &= rad == [(0, 0)]
    check("q=%d: coefficients 1, w + w^q, w^(q+1) lie in F, for all %d elements w outside F" % (q, len(ws)), ok_coeff)
    check("q=%d: z^q = x_1 + x_2 w^q and z^(q+1) = x_1^2 + r x_1 x_2 + s x_2^2 on F^2, with values in F" % q, ok_form)
    check("q=%d: N is 0 only at 0" % q, ok_zero)
    check("q=%d: P = N^(q-1) is homogeneous of degree 2(q-1) >= q, P(0) = 0 and P(x) = 1 elsewhere" % q, ok_p and ok_deg)
    if p == 2:
        check("q=%d (even): r = w + w^q is not 0" % q, ok_r)
    else:
        print("     q=%d (odd): r = 0 for %d of the %d choices of w (allowed; only even q needs r != 0)" % (q, r_zero_odd, len(ws)))
    check("q=%d: gradient of N is an invertible linear map; formal gradient of P is (q-1) N^(q-2) grad N; rank 2" % q,
          ok_grad and ok_gradformula)
    check("q=%d: rad P = 0 from the definition" % q, ok_rad)
    # the map phi, for every k other than 0, 1 and every line F e; P is the function 0 at 0 and 1 elsewhere
    pfun = {pt: (0 if pt == (0, 0) else 1) for pt in pts}
    lines = [(1, b) for b in f_el] + [(0, 1)]
    ok_phi = ok_bij = ok_hom = ok_nonadd = True
    nmaps = 0
    vadd = lambda u, v: (k.add(u[0], v[0]), k.add(u[1], v[1]))
    vsc = lambda c, u: (k.mul(c, u[0]), k.mul(c, u[1]))
    for kk in f_el:
        if kk in (0, 1):
            continue
        for e in lines:
            line = {vsc(c, e) for c in f_el}
            phi = {x: (vsc(kk, x) if x in line else x) for x in pts}
            nmaps += 1
            ok_bij &= len(set(phi.values())) == len(pts)
            ok_hom &= all(phi[vsc(c, x)] == vsc(c, phi[x]) for c in f_el for x in pts)
            scaled = {(c, y): vsc(c, y) for c in f_el for y in pts}
            for x in pts:
                px = phi[x]
                for y in pts:
                    py = phi[y]
                    for c in f_el:
                        if pfun[vadd(x, scaled[(c, y)])] != pfun[vadd(px, scaled[(c, py)])]:
                            ok_phi = False
            v = next(x for x in pts if x not in line)
            ok_nonadd &= phi[vadd(e, v)] == vadd(e, v) and vadd(phi[e], phi[v]) == vadd(vsc(kk, e), v) != vadd(e, v)
    check("q=%d: phi is a bijection with phi(cx) = c phi(x), preserves P for all x, y, c, and is not additive" % q,
          ok_phi and ok_bij and ok_hom and ok_nonadd, "%d maps (every k, every line)" % nmaps)


# ---------------------------------------------------------------- Part 2
def part2(p, d, pairs):
    f = Field(p, d)
    q = f.size
    root = lambda a: f.power(a, p ** (d - 1))          # the p-th root
    ok_root = all(f.power(root(a), p) == a for a in range(q))
    nvar = 2 * p + 2                                   # x_1, x_2, x_3, a_1..a_(p-1), b_0..b_(p-1)
    ia = lambda j: 2 + j                               # index of a_j, j = 1..p-1
    ib = lambda j: p + 2 + j                           # index of b_j, j = 0..p-1

    def pol(x):
        x1, x2, x3 = x[0], x[1], x[2]
        t = f.mul(f.power(x1, p - 1), f.power(x2, p - 1), x3)
        for j in range(1, p):
            t = f.add(t, f.mul(x3, f.power(x1, p - 1 - j), f.power(x2, j - 1), f.power(x[ia(j)], p)))
        for j in range(p):
            t = f.sub(t, f.mul(f.power(x1, p - 1 - j), f.power(x2, j), f.power(x[ib(j)], p)))
        return t

    def phi(x, kk):
        v = [root(x[0]), root(x[1]), root(x[2])]
        y = list(x)
        one_k = f.sub(1, kk)
        for j in range(1, p):
            y[ia(j)] = f.add(f.mul(kk, x[ia(j)]), f.mul(one_k, f.power(v[0], j), f.power(v[1], p - j)))
        for j in range(p):
            y[ib(j)] = f.add(f.mul(kk, x[ib(j)]), f.mul(one_k, f.power(v[0], j), f.power(v[1], p - 1 - j), v[2]))
        # D: x_3 times k^(-p), every b_j times k^(-1)
        kinv = f.invt[kk]
        y[2] = f.mul(y[2], f.power(kinv, p))
        for j in range(p):
            y[ib(j)] = f.mul(y[ib(j)], kinv)
        return y

    vadd = lambda u, v: [f.add(a, b) for a, b in zip(u, v)]
    vsc = lambda c, u: [f.mul(c, a) for a in u]
    ok_pts = ok_pres = True
    nk = 0
    for kk in range(2, q):
        nk += 1
        e1 = [1] + [0] * (nvar - 1)
        e2 = [0, 1] + [0] * (nvar - 2)
        i1, i2, i12 = phi(e1, kk), phi(e2, kk), phi(vadd(e1, e2), kk)
        ok_pts &= i1[ia(1)] == 0 and i2[ia(1)] == 0
        ok_pts &= i12[ia(1)] == f.sub(1, kk) and i12[ia(1)] != 0
        ok_pts &= vadd(i1, i2) != i12
        for _ in range(pairs):
            x = [random.randrange(q) for _ in range(nvar)]
            y = [random.randrange(q) for _ in range(nvar)]
            c = random.randrange(q)
            ok_pres &= pol(vadd(phi(x, kk), vsc(c, phi(y, kk)))) == pol(vadd(x, vsc(c, y)))
    check("F with %d elements, p = %d: p-th roots; images of the two points have a_1 = 0, of the sum a_1 = 1 - k != 0"
          % (q, p), ok_root and ok_pts, "every k other than 0, 1 (%d values)" % nk)
    check("F with %d elements: phi = D phi_k preserves P on %d random (X, Y, c) for each k" % (q, pairs), ok_pres)


for p_, d_ in ((3, 1), (2, 2), (5, 1), (7, 1), (2, 3), (3, 2)):
    part1(p_, d_)
for p_, d_, n_ in ((2, 2, 400), (2, 3, 200), (3, 2, 100), (3, 3, 30), (5, 2, 30)):
    part2(p_, d_, n_)
print("FAIL" if FAIL else "OK")
sys.exit(1 if FAIL else 0)
