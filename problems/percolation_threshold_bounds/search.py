"""Substitution-method search: rigorous upper bounds for the square-lattice site threshold.

Run with the prepared tools venv (needs numpy and networkx), from the repo root:
    python problems/percolation_threshold_bounds/search.py calibrate     # 2x2 test
    python problems/percolation_threshold_bounds/search.py chain [L p0 p1 p2 [out]]  # LG -> H -> S
    python problems/percolation_threshold_bounds/search.py stage G Gp L zx zy p q1,q2,...

Method (Wierman 1995; the 4x4 two-stage chain of hexagon:2611.00065v1). All lattices have
vertex set Z^2 and the nearest-neighbour edges; a face [i,i+1]x[j,j+1] may also carry both
diagonals:
    S  : no diagonals (the square lattice),
    H  : diagonals in faces with i and j both odd,
    LG : diagonals in faces with i = j (mod 2)  (the line graph of Z^2, p_c = 1/2).
Tiles are z + {0..L-1}^2 + L Z^2 (L even). A ghost of a tile is a pair (v, e) with v in the
tile and e a lattice edge from v to another tile. The tile's ghost partition puts two ghosts
in one block iff their vertices are open and joined by an open path inside the tile; a ghost
at a closed vertex is a singleton. Join ghosts across every crossing edge: G has an infinite
open cluster iff this ghost graph has an infinite component (singletons are dead ends).
If, tile by tile, the law of the partition of G at p is dominated (refinement order, coarser
= larger) by that of G' at p', then G percolating at p implies G' percolating at p'.

Domination is checked by an exact integer max-flow on D4-orbits; the flow is written out as a
certificate that verify.py re-checks element by element with its own enumeration.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent

DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (-1, -1), (1, -1)]


def has_diag(lattice: str, i: int, j: int) -> bool:
    if lattice == "S":
        return False
    if lattice == "H":
        return i % 2 == 1 and j % 2 == 1
    if lattice == "LG":
        return (i - j) % 2 == 0
    raise ValueError(lattice)


def neighbours(lattice: str, x: int, y: int) -> list[tuple[int, int]]:
    out = []
    for dx, dy in DIRS:
        if dx and dy:
            i, j = min(x, x + dx), min(y, y + dy)
            if not has_diag(lattice, i, j):
                continue
        out.append((dx, dy))
    return out


def tile_structure(lattice: str, L: int, z: tuple[int, int]):
    """Return (inner edges as local index pairs, ghost list [(local index, dir)])."""
    cells = [(a, b) for b in range(L) for a in range(L)]
    index = {c: k for k, c in enumerate(cells)}
    inner, ghosts = [], []
    for k, (a, b) in enumerate(cells):
        x, y = z[0] + a, z[1] + b
        for dx, dy in neighbours(lattice, x, y):
            c2 = (a + dx, b + dy)
            if c2 in index:
                if index[c2] > k:
                    inner.append((k, index[c2]))
            else:
                ghosts.append((k, (dx, dy)))
    return inner, ghosts


def canon(labels) -> tuple[int, ...]:
    seen: dict[int, int] = {}
    return tuple(seen.setdefault(v, len(seen)) for v in labels)


def partition_counts(lattice: str, L: int, z, ghost_set):
    """Map canonical ghost partition -> list c[k] = #configs with k open vertices."""
    inner, ghosts = tile_structure(lattice, L, z)
    gset = set(ghosts)
    n = L * L
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in inner:
        adj[u].append(v)
        adj[v].append(u)
    gl = [(v, (v, d) in gset) for (v, d) in ghost_set]
    counts: dict[tuple[int, ...], list[int]] = {}
    for mask in range(1 << n):
        comp = [-1] * n
        for s in range(n):
            if mask >> s & 1 and comp[s] < 0:
                comp[s] = s
                stack = [s]
                while stack:
                    u = stack.pop()
                    for w in adj[u]:
                        if mask >> w & 1 and comp[w] < 0:
                            comp[w] = s
                            stack.append(w)
        labels = [comp[v] if (real and mask >> v & 1) else n + t
                  for t, (v, real) in enumerate(gl)]
        key = canon(labels)
        c = counts.get(key)
        if c is None:
            c = counts[key] = [0] * (n + 1)
        c[bin(mask).count("1")] += 1
    return counts


LIN = [((1, 0), (0, 1)), ((0, -1), (1, 0)), ((-1, 0), (0, -1)), ((0, 1), (-1, 0)),
       ((-1, 0), (0, 1)), ((1, 0), (0, -1)), ((0, 1), (1, 0)), ((0, -1), (-1, 0))]


def ghost_perms(L: int, ghost_set):
    """The 8 symmetries of the L x L tile, as permutations of the ghost list."""
    pos = {g: t for t, g in enumerate(ghost_set)}
    perms = []
    for r0, r1 in LIN:
        perm = []
        for v, d in ghost_set:
            u, w = 2 * (v % L) - (L - 1), 2 * (v // L) - (L - 1)
            a2 = (r0[0] * u + r0[1] * w + L - 1) // 2
            b2 = (r1[0] * u + r1[1] * w + L - 1) // 2
            d2 = (r0[0] * d[0] + r0[1] * d[1], r1[0] * d[0] + r1[1] * d[1])
            perm.append(pos[(b2 * L + a2, d2)])
        perms.append(perm)
    return perms


def act(perm, part):
    new = [0] * len(part)
    for t, lab in enumerate(part):
        new[perm[t]] = lab
    return canon(new)


def masses(counts, p: Fraction, n: int):
    a, d = p.numerator, p.denominator
    pw = [a**k * (d - a) ** (n - k) for k in range(n + 1)]
    return {x: sum(c * w for c, w in zip(cs, pw)) for x, cs in counts.items()}


class Stage:
    def __init__(self, G: str, Gp: str, L: int, z):
        self.G, self.Gp, self.L, self.z = G, Gp, L, tuple(z)
        g1 = tile_structure(G, L, self.z)[1]
        g2 = tile_structure(Gp, L, self.z)[1]
        if not set(g1) <= set(g2):
            raise ValueError("crossing edges of G must be crossing edges of G'")
        self.ghosts = sorted(set(g2), key=lambda g: (g[0], DIRS.index(g[1])))
        self.n = L * L
        self.cG = partition_counts(G, L, self.z, self.ghosts)
        self.cH = partition_counts(Gp, L, self.z, self.ghosts)
        self.perms = ghost_perms(L, self.ghosts)
        self.orbG = self._orbits(self.cG)
        self.orbH = self._orbits(self.cH)
        self._arcs = None

    def _orbits(self, counts):
        rep = {}
        for x in counts:
            if x in rep:
                continue
            orb = {act(pm, x) for pm in self.perms}
            r = min(orb)
            for y in orb:
                if counts.get(y) != counts[x]:
                    raise ValueError("law not D4-invariant")
                rep[y] = r
        return rep

    def arcs(self):
        """For each G-orbit representative x0: {G'-orbit rep: some y0 in it with x0 <= y0}."""
        if self._arcs is None:
            import numpy as np
            hs = sorted(self.cH)
            Y = np.array(hs, dtype=np.int16)
            hrep = [self.orbH[y] for y in hs]
            ident = list(range(len(self.ghosts)))
            arcs = {}
            for x0 in sorted(set(self.orbG.values())):
                first: dict[int, int] = {}
                par = [first.setdefault(lab, t) for t, lab in enumerate(x0)]
                ok = np.all(Y[:, ident] == Y[:, par], axis=1)
                tgt = {}
                for idx in np.nonzero(ok)[0]:
                    tgt.setdefault(hrep[idx], hs[idx])
                arcs[x0] = tgt
            self._arcs = arcs
        return self._arcs

    def check(self, p: Fraction, pp: Fraction, want_flow: bool = False):
        """Exact max-flow test of law(G, p) <= law(G', pp). Returns (ok, deficit, flow, total)."""
        import networkx as nx
        dG, dH = p.denominator ** self.n, pp.denominator ** self.n
        capG: dict = {}
        for x, m in masses(self.cG, p, self.n).items():
            capG[self.orbG[x]] = capG.get(self.orbG[x], 0) + m * dH
        capH: dict = {}
        for y, m in masses(self.cH, pp, self.n).items():
            capH[self.orbH[y]] = capH.get(self.orbH[y], 0) + m * dG
        total = dG * dH
        assert sum(capG.values()) == total == sum(capH.values())
        net = nx.DiGraph()
        for r, c in capG.items():
            if c:
                net.add_edge("s", ("g", r), capacity=c)
        for r, c in capH.items():
            if c:
                net.add_edge(("h", r), "t", capacity=c)
        for x0, tgt in self.arcs().items():
            if capG.get(x0):
                for r in tgt:
                    if capH.get(r):
                        net.add_edge(("g", x0), ("h", r), capacity=total)
        val, fd = nx.maximum_flow(net, "s", "t", flow_func=nx.algorithms.flow.preflow_push)
        flow = None
        if want_flow and val == total:
            flow = []
            for x0, tgt in self.arcs().items():
                for r, y0 in tgt.items():
                    f = fd.get(("g", x0), {}).get(("h", r), 0)
                    if f:
                        flow.append((x0, y0, f))
        return val == total, total - val, flow, total


def lab(x) -> str:
    return "".join(chr(48 + v) if v < 10 else chr(87 + v) for v in x)


def certificate(stage: Stage, p: Fraction, pp: Fraction):
    ok, deficit, flow, total = stage.check(p, pp, want_flow=True)
    if not ok:
        raise SystemExit(f"stage {stage.G}->{stage.Gp} fails: deficit {deficit}")
    return compact({
        "G": stage.G, "Gp": stage.Gp, "L": stage.L, "z": list(stage.z),
        "p": [p.numerator, p.denominator], "pp": [pp.numerator, pp.denominator],
        "flow": [[lab(x), lab(y), f] for x, y, f in flow],
    })


def compact(cert):
    """Store flows as hex multiples of their gcd ("unit") to keep the record small."""
    from math import gcd
    unit = 0
    for a in cert["flow"]:
        unit = gcd(unit, int(a[2]))
    cert["unit"] = str(unit)
    cert["flow"] = [[x, y, format(int(f) // unit, "x")] for x, y, f in cert["flow"]]
    return cert


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    cmd = args[0] if args else "chain"
    if cmd == "calibrate":
        st = Stage("H", "S", 2, (1, 1))
        for q in ("0.6795", "0.6794"):
            ok, deficit, _, total = st.check(Fraction("0.586668"), Fraction(q))
            print(f"2x2 H(0.586668) <= S({q}): {ok}  deficit/total ~ {deficit / total:.3g}")
        return 0
    if cmd == "stage":
        G, Gp, L, zx, zy, p, pp = args[1:8]
        st = Stage(G, Gp, int(L), (int(zx), int(zy)))
        print("partitions", len(st.cG), len(st.cH), "orbits",
              len(set(st.orbG.values())), len(set(st.orbH.values())),
              "arcs", sum(len(t) for t in st.arcs().values()), flush=True)
        for q in pp.split(","):
            ok, deficit, _, total = st.check(Fraction(p), Fraction(q))
            print(f"{G}({p}) <= {Gp}({q}) [L={L}, z=({zx},{zy})]: {ok}  "
                  f"deficit/total ~ {deficit / total:.3g}", flush=True)
        return 0
    if cmd == "chain":
        # chain L p0 p1 p2 [out]: LG(p0) -> H(p1) on tiles (0,0)+L Z^2, H(p1) -> S(p2) on (1,1)
        L = int(args[1]) if len(args) > 1 else 4
        p0, p1, p2 = (Fraction(s) for s in (args[2:5] if len(args) >= 5
                                             else ("0.50001", "0.5754", "0.64615")))
        c1 = certificate(Stage("LG", "H", L, (0, 0)), p0, p1)
        c2 = certificate(Stage("H", "S", L, (1, 1)), p1, p2)
        out = {"claim": f"p_c(site, Z^2) <= {p2.numerator}/{p2.denominator}",
               "base": "p_c(site, LG) = 1/2 (LG = line graph of Z^2; Kesten 1980)",
               "bound": [p2.numerator, p2.denominator],
               "stages": [c1, c2]}
        path = Path(args[5]) if len(args) > 5 else HERE / "result.json"
        path.write_text(json.dumps(out, separators=(",", ":")))
        print("wrote", path, "flow arcs", len(c1["flow"]), len(c2["flow"]))
        return 0
    raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    raise SystemExit(main())
