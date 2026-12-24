"""Independently re-check the recorded result for Sun's primitive-root cycle conjectures.

Run from the repo root:
    python3 problems/sun_primitive_root_cycles/verify.py            # result.json
    python3 problems/sun_primitive_root_cycles/verify.py PATH       # another record, e.g. a control

The record (result.json) names, for each family, a range and the exact list of instances in
that range that have NO cycle. This script rebuilds every field itself, and for every instance
in the range either finds a cycle with its own deterministic search and checks it (each vertex
used once, every adjacent value a primitive element), or, for a listed exception, proves by
exhaustive search that no cycle exists. It exits 0 only if the listed exceptions are exactly the
instances without a cycle. Families (see STATEMENT.md):
  F  Conj 3.10: vertices F_q^*, x ~ y iff x != y and a0 + x*y primitive, every a0 in F_q
  S  Conj 3.8 sums: vertices the nonzero squares mod p, x ~ y iff x + y primitive
  D  Conj 3.8 differences: arc x -> y iff x - y primitive (directed)
  H  Conj 3.7(ii) sums on 1..(p-1)//2
  K  Conj 3.7(ii) differences on 1..(p-1)//2 (directed)
Exact integer arithmetic only. Does not import search.py or anything else in this folder.
"""

from __future__ import annotations

import json
import random
import sys
from math import gcd
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
FAMILIES = ("F", "S", "D", "H", "K")


def prime_factors(m: int) -> list[int]:
    out, d = [], 2
    while d * d <= m:
        if m % d == 0:
            out.append(d)
            while m % d == 0:
                m //= d
        d += 1
    if m > 1:
        out.append(m)
    return out


def is_prime(m: int) -> bool:
    return m >= 2 and prime_factors(m) == [m]


def prime_power(m: int) -> tuple[int, int] | None:
    if m < 2:
        return None
    p = prime_factors(m)
    if len(p) != 1:
        return None
    k, t = 0, m
    while t > 1:
        t //= p[0]
        k += 1
    return p[0], k


def polymod(a: list[int], f: list[int], p: int) -> list[int]:
    """Remainder of a modulo the monic f, as a list of len(f) - 1 coefficients (low first)."""
    a, d = a[:], len(f) - 1
    for i in range(len(a) - 1, d - 1, -1):
        c = a[i] % p
        if c:
            for j in range(d + 1):
                a[i - d + j] = (a[i - d + j] - c * f[j]) % p
    out = [x % p for x in a[:d]]
    return out + [0] * (d - len(out))


class Field:
    """F_q with elements coded 0..q-1 (base-p digits = coefficients mod an irreducible f)."""

    def __init__(self, q: int) -> None:
        pk = prime_power(q)
        if pk is None:
            raise ValueError(f"{q} is not a prime power")
        self.q, (self.p, self.k) = q, pk
        if self.k > 1:
            self.f = self._irreducible()
        rs = prime_factors(q - 1)
        # a generator g, checked to have order exactly q - 1
        g = next(x for x in range(1, q) if all(self.power(x, (q - 1) // r) != 1 for r in rs))
        self.log = [-1] * q
        x = 1
        for j in range(q - 1):
            if self.log[x] != -1:
                raise AssertionError("generator order check failed")
            self.log[x] = j
            x = self.mul(x, g)
        if x != 1 or self.log.count(-1) != 1 or self.log[0] != -1:
            raise AssertionError("powers of g are not the q - 1 nonzero elements")
        self.prim = [x != 0 and gcd(self.log[x], q - 1) == 1 for x in range(q)]
        if self.k == 1:  # direct cross-check of primitivity in prime fields
            assert all(self.prim[x] == all(pow(x, (q - 1) // r, q) != 1 for r in rs) for x in range(1, q))

    def _digits(self, a: int) -> list[int]:
        return [(a // self.p**i) % self.p for i in range(self.k)]

    def _code(self, c: list[int]) -> int:
        return sum(ci * self.p**i for i, ci in enumerate(c))

    def _irreducible(self) -> list[int]:
        p, k = self.p, self.k
        for low in range(p**k):
            f = [(low // p**i) % p for i in range(k)] + [1]
            if f[0] == 0:
                continue
            if not any(polymod(f, [(t // p**i) % p for i in range(d)] + [1], p) == [0] * d
                       for d in range(1, k // 2 + 1) for t in range(p**d)):
                return f
        raise AssertionError("no irreducible polynomial")

    def add(self, a: int, b: int) -> int:
        if self.k == 1:
            return (a + b) % self.q
        return self._code([(x + y) % self.p for x, y in zip(self._digits(a), self._digits(b))])

    def mul(self, a: int, b: int) -> int:
        if self.k == 1:
            return a * b % self.q
        x, y = self._digits(a), self._digits(b)
        prod = [0] * (2 * self.k - 1)
        for i, xi in enumerate(x):
            for j, yj in enumerate(y):
                prod[i + j] = (prod[i + j] + xi * yj) % self.p
        return self._code(polymod(prod, self.f, self.p))

    def power(self, a: int, e: int) -> int:
        r = 1
        while e:
            if e & 1:
                r = self.mul(r, a)
            a = self.mul(a, a)
            e >>= 1
        return r


def instance(fam: str, fld: Field, a0: int = 0):
    """Vertices, arc test arc(i, j) (i -> j, i != j), and whether arcs are symmetric."""
    q, prim = fld.q, fld.prim
    if fam == "F":
        vs = list(range(1, q))
        if fld.k == 1:
            def arc(i: int, j: int) -> bool:
                return i != j and prim[(a0 + vs[i] * vs[j]) % q]
        else:
            def arc(i: int, j: int) -> bool:
                return i != j and prim[fld.add(a0, fld.mul(vs[i], vs[j]))]
    else:
        h = (q - 1) // 2
        vs = sorted({x * x % q for x in range(1, q)}) if fam in "SD" else list(range(1, h + 1))
        sign = 1 if fam in "SH" else -1

        def arc(i: int, j: int) -> bool:
            return i != j and prim[(vs[i] + sign * vs[j]) % q]
    return vs, arc, fam in "FSH"


def check_cycle(cyc: list[int], arc, n: int) -> bool:
    return sorted(cyc) == list(range(n)) and all(arc(cyc[i], cyc[(i + 1) % n]) for i in range(n))


def posa(n: int, arc, rng: random.Random, budget: int) -> list[int] | None:
    """Rotation-extension search for a Hamilton cycle in an undirected graph."""
    path = [rng.randrange(n)]
    rest = [v for v in range(n) if v != path[0]]
    for _ in range(budget):
        end = path[-1]
        if rest:
            st = rng.randrange(len(rest))
            k = next((t for t in range(len(rest)) if arc(end, rest[(st + t) % len(rest)])), None)
            if k is not None:
                k = (st + k) % len(rest)
                rest[k], rest[-1] = rest[-1], rest[k]
                path.append(rest.pop())
                continue
        elif arc(end, path[0]):
            return path
        m = len(path) - 2
        if m < 1:
            return None
        st = rng.randrange(m)
        piv = next(((st + t) % m for t in range(m) if arc(end, path[(st + t) % m])), None)
        if piv is None or rng.randrange(8) == 0:
            path.reverse()
            continue
        path[piv + 1:] = path[piv + 1:][::-1]
    return None


def insertion(n: int, arc, rng: random.Random, budget: int) -> list[int] | None:
    """Grow a directed cycle by inserting w between consecutive c -> d with c -> w -> d."""
    order = list(range(n))
    rng.shuffle(order)
    tri = next(((u, v, w) for u in order for v in order if arc(u, v)
                for w in order if arc(v, w) and arc(w, u)), None)
    if tri is None:
        return None
    cyc = list(tri)
    pending = [v for v in order if v not in tri]
    for _ in range(budget):
        if not pending:
            return cyc
        w = pending.pop()
        m = len(cyc)
        start = rng.randrange(m)
        hit = next(((start + s) % m for s in range(m)
                    if arc(cyc[(start + s) % m], w) and arc(w, cyc[(start + s + 1) % m])), None)
        if hit is not None:
            cyc.insert(hit + 1, w)
            continue
        swap = next(((start + s) % m for s in range(m)
                     if m > 3 and arc(cyc[(start + s) % m], w) and arc(w, cyc[(start + s + 2) % m])), None)
        if swap is not None:
            j = (swap + 1) % m
            pending.insert(0, cyc[j])
            cyc[j] = w
        else:
            pending.insert(0, w)
    return None


def exhaustive(n: int, arc) -> list[int] | None:
    """Exact search for a Hamilton cycle through vertex 0 (small n only)."""
    path = [0]

    def go(used: int) -> bool:
        u = path[-1]
        if len(path) == n:
            return arc(u, 0)
        for v in range(n):
            if not used >> v & 1 and arc(u, v):
                path.append(v)
                if go(used | 1 << v):
                    return True
                path.pop()
        return False

    return path if go(1) else None


def find_cycle(n: int, arc, sym: bool, seed: int) -> list[int] | None:
    if n <= 12:
        return exhaustive(n, arc)
    rng = random.Random(seed)
    for _ in range(20):
        cyc = posa(n, arc, rng, 40 * n + 500) if sym else insertion(n, arc, rng, 60 * n + 500)
        if cyc is not None:
            return cyc
    return exhaustive(n, arc) if n <= 30 else None


def check_family(fam: str, rec: dict) -> list[str]:
    lo, hi, listed = rec["lo"], rec["hi"], rec["no_cycle"]
    if not (type(lo) is int and type(hi) is int and lo <= hi):
        return [f"{fam}: bad range"]
    if fam == "F":
        if lo < 4:
            return ["F: range must start at q >= 4 (q - 1 >= 3 vertices)"]
        if not all(isinstance(x, list) and len(x) == 2 and all(type(t) is int for t in x) for x in listed):
            return ["F: no_cycle entries must be integer pairs [q, a0]"]
        listed_set = {tuple(x) for x in listed}
        cases = [(q, a0) for q in range(lo, hi + 1) if prime_power(q) for a0 in range(q)]
    else:
        if lo < 7:
            return [f"{fam}: range must start at p >= 7 ((p - 1)//2 >= 3 vertices)"]
        if not all(type(x) is int for x in listed):
            return [f"{fam}: no_cycle entries must be integers"]
        listed_set = {(x, 0) for x in listed}
        cases = [(p, 0) for p in range(lo, hi + 1) if is_prime(p)]
    if len(listed_set) != len(listed) or not listed_set <= set(cases):
        return [f"{fam}: no_cycle has duplicates or entries outside the range"]
    errors: list[str] = []
    fields: dict[int, Field] = {}
    for q, a0 in cases:
        if q not in fields:
            fields = {q: Field(q)}
        vs, arc, sym = instance(fam, fields[q], a0)
        n = len(vs)
        if (q, a0) in listed_set:
            if n > 12 or exhaustive(n, arc) is not None:
                errors.append(f"{fam}: listed exception {(q, a0)} has a cycle or is too large to decide")
            continue
        cyc = find_cycle(n, arc, sym, seed=q * 1000003 + a0)
        if cyc is None or not check_cycle(cyc, arc, n):
            errors.append(f"{fam}: no verified cycle for {(q, a0)} (not listed as an exception)")
    return errors


def check_counterexample(rec: dict) -> list[str]:
    """Human-checkable reason for (q, a0) = (11, 2): vertices 2 and 9 share the neighbourhood {3, 8}."""
    if (rec["q"], rec["a0"]) != (11, 2):
        return ["counterexample: expected (q, a0) = (11, 2)"]
    vs, arc, _ = instance("F", Field(11), 2)
    n = len(vs)
    nbhd = {vs[i]: {vs[j] for j in range(n) if arc(i, j)} for i in range(n)}
    if not nbhd[2] == nbhd[9] == {3, 8}:
        return ["counterexample: N(2) = N(9) = {3, 8} fails"]
    if exhaustive(n, arc) is not None:
        return ["counterexample: a cycle exists"]
    return []


def _no_reals(token: str) -> int:
    raise ValueError(f"non-integer number {token} in record")


def print_claims(rec: dict) -> None:
    """The checked record as CLAIM lines (claims.toml)."""
    cex, fams = rec["counterexample_conj_3_10"], rec["families"]
    print(f"CLAIM: the graph G({cex['q']}, {cex['a0']}) has no Hamilton cycle, so Sun's Conjecture 3.10 "
          f"fails at q = {cex['q']}, a0 = {cex['a0']}")
    pairs = ", ".join(f"({q}, {a})" for q, a in fams["F"]["no_cycle"])
    print(f"CLAIM: among prime powers q >= {fams['F']['lo']} and all a0 in F_q, G(q, a0) has no Hamilton "
          f"cycle exactly for (q, a0) in {pairs}, checked for every prime power q up to {fams['F']['hi']}")
    names = {"S": "Sun's Conjecture 3.8 (sums)", "D": "Sun's Conjecture 3.8 (differences)",
             "H": "Conjecture 3.7(ii) of Sun and Hou (sums)",
             "K": "Conjecture 3.7(ii) of Sun and Hou (differences)"}
    for fam, name in names.items():
        listed = ", ".join(str(p) for p in fams[fam]["no_cycle"])
        print(f"CLAIM: {name}: the primes p >= {fams[fam]['lo']} without a cycle are exactly {listed}, "
              f"checked for every prime up to {fams[fam]['hi']}")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rec = json.loads(path.read_text(), parse_float=_no_reals)
        fams = rec["families"]
        if set(fams) != set(FAMILIES):
            raise ValueError("families must be exactly F, S, D, H, K")
        errors = check_counterexample(rec["counterexample_conj_3_10"])
        for fam in FAMILIES:
            errors += check_family(fam, fams[fam])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"verify.py: malformed record {path}: {exc}", file=sys.stderr)
        return 1
    for e in errors:
        print("verify.py:", e, file=sys.stderr)
    if errors:
        return 1
    print(f"verify.py: OK {path.name}: " + "; ".join(
        f"{f} [{fams[f]['lo']},{fams[f]['hi']}] no_cycle={fams[f]['no_cycle']}" for f in FAMILIES))
    print_claims(rec)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
