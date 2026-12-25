"""Turn cert_branch.json (writecert.py) into branch.json.gz, the record that verify_branch.py reads.

    python3 record_branch.py cert_branch.json OUT.json.gz

It also finds the four "relations": each writes one polynomial in the z_i as a combination, over Q(sqrt 5), of
images of the charge 0 forms that carry the factor M - 5. The combinations are found modulo one large prime,
turned into fractions, and checked exactly by verify_branch.py, not here.
"""
import gzip
import json
import math
import random
import sys

r_ = random.Random(1)


def prime(p):
    return all(pow(a, p - 1, p) == 1 for a in (2, 3, 5, 7, 11, 13))


P = 2**2000 + 3
while not (P % 5 in (1, 4) and P % 4 == 3 and prime(P)):
    P += 1 if P % 2 == 0 else 2
R = pow(5, (P + 1) // 4, P)
assert R * R % P == 5
SMALL = next(p for p in range(2**61 - 1, 0, -2) if p % 5 in (1, 4) and p % 4 == 3 and prime(p))
RS = pow(5, (SMALL + 1) // 4, SMALL)

C = json.load(open(sys.argv[1]))
D = int(C["D"], 16)
sectors = []
for kind, factor in (("S", "1"), ("L", "M-5")):
    for charge, mono in C["basis"][kind].items():
        blocks = [
            {"forms": b["forms"], "matrix": [[[int(a, 16), int(c, 16)] for a, c in row] for row in b["Z"]]}
            for b in C["blocks"] if b["kind"] == kind and b["charge"] == int(charge)
        ]
        sectors.append({"factor": factor, "charge": int(charge), "monomials": mono, "blocks": blocks})

edges = sorted(sorted(e) for e in C["edges"])
near = [[[min(a, b), max(a, b)] in edges for b in range(12)] for a in range(12)]
group = []


def extend(p):
    k = len(p)
    if k == 12:
        group.append(tuple(p))
    for w in range(12):
        if k < 12 and w not in p and all(near[w][p[j]] == near[k][j] for j in range(k)):
            extend([*p, w])


extend([])
assert len(group) == 120
anti = [next(w for w in range(12) if w != v and not near[v][w] and not any(near[v][x] and near[w][x] for x in range(12)))
        for v in range(12)]
axes = [v for v in range(12) if v < anti[v]]
L0 = next(s for s in sectors if s["factor"] == "M-5" and s["charge"] == 0)
index = {tuple(map(tuple, m)): i for i, m in enumerate(L0["monomials"])}


def z_poly(const, linear, quad):
    """integer vector of const + sum linear[v] z_v + sum quad[v, w] z_v z_w"""
    out = [0] * len(index)
    out[index[()]] += const
    for v, c in linear.items():
        out[index[((v, 1, 0),)]] += c
    for (v, w), c in quad.items():
        out[index[((v, 2, 0),) if v == w else tuple(sorted(((v, 1, 0), (w, 1, 0))))]] += c
    return out


def times(*pairs):
    """sum of c * f * g for linear functions f, g given as dictionaries, key None for the constant"""
    const, lin, quad = 0, {}, {}
    for c, f, g in pairs:
        for v, x in f.items():
            for w, y in g.items():
                if v is None and w is None:
                    const += c * x * y
                elif v is None or w is None:
                    u = w if v is None else v
                    lin[u] = lin.get(u, 0) + c * x * y
                else:
                    quad[v, w] = quad.get((v, w), 0) + c * x * y
    return z_poly(const, lin, quad)


Y = lambda a: {None: 1, a: -1}
total = {None: 6, **{a: -1 for a in axes}}


def two(a, b, c, d):
    return times((1, {a: 1, b: -1}, {c: 1, d: -1}))


def three(a, b):
    return times((5, Y(a), Y(a)), (-5, Y(b), Y(b)), (-1, {a: -1, b: 1}, total))


a = axes
targets = [
    z_poly(0, {a[0]: 1, anti[a[0]]: -1}, {}), two(a[0], a[2], a[1], a[3]),
    two(a[0], a[3], a[1], a[2]), three(a[0], a[1]), times(*[(5, Y(x), Y(x)) for x in axes], (-1, total, total)),
]
images = []
for b, block in enumerate(L0["blocks"]):
    for f, form in enumerate(block["forms"]):
        seen = set()
        for g in group:
            row = {}
            for i, x, y in form:
                m = tuple(sorted((g[s], k, q) for s, k, q in L0["monomials"][i]))
                row[index[m]] = (x, y)
            key = frozenset(row.items())
            if key not in seen and frozenset((i, (-x, -y)) for i, (x, y) in row.items()) not in seen:
                seen.add(key)
                images.append((len(form), b, f, g, row))
images.sort(key=lambda t: t[0])                   # short forms first

# a basis of the span, chosen modulo SMALL, with the expression of each reduced row in the chosen images
pivots, chosen = {}, []
for im in images:
    row = {i: (x + y * RS) % SMALL for i, (x, y) in im[4].items()}
    for c in sorted(pivots):
        if row.get(c):
            f = row[c]
            for i, x in pivots[c].items():
                row[i] = (row.get(i, 0) - f * x) % SMALL
    row = {i: x for i, x in row.items() if x}
    if row:
        c = min(row)
        iv = pow(row[c], -1, SMALL)
        row = {i: x * iv % SMALL for i, x in row.items()}
        for other in pivots.values():
            if other.get(c):
                f = other[c]
                for i, x in row.items():
                    other[i] = (other.get(i, 0) - f * x) % SMALL
        pivots[c] = row
        chosen.append(im)
print("dimension of the span", len(chosen))


def solve(target, root, p, rows):
    """x with sum x_k rows_k = target modulo p"""
    n = len(rows)
    A = [[0] * (n + 1) for _ in range(len(index))]
    for k, im in enumerate(rows):
        for i, (x, y) in im[4].items():
            A[i][k] = (x + y * root) % p
    for i, x in enumerate(target):
        A[i][n] = x % p
    where, r = [], 0
    for c in range(n):
        k = next((k for k in range(r, len(A)) if A[k][c]), None)
        if k is None:
            continue
        A[r], A[k] = A[k], A[r]
        iv = pow(A[r][c], -1, p)
        nz = [j for j in range(c, n + 1) if A[r][j]]
        for j in nz:
            A[r][j] = A[r][j] * iv % p
        for k in range(len(A)):
            if k != r and A[k][c]:
                f = A[k][c]
                for j in nz:
                    A[k][j] = (A[k][j] - f * A[r][j]) % p
        where.append(c)
        r += 1
    if any(A[k][n] for k in range(r, len(A))):
        return None
    x = [0] * n
    for k, c in enumerate(where):
        x[c] = A[k][n]
    return x


def fraction(x):
    a0, a1, b0, b1 = P, x, 0, 1
    while a1 * a1 * 2 > P:
        q = a0 // a1
        a0, a1, b0, b1 = a1, a0 - q * a1, b1, b0 - q * b1
    return (a1, b1) if b1 > 0 else (-a1, -b1)


half, relations = pow(2, -1, P), []
covered = set()
for number, target in enumerate(targets):
    rows = chosen
    # drop images that are not needed, in random order (makes the combination short)
    x = solve(target, RS, SMALL, rows)
    assert x is not None, number
    best = [r for r, c in zip(rows, x) if c]
    for trial in range(12):
        some = images[:]
        r_.shuffle(some)
        some.sort(key=lambda t: t[0] > 40 + 20 * (trial % 4))
        x = solve(target, RS, SMALL, some[:600] + chosen)
        now = [r for r, c in zip(some[:600] + chosen, x) if c]
        if len(now) < len(best):
            best = now
    xp, xm = solve(target, R, P, best), solve(target, P - R, P, best)
    values = []
    for u, v in zip(xp, xm):
        values.append((fraction((u + v) * half % P), fraction((u - v) * half * pow(R, -1, P) % P)))
    den = math.lcm(*(d for pair in values for _, d in pair))
    terms = [[im[1], im[2], list(im[3]), p[0] * (den // p[1]), q[0] * (den // q[1])] for im, (p, q) in zip(best, values)]
    print("relation", number, "images", len(terms), "denominator", den, "largest", max(abs(z) for t in terms for z in t[3:]))
    relations.append({"denominator": den, "terms": terms})

record = {
    "edges": edges, "denominator": D, "sectors": sectors, "relations": relations,
    "upper_end": {"above": "510782/100000", "below": "510786/100000"}, "jump": "3850/10000",
}
text = json.dumps(record, separators=(",", ":")) + "\n"
open(sys.argv[2], "wb").write(gzip.compress(text.encode(), 9, mtime=0))
print("bytes", len(text))
