"""Find small LPS Ramanujan graphs X^{p,q} that are 5-chromatic with girth >= g, and check them fully.

    uv run python problems/girth_five_chromatic/search.py scan 6      # smallest order for girth >= 6
    uv run python problems/girth_five_chromatic/search.py full 41 113 # full BFS: order, connectivity, exact girth

The Hoffman bound with the LPS eigenvalue bound gives chi(X^{p,q}) >= 1 + (p+1)/(2 sqrt p), which
exceeds 4 exactly when p >= 37. `scan` tries primes p = 1 mod 4 with 37 <= p <= pmax and, for each,
the primes q = 1 mod 4 with (p/q) = 1 in increasing order until the girth reaches g; it prints the
smallest order |PSL(2,q)| = q(q^2-1)/2 found. `full` runs a BFS over the whole Cayley graph from
the identity (vertex-transitive, so the minimum over non-tree edges of d(u)+d(w)+1 is the girth).
"""

from __future__ import annotations

import sys
import time


def is_prime(n: int) -> bool:
    return n > 1 and all(n % k for k in range(2, int(n**0.5) + 1))


def gens_encoded(p: int, q: int):
    i = next(x for x in range(q) if (x * x + 1) % q == 0)
    ev = [x for x in range(-p, p + 1) if x % 2 == 0]
    sols = [(a, b, c, d) for a in range(1, p + 1, 2) for b in ev for c in ev for d in ev
            if a * a + b * b + c * c + d * d == p]
    assert len(sols) == p + 1
    return [((a + b * i) % q, (c + d * i) % q, (-c + d * i) % q, (a - b * i) % q) for a, b, c, d in sols]


class Group:
    def __init__(self, q: int):
        self.q = q

    def enc(self, m):
        q = self.q
        x = next(t for t in m if t)
        inv = pow(x, q - 2, q)
        a, b, c, d = ((t * inv) % q for t in m)
        return ((a * q + b) * q + c) * q + d

    def mul(self, x: int, y):
        q = self.q
        d = x % q; x //= q
        c = x % q; x //= q
        b = x % q; a = x // q
        e, f, g, h = y
        return self.enc(((a * e + b * g) % q, (a * f + b * h) % q, (c * e + d * g) % q, (c * f + d * h) % q))


def bfs(p: int, q: int, max_depth: int | None = None, stop_below: int | None = None, verbose: bool = False):
    """Return (vertices reached, girth found among explored edges)."""
    G = Group(q)
    gens = gens_encoded(p, q)
    ident = G.enc((1, 0, 0, 1))
    dist = {ident: 0}
    par = {ident: -1}
    fr = [ident]
    girth = None
    depth = 0
    t = time.time()
    while fr and (max_depth is None or depth < max_depth):
        nf = []
        for x in fr:
            dx = dist[x]
            for s in gens:
                y = G.mul(x, s)
                dy = dist.get(y)
                if dy is None:
                    dist[y] = dx + 1
                    par[y] = x
                    nf.append(y)
                elif y != par[x] and x != par.get(y):
                    L = dx + dy + 1
                    if girth is None or L < girth:
                        girth = L
        fr = nf
        depth += 1
        if verbose:
            print(f"  depth {depth}: {len(dist)} vertices, girth so far {girth}, {time.time() - t:.0f}s", flush=True)
        if stop_below is not None and girth is not None and girth < stop_below:
            break
    return len(dist), girth


def scan(g: int, pmax: int = 150, qmax: int = 700) -> None:
    best = None
    for p in range(37, pmax + 1, 4):
        if not is_prime(p):
            continue
        for q in range(5, qmax + 1, 4):
            if not is_prime(q) or q == p or pow(p, (q - 1) // 2, q) != 1 or q * q <= 4 * p:
                continue
            # explore deep enough to see every cycle of length < g through the identity
            _, gi = bfs(p, q, max_depth=(g - 2) // 2 + 1, stop_below=g)
            if gi is None or gi >= g:
                order = q * (q * q - 1) // 2
                hoff = 1 + (p + 1) / (2 * p**0.5)
                print(f"p={p} q={q} order={order} degree={p + 1} girth>={g} Hoffman>={hoff:.3f}", flush=True)
                if best is None or order < best[0]:
                    best = (order, p, q)
                break
    print("smallest:", best)


def full(p: int, q: int) -> None:
    n, gi = bfs(p, q, verbose=True)
    expected = q * (q * q - 1) // 2
    print(f"p={p} q={q} vertices={n} (|PSL(2,q)| = {expected}, connected={'yes' if n == expected else 'no'}) girth={gi}")


if __name__ == "__main__":
    if sys.argv[1] == "scan":
        scan(int(sys.argv[2]), *(int(a) for a in sys.argv[3:]))
    else:
        full(int(sys.argv[2]), int(sys.argv[3]))
