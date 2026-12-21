"""Search for constant-weight codes invariant under a prescribed permutation group.

A(n, d, w) is the largest number of words of {0,1}^n of weight w with pairwise Hamming
distance >= d. This script builds generators of a permutation group G on {0..n-1} from a
short spec, then runs orbit_mwis.c: it splits the C(n, w) words into G-orbits, drops orbits
with an internal distance < d, and anneals for a maximum-weight independent set of the
orbit conflict graph (weight = orbit size). The union of the chosen orbits is a code.

Run from the repo root:
    python3 problems/constant_weight_codes/search.py N D W SPEC SECONDS SEED [OUT.json]

Group specs (a '+' joins pieces; points not moved by any piece are fixed, up to n):
    pgl:Q / psl:Q / pgaml:Q / psgaml:Q   PGL(2,Q), PSL(2,Q), with Frobenius, on Q+1 points
    agl:Q:M / agaml:Q:M                  x -> a x + b on GF(Q) (all b), a in the order-M subgroup
                                         (agaml adds the Frobenius x -> x^p)
    diag:P:M:K[:rot]                     x -> a x + b on K copies of Z_P (P prime) at once,
                                         a in the order-M subgroup; ':rot' also cycles copies
    cyc:L1,L2,...                        one permutation with cycles of lengths L1, L2, ...
    mob:Q:a,b,c,d[,f]                    x -> ((a x + b)/(c x + d))^(p^f) on PG(1,Q), field
                                         elements as in GF below (point Q is infinity)
    shift:S:<spec>                       the same group on points S, S+1, ...

Writes {"codes": [{"n", "d", "w", "claim", "group", "words": [bitmask, ...]}]} (bit i of a
bitmask is coordinate i) when OUT.json is given.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


# ---------------------------------------------------------------- finite fields
def _factor_prime_power(q: int) -> tuple[int, int]:
    for p in range(2, q + 1):
        if q % p == 0:
            k, r = 0, q
            while r % p == 0:
                r //= p
                k += 1
            if r != 1:
                raise ValueError(f"{q} is not a prime power")
            return p, k
    raise ValueError(q)


class GF:
    """GF(p^k); elements are 0..q-1 read as base-p digit vectors (polynomials in t)."""

    def __init__(self, q: int) -> None:
        self.q = q
        self.p, self.k = _factor_prime_power(q)
        p, k = self.p, self.k
        self.add = [[self._num([(x + y) % p for x, y in zip(self._digits(a), self._digits(b))])
                     for b in range(q)] for a in range(q)]
        if k == 1:
            self.mul = [[a * b % p for b in range(q)] for a in range(q)]
        else:
            self.poly = self._find_irreducible()
            self.mul = [[self._num(self._pmul(self._digits(a), self._digits(b), self.poly))
                         for b in range(q)] for a in range(q)]
        self.neg = [next(b for b in range(q) if self.add[a][b] == 0) for a in range(q)]
        self.inv = [0] + [next(b for b in range(1, q) if self.mul[a][b] == 1) for a in range(1, q)]
        self.prim = 1 if q == 2 else next(g for g in range(2, q) if self._order(g) == q - 1)

    def _digits(self, a: int) -> list[int]:
        return [(a // self.p**i) % self.p for i in range(self.k)]

    def _num(self, v: list[int]) -> int:
        return sum(c * self.p**i for i, c in enumerate(v))

    def _pmul(self, a: list[int], b: list[int], mod: list[int]) -> list[int]:
        p, k = self.p, self.k
        prod = [0] * (2 * k - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                prod[i + j] = (prod[i + j] + x * y) % p
        for i in range(len(prod) - 1, k - 1, -1):  # reduce modulo the monic t^k + sum mod[j] t^j
            c = prod[i]
            if c:
                prod[i] = 0
                for j in range(k):
                    prod[i - k + j] = (prod[i - k + j] - c * mod[j]) % p
        return prod[:k]

    def _find_irreducible(self) -> list[int]:
        p, k, q = self.p, self.k, self.q
        for code in range(q):
            mod = [(code // p**i) % p for i in range(k)]
            if mod[0] == 0:
                continue
            if all(any(self._pmul(self._digits(a), self._digits(b), mod))
                   for a in range(1, q) for b in range(1, q)):
                return mod
        raise ValueError("no irreducible polynomial")

    def _order(self, g: int) -> int:
        x, r = g, 1
        while x != 1:
            x = self.mul[x][g]
            r += 1
        return r

    def power(self, a: int, e: int) -> int:
        r = 1
        for _ in range(e):
            r = self.mul[r][a]
        return r


# ---------------------------------------------------------------- groups
def _mobius(F: GF, a: int, b: int, c: int, dd: int) -> list[int]:
    """x -> (a x + b) / (c x + d) on PG(1,q); point q is infinity."""
    q = F.q
    out = []
    for x in range(q + 1):
        if x == q:
            num, den = a, c
        else:
            num = F.add[F.mul[a][x]][b]
            den = F.add[F.mul[c][x]][dd]
        out.append(q if den == 0 else F.mul[num][F.inv[den]])
    return out


def group_gens(spec: str) -> list[list[int]]:
    """Generators as image lists on 0..m-1, m being the number of points the spec uses."""
    shift = 0
    if spec.startswith("shift:"):
        _, s, spec = spec.split(":", 2)
        shift = int(s)
    parts = spec.split(":")
    kind = parts[0]
    if kind in ("pgl", "psl", "pgaml", "psgaml"):
        F = GF(int(parts[1]))
        q = F.q
        a = F.prim if kind in ("pgl", "pgaml") else F.mul[F.prim][F.prim]
        gens = [_mobius(F, 1, 1, 0, 1), _mobius(F, a, 0, 0, 1), _mobius(F, 0, F.neg[1], 1, 0)]
        if kind in ("pgaml", "psgaml") and F.k > 1:
            gens.append([F.power(x, F.p) if x else 0 for x in range(q)] + [q])
    elif kind in ("agl", "agaml"):
        F = GF(int(parts[1]))
        q, M = F.q, int(parts[2])
        if (q - 1) % M:
            raise ValueError("M must divide q-1")
        a = F.power(F.prim, (q - 1) // M)
        gens = [[F.add[x][F.p**i] for x in range(q)] for i in range(F.k)]  # all translations
        gens.append([F.mul[a][x] for x in range(q)])
        if kind == "agaml" and F.k > 1:
            gens.append([F.power(x, F.p) if x else 0 for x in range(q)])
    elif kind == "diag":
        P, M, K = int(parts[1]), int(parts[2]), int(parts[3])
        F = GF(P)
        a = F.power(F.prim, (P - 1) // M)
        gens = [[(x % P + 1) % P + (x // P) * P for x in range(P * K)],
                [a * (x % P) % P + (x // P) * P for x in range(P * K)]]
        if len(parts) > 4 and parts[4] == "rot":
            gens.append([(x % P) + ((x // P + 1) % K) * P for x in range(P * K)])
    elif kind == "mob":
        F = GF(int(parts[1]))
        vals = [int(t) for t in parts[2].split(",")]
        a, b, c, dd = vals[:4]
        if F.add[F.mul[a][dd]][F.neg[F.mul[b][c]]] == 0:
            raise ValueError("singular matrix")
        g = _mobius(F, a, b, c, dd)
        f = vals[4] if len(vals) > 4 else 0
        for _ in range(f):
            g = [y if y == F.q else (F.power(y, F.p) if y else 0) for y in g]
        gens = [g]
    elif kind == "cyc":
        lens = [int(t) for t in parts[1].split(",")]
        perm: list[int] = []
        s = 0
        for L in lens:
            perm += [s + (i + 1) % L for i in range(L)]
            s += L
        gens = [perm]
    else:
        raise ValueError(f"unknown group spec {spec!r}")
    return [list(range(shift)) + [shift + y for y in g] for g in gens]


def padded_gens(spec: str, n: int) -> list[list[int]]:
    out = []
    for piece in spec.split("+"):
        for g in group_gens(piece):
            if len(g) > n:
                raise ValueError(f"group spec {spec!r} needs {len(g)} points, n = {n}")
            full = g + list(range(len(g), n))
            if sorted(full) != list(range(n)):
                raise ValueError("generator is not a permutation")
            out.append(full)
    return out


# ---------------------------------------------------------------- driver
def build(outdir: Path) -> Path:
    exe = outdir / "orbit_mwis"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "orbit_mwis.c"), "-lm"], check=True)
    return exe


def search(n: int, d: int, w: int, spec: str, seconds: float, seed: int, exe: Path | None = None,
           log: bool = False) -> list[int]:
    """Return the best code found (sorted bitmasks), or [] if the run failed."""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        exe = exe or build(t)
        gens = padded_gens(spec, n)
        (t / "gens.txt").write_text(f"{len(gens)}\n" + "\n".join(" ".join(map(str, g)) for g in gens) + "\n")
        res = subprocess.run([str(exe), str(n), str(d), str(w), str(t / "gens.txt"), str(seconds), str(seed),
                              str(t / "code.txt")], capture_output=True, text=True)
        if log:
            lines = res.stdout.splitlines()
            print("\n".join(lines[:2] + lines[-2:]), flush=True)
        if res.returncode != 0:
            return []
        vals = (t / "code.txt").read_text().split()
        return sorted(int(v) for v in vals[4:])


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    n, d, w = (int(a) for a in args[:3])
    spec, seconds, seed = args[3], float(args[4]), int(args[5])
    code = search(n, d, w, spec, seconds, seed, log=True)
    print(f"A({n},{d},{w}) >= {len(code)} with group {spec}")
    if len(args) > 6 and code:
        entry = {"n": n, "d": d, "w": w, "claim": f"A({n},{d},{w}) >= {len(code)}", "group": spec, "words": code}
        Path(args[6]).write_text('{"codes": [\n' + json.dumps(entry) + "\n]}\n")
    return 0 if code else 1


if __name__ == "__main__":
    raise SystemExit(main())
