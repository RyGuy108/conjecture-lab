"""Independently re-check the claimed result: Small hypergraph Ramsey numbers: new lower bounds.

Run from the repo root:
    uv run python problems/hypergraph_ramsey_lower/verify.py            # the recorded result
    uv run python problems/hypergraph_ramsey_lower/verify.py PATH       # another input, e.g. a control

Exit 0 only if the input re-verifies the claim. `conjecture-lab check` also runs this on
every file in controls/verify/good/ (must exit 0) and controls/verify/bad/ (must not).
Does not import search.py or any other code in this folder. Exact integer arithmetic only.

Input: a JSON record, or {"colourings": [record, ...]} (every record must pass). Two kinds.

Triples (k = 3), checked exhaustively with no symmetry assumption:

    {"k": 3, "s": S, "t": T, "points": N, "colour0_triples": [[a, b, c], ...]}

Points 0..N-1; the listed triples (a < b < c) have colour 0, all other triples colour 1.
The check searches every S-subset for one with all triples of colour 0 and every T-subset
for one with all triples of colour 1 (exact clique search on bitmasks: a point joins the
current set only if every triple it forms with two chosen points has the colour). None
found shows R(S,T;3) >= N + 1.

Projective line (k = 4):

    {"k": 4, "s": S, "t": T, "q": q, "p": p, "e": e, "poly": [c_0, ..., c_{e-1}],
     "points": q + 1, "colour0_cross_ratios": [lambda, ...]}

The points are PG(1,q) = F_q u {inf}, with inf written as the integer q. For e = 1, F_q is
the integers mod p and poly is []. For e > 1, the integer i in [0, q) stands for the
polynomial sum d_j x^j whose coefficients d_j are the base-p digits of i (d_0 lowest), and
arithmetic is modulo p and modulo x^e + c_{e-1} x^(e-1) + ... + c_0, which must be
irreducible over F_p (checked here by trial division). The 4-subset {a,b,c,d} gets colour 0
iff its cross-ratio (a-c)(b-d) / ((a-d)(b-c)) (factors containing inf are dropped) lies in
the listed set Z, else colour 1. The check requires Z to be closed under lambda -> 1/lambda
and lambda -> 1 - lambda, so the colour does not depend on the order in which the four
points are listed (the 24 orders give exactly the six values l, 1/l, 1-l, 1/(1-l),
l/(l-1), (l-1)/l, a standard fact) and, since the cross-ratio is invariant under PGL(2,q),
the colouring is PGL(2,q)-invariant.

Check: no S points whose 4-subsets all have colour 0 and no T points whose 4-subsets all
have colour 1. That shows R(S,T;4) >= q + 2. When C(q+1, max(S,T)) <= BRUTE_LIMIT every
S-subset and T-subset of the q + 1 points is checked directly. Otherwise only the m-subsets
that contain inf, 0 and 1 are checked: PGL(2,q) is 3-transitive on PG(1,q) and preserves
colours, so any monochromatic m-subset (m >= 3) is mapped to a monochromatic m-subset
containing inf, 0, 1. (The good controls with small q are checked both ways.)
"""

from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
BRUTE_LIMIT = 300_000


class Fq:
    def __init__(self, p: int, e: int, poly: list[int]):
        self.p, self.e, self.q = p, e, p**e
        self.poly = poly
        self.inv_cache: dict[int, int] = {}

    def digits(self, a: int) -> list[int]:
        return [(a // self.p**j) % self.p for j in range(self.e)]

    def from_digits(self, d: list[int]) -> int:
        return sum((d[j] % self.p) * self.p**j for j in range(self.e))

    def sub(self, a: int, b: int) -> int:
        if self.e == 1:
            return (a - b) % self.p
        da, db = self.digits(a), self.digits(b)
        return self.from_digits([da[j] - db[j] for j in range(self.e)])

    def mul(self, a: int, b: int) -> int:
        p, e = self.p, self.e
        if e == 1:
            return a * b % p
        da, db = self.digits(a), self.digits(b)
        prod = [0] * (2 * e - 1)
        for i in range(e):
            if da[i]:
                for j in range(e):
                    prod[i + j] += da[i] * db[j]
        for k in range(2 * e - 2, e - 1, -1):
            c = prod[k] % p
            if c:
                for j in range(e):
                    prod[k - e + j] -= c * self.poly[j]
        return self.from_digits(prod[:e])

    def inv(self, a: int) -> int:
        if a == 0:
            raise ZeroDivisionError("inverse of 0")
        r = self.inv_cache.get(a)
        if r is None:
            r, base, k = 1, a, self.q - 2
            while k:
                if k & 1:
                    r = self.mul(r, base)
                base = self.mul(base, base)
                k >>= 1
            if self.mul(r, a) != 1:
                raise ValueError("not a field")
            self.inv_cache[a] = r
        return r


def is_prime(n: int) -> bool:
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))


def poly_mod_is_zero(num: list[int], den: list[int], p: int) -> bool:
    """Is the polynomial num (coefficients low to high) divisible by monic den, mod p?"""
    r = [c % p for c in num]
    dd = len(den) - 1
    for k in range(len(r) - 1, dd - 1, -1):
        c = r[k]
        if c:
            for j in range(dd + 1):
                r[k - dd + j] = (r[k - dd + j] - c * den[j]) % p
    return not any(r)


def irreducible(p: int, poly: list[int]) -> bool:
    e = len(poly)
    full = list(poly) + [1]
    for d in range(1, e // 2 + 1):
        for low in itertools.product(range(p), repeat=d):
            if poly_mod_is_zero(full, list(low) + [1], p):
                return False
    return True


def plain_int(x: object) -> bool:
    return type(x) is int


def check3(rec: dict) -> list[str]:
    keys = {"k", "s", "t", "points", "colour0_triples"}
    if set(rec) != keys:
        return [f"keys {sorted(rec)} != {sorted(keys)}"]
    s, t, N, tri = rec["s"], rec["t"], rec["points"], rec["colour0_triples"]
    if not all(plain_int(v) for v in (s, t, N)) or not isinstance(tri, list):
        return ["s, t, points must be integers and colour0_triples a list"]
    if not (3 <= s <= N and 3 <= t <= N):
        return ["need 3 <= s, t <= points"]
    mask = [[0] * N for _ in range(N)]  # mask[i][j]: bit k set iff {i,j,k} has colour 0
    seen = set()
    for T3 in tri:
        if not (isinstance(T3, list) and len(T3) == 3 and all(plain_int(v) for v in T3)):
            return [f"bad triple {T3!r}"]
        a, b, c = T3
        if not (0 <= a < b < c < N) or (a, b, c) in seen:
            return [f"triple {T3} out of range, unsorted or repeated"]
        seen.add((a, b, c))
        for x, y, z in ((a, b, c), (a, c, b), (b, c, a)):
            mask[x][y] |= 1 << z
            mask[y][x] |= 1 << z
    full = (1 << N) - 1
    for m, colour in ((s, 0), (t, 1)):
        M = mask if colour == 0 else [[full & ~mask[i][j] & ~(1 << i) & ~(1 << j)
                                       for j in range(N)] for i in range(N)]

        def grow(chosen: list[int], cand: int) -> list[int] | None:
            # cand: points below every chosen point that form a triple of this colour with
            # every pair of chosen points
            if len(chosen) == m:
                return chosen
            if bin(cand).count("1") < m - len(chosen):
                return None
            while cand:
                v = cand.bit_length() - 1
                cand &= ~(1 << v)
                nxt = cand
                for x in chosen:
                    nxt &= M[x][v]
                found = grow(chosen + [v], nxt)
                if found is not None:
                    return found
            return None

        for a in range(N):
            for b in range(a):
                cand = M[a][b] & ((1 << b) - 1)
                found = grow([a, b], cand)
                if found is not None:
                    return [f"colour {colour} on all triples of {sorted(found)}"]
    return []


def check(rec: object, force_reduced: bool = False) -> list[str]:
    errs: list[str] = []
    if not isinstance(rec, dict):
        return ["record is not an object"]
    if rec.get("k") == 3:
        return check3(rec)
    keys = {"k", "s", "t", "q", "p", "e", "poly", "points", "colour0_cross_ratios"}
    if set(rec) != keys:
        return [f"keys {sorted(rec)} != {sorted(keys)}"]
    k, s, t, q, p, e, poly = (rec[x] for x in ("k", "s", "t", "q", "p", "e", "poly"))
    Z = rec["colour0_cross_ratios"]
    if not all(plain_int(v) for v in (k, s, t, q, p, e, rec["points"])):
        return ["k, s, t, q, p, e, points must be integers"]
    if not isinstance(poly, list) or not isinstance(Z, list):
        return ["poly and colour0_cross_ratios must be lists"]
    if not all(plain_int(v) for v in poly + Z):
        return ["non-integer entry"]
    if k != 4 or not (4 <= s <= 6 and 4 <= t <= 6):
        return ["only k = 4 and 4 <= s, t <= 6 are supported"]
    if not is_prime(p) or e < 1 or q != p**e or rec["points"] != q + 1 or q < 4:
        return ["bad field parameters"]
    if e == 1 and poly != []:
        return ["poly must be [] for a prime field"]
    if e > 1 and (len(poly) != e or not all(0 <= c < p for c in poly) or not irreducible(p, poly)):
        return ["reduction polynomial missing, out of range or reducible"]
    F = Fq(p, e, poly)
    Zs = set(Z)
    if len(Zs) != len(Z) or not all(2 <= v < q for v in Z):
        return ["colour0 cross-ratios repeat or are not in F_q minus {0, 1}"]
    for v in Z:
        if F.inv(v) not in Zs or F.sub(1, v) not in Zs:
            return [f"colour0 set not closed under 1/l and 1-l at {v}"]
    INF = q

    def colour(a: int, b: int, c: int, d: int) -> int:
        num, den = 1, 1
        for x, y, into_num in ((a, c, True), (b, d, True), (a, d, False), (b, c, False)):
            if x == INF or y == INF:
                continue
            f = F.sub(x, y)
            if into_num:
                num = F.mul(num, f)
            else:
                den = F.mul(den, f)
        lam = F.mul(num, F.inv(den))
        return 0 if lam in Zs else 1

    pts = list(range(q + 1))
    m_max = max(s, t)
    if not force_reduced and math.comb(q + 1, m_max) <= BRUTE_LIMIT:
        col4 = {A: colour(*A) for A in itertools.combinations(pts, 4)}
        for m, c in ((s, 0), (t, 1)):
            for M in itertools.combinations(pts, m):
                if all(col4[A] == c for A in itertools.combinations(M, 4)):
                    errs.append(f"colour {c} on all 4-subsets of {list(M)}")
                    return errs
        return errs

    # reduced check: m-subsets {inf, 0, 1} u T, built point by point
    for m, c in ((s, 0), (t, 1)):
        cand = [x for x in range(2, q) if colour(INF, 0, 1, x) == c]

        def extend(cur: list[int], start: int) -> list[int] | None:
            if len(cur) == m:
                return cur
            for i in range(start, len(cand)):
                v = cand[i]
                if all(colour(*trip, v) == c for trip in itertools.combinations(cur, 3)):
                    found = extend(cur + [v], i + 1)
                    if found is not None:
                        return found
            return None

        # the first added point is checked with the triple (inf, 0, 1) via cand already
        for i, x in enumerate(cand):
            found = extend([INF, 0, 1, x], i + 1)
            if found is not None:
                errs.append(f"colour {c} on all 4-subsets of {found}")
                return errs
    return errs


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        print(f"verify.py: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    recs = data["colourings"] if isinstance(data, dict) and "colourings" in data else [data]
    if not isinstance(recs, list) or not recs:
        print("verify.py: no records", file=sys.stderr)
        return 1
    ok = True
    for rec in recs:
        errs = check(rec)
        if not isinstance(rec, dict):
            name = "record"
        elif rec.get("k") == 3:
            name = f"R({rec.get('s')},{rec.get('t')};3) on {rec.get('points')} points"
        else:
            name = f"R({rec.get('s')},{rec.get('t')};4) on PG(1,{rec.get('q')})"
        if errs:
            ok = False
            print(f"verify.py: FAIL {name}: {errs[0]}", file=sys.stderr)
        else:
            print(f"verify.py: OK {name}: no colour-0 K_{rec['s']}, no colour-1 K_{rec['t']}"
                  f" => R({rec['s']},{rec['t']};{rec['k']}) >= {rec['points'] + 1}")
    if ok:
        for rec in recs:
            print(f"CLAIM: R({rec['s']},{rec['t']};{rec['k']}) >= {rec['points'] + 1}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
