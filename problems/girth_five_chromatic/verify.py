"""Independently re-check the claimed result: explicit 5-chromatic graphs of girth >= 6 and >= 7.

Run from the repo root:
    uv run python problems/girth_five_chromatic/verify.py            # the recorded result
    uv run python problems/girth_five_chromatic/verify.py PATH       # another input, e.g. a control

Each witness is the LPS Ramanujan graph X^{p,q} (Lubotzky, Phillips, Sarnak, Combinatorica 8
(1988)): the Cayley graph of PSL(2,q) with the p+1 generators coming from the integer solutions
of a0^2+a1^2+a2^2+a3^2 = p with a0 > 0 odd and a1, a2, a3 even. This script rebuilds the
generators from scratch and checks, in exact integer arithmetic:

1. p and q are distinct primes, both 1 mod 4, q^2 > 4p, and p is a square mod q (Legendre
   symbol 1). Under these hypotheses LPS prove X^{p,q} is a (p+1)-regular, non-bipartite
   Cayley graph of PSL(2,q) whose eigenvalues other than p+1 all lie in [-2 sqrt(p), 2 sqrt(p)].
2. The recorded order is |PSL(2,q)| = q(q^2-1)/2 and the recorded degree is p+1.
3. The p+1 generators are distinct, not the identity, and closed under inverses, so the Cayley
   graph is simple and (p+1)-regular.
4. Girth >= g: a BFS from the identity, expanding every vertex at depth <= (g-2)//2, finds no
   non-tree edge closing a cycle of length < g. Cayley graphs are vertex-transitive, so this
   bounds the girth of the whole graph.
5. (p+1)^2 > 36p. With the LPS eigenvalue bound and Hoffman's bound
   chi >= 1 - lambda_max/lambda_min >= 1 + (p+1)/(2 sqrt(p)), this is exactly chi > 4.

Items 1-4 are checked here; the chromatic bound itself rests on the two cited theorems.
Input: JSON {"witnesses": [{"g", "k", "p", "q", "order", "degree"}, ...]}, all integers, k = 5.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = ("g", "k", "p", "q", "order", "degree")


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def generators(p: int, q: int) -> list[tuple[int, int, int, int]]:
    """The p+1 LPS matrices mod q, entries (a, b, c, d) of [[a, b], [c, d]]."""
    i = next(x for x in range(q) if (x * x + 1) % q == 0)
    evens = range(-p + p % 2, p + 1, 2)
    sols = [(a0, a1, a2, a3) for a0 in range(1, p + 1, 2) for a1 in evens for a2 in evens
            for a3 in evens if a0 * a0 + a1 * a1 + a2 * a2 + a3 * a3 == p]
    if len(sols) != p + 1:
        raise ValueError(f"expected p+1 = {p + 1} solutions, found {len(sols)}")
    return [((a0 + a1 * i) % q, (a2 + a3 * i) % q, (-a2 + a3 * i) % q, (a0 - a1 * i) % q)
            for a0, a1, a2, a3 in sols]


def normal(m: tuple[int, int, int, int], q: int) -> tuple[int, int, int, int]:
    """Projective normal form: scale so the first nonzero entry is 1."""
    x = next(t for t in m if t % q)
    inv = pow(x, q - 2, q)
    return tuple((t * inv) % q for t in m)  # type: ignore[return-value]


def times(x: tuple[int, int, int, int], y: tuple[int, int, int, int], q: int):
    a, b, c, d = x
    e, f, g, h = y
    return normal(((a * e + b * g) % q, (a * f + b * h) % q, (c * e + d * g) % q, (c * f + d * h) % q), q)


def shortest_cycle_below(p: int, q: int, g: int) -> int | None:
    """Length of some cycle through the identity of length < g, or None if there is none."""
    gens = [normal(m, q) for m in generators(p, q)]
    ident = normal((1, 0, 0, 1), q)
    if len(set(gens)) != p + 1 or ident in gens:
        raise ValueError("generators are not p+1 distinct non-identity elements")
    for s in gens:
        if not any(times(s, t, q) == ident for t in gens):
            raise ValueError("generator set is not closed under inverses")
    depth = {ident: 0}
    parent = {ident: None}
    layer = [ident]
    best = None
    for level in range((g - 2) // 2 + 1):
        nxt = []
        for x in layer:
            for s in gens:
                y = times(x, s, q)
                if y not in depth:
                    depth[y] = level + 1
                    parent[y] = x
                    nxt.append(y)
                elif y != parent[x] and parent[y] != x:
                    length = depth[x] + depth[y] + 1
                    if length < g and (best is None or length < best):
                        best = length
        layer = nxt
    return best


def check_witness(w: dict) -> list[str]:
    errs = []
    if set(w) != set(KEYS) or any(type(w[k]) is not int for k in KEYS):
        return [f"witness must have exactly the integer keys {KEYS}: {w}"]
    g, k, p, q = w["g"], w["k"], w["p"], w["q"]
    if k != 5 or g < 3:
        errs.append("only k = 5 and g >= 3 are handled")
    if not (is_prime(p) and is_prime(q) and p != q and p % 4 == 1 and q % 4 == 1):
        errs.append("p, q must be distinct primes = 1 mod 4")
        return errs
    if q * q <= 4 * p:
        errs.append("need q > 2 sqrt(p)")
    if pow(p, (q - 1) // 2, q) != 1:
        errs.append("(p/q) != 1: the LPS graph is bipartite on PGL(2,q)")
    if w["order"] != q * (q * q - 1) // 2:
        errs.append(f"order must be |PSL(2,q)| = {q * (q * q - 1) // 2}")
    if w["degree"] != p + 1:
        errs.append("degree must be p+1")
    if (p + 1) ** 2 <= 36 * p:
        errs.append("(p+1)^2 <= 36p: the Hoffman bound does not give chi >= 5")
    if errs:
        return errs
    c = shortest_cycle_below(p, q, g)
    if c is not None:
        errs.append(f"found a cycle of length {c} < {g} through the identity")
    return errs


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text(), parse_float=lambda s: (_ for _ in ()).throw(ValueError("float")))
        ws = data["witnesses"]
        assert isinstance(ws, list) and ws
    except Exception as e:  # noqa: BLE001
        print(f"FAIL {path}: unreadable record ({e!r})")
        return 1
    ok = True
    for w in ws:
        errs = check_witness(w) if isinstance(w, dict) else ["witness is not an object"]
        if errs:
            ok = False
            print(f"FAIL {w}: " + "; ".join(errs))
        else:
            print(f"OK   n_{w['g']}(5) <= {w['order']}: X^({w['p']},{w['q']}) has girth >= {w['g']}, "
                  f"degree {w['degree']}, and (p+1)^2 = {(w['p'] + 1) ** 2} > 36p = {36 * w['p']}")
    if ok:
        for w in ws:
            print(f"CLAIM: n_{w['g']}({w['k']}) <= {w['order']}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
