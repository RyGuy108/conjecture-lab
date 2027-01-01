"""Independently re-check the claimed result: Rigorous bounds on the square-lattice site percolation threshold.

Run from the repo root:
    uv run python problems/percolation_threshold_bounds/verify.py            # the recorded result
    uv run python problems/percolation_threshold_bounds/verify.py PATH       # another input, e.g. a control

What is checked (exact integers only; no code shared with search.py):

The record is a chain of substitution stages G_0 -> G_1 -> ... -> G_m with G_0 = LG (the
square lattice plus both diagonals of every face [i,i+1]x[j,j+1] with i = j mod 2; it is the
line graph of Z^2, so its site threshold is 1/2 by Kesten 1980), G_m = S (the square
lattice), and rational parameters p_0 > 1/2, p_1, ..., p_m. Lattice H carries both diagonals
of the faces with i and j both odd. For each stage (G, p) -> (G', p') with even tile side L
and offset z, this script

  1. builds the tile z + {0..L-1}^2, its inner edges in G and in G', and its ghosts (v, e):
     v in the tile, e an edge of G' from v out of the tile; it checks every crossing edge of
     G is a crossing edge of G';
  2. enumerates all 2^(L*L) open/closed states of the tile, in G and in G' separately, and
     records the ghost partition (ghosts joined iff their vertices are open and connected by
     an open path in the tile; ghosts of G' edges missing from G, and ghosts at closed
     vertices, are singletons) with integer weight a^k (d-a)^(n-k) for p = a over d;
  3. reads the certificate: arcs (x0, y0, f), f a positive integer (hex, times "unit");
     checks x0 refines y0;
     spreads each arc over the 8 symmetries g of the tile as f on (g x0, g y0);
  4. checks that the resulting coupling has exactly the two laws as marginals (both scaled to
     the same integer total, times 8).

A coupling supported on pairs (x, y) with x finer than y, tile by tile and independently
over tiles, carries an infinite open cluster of G at p to one of G' at p' (ghosts are joined
across crossing edges; singleton ghosts are dead ends). In detail: all tiles have even side and
the lattices have period 2, so all tiles are alike; draw the pairs (x, y) for the tiles
independently, and then the states that give them. An open infinite path of G that visits no vertex
twice enters and leaves each tile after the first by two different ghosts. They lie in one block of
x, so in one block of y, and a block of y with two ghosts has open vertices joined by an open path
of G' in the tile; so an open infinite path of G' runs through the same tiles and crossing edges.
Hence G_m = S percolates at p_m and
p_c(site, Z^2) <= p_m. Exit 0 only if every stage passes and the chain is well formed.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")

STEPS = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (-1, -1), (1, -1)]
SYMS = [(1, 0, 0, 1), (0, -1, 1, 0), (-1, 0, 0, -1), (0, 1, -1, 0),
        (-1, 0, 0, 1), (1, 0, 0, -1), (0, 1, 1, 0), (0, -1, -1, 0)]


def diagonal_face(name: str, i: int, j: int) -> bool:
    if name == "S":
        return False
    if name == "H":
        return i % 2 == 1 and j % 2 == 1
    if name == "LG":
        return i % 2 == j % 2
    raise ValueError(f"unknown lattice {name}")


def is_edge(name: str, u: tuple[int, int], w: tuple[int, int]) -> bool:
    dx, dy = w[0] - u[0], w[1] - u[1]
    if abs(dx) + abs(dy) == 1:
        return True
    if abs(dx) == 1 and abs(dy) == 1:
        return diagonal_face(name, min(u[0], w[0]), min(u[1], w[1]))
    return False


def tile(name: str, L: int, z: tuple[int, int]):
    cells = [(z[0] + a, z[1] + b) for a in range(L) for b in range(L)]
    inside = set(cells)
    inner, crossing = [], set()
    for u in cells:
        for s in STEPS:
            w = (u[0] + s[0], u[1] + s[1])
            if not is_edge(name, u, w):
                continue
            if w in inside:
                if u < w:
                    inner.append((u, w))
            else:
                crossing.add((u, s))
    return cells, inner, crossing


def label_string(labels: list[int]) -> str:
    names: dict[int, int] = {}
    out = []
    for v in labels:
        if v not in names:
            names[v] = len(names)
        k = names[v]
        out.append(chr(48 + k) if k < 10 else chr(87 + k))
    return "".join(out)


def law(name: str, L: int, z, ghosts, p: Fraction, scale: int) -> dict[str, int]:
    cells, inner, crossing = tile(name, L, z)
    pos = {c: k for k, c in enumerate(cells)}
    n = len(cells)
    a, d = p.numerator, p.denominator
    weight = [a**k * (d - a) ** (n - k) * scale for k in range(n + 1)]
    edges = [(pos[u], pos[w]) for u, w in inner]
    gidx = [(pos[u], (u, s) in crossing) for u, s in ghosts]
    out: dict[str, int] = {}
    for state in range(1 << n):
        parent = list(range(n))

        def root(v: int) -> int:
            while parent[v] != v:
                parent[v] = parent[parent[v]]
                v = parent[v]
            return v
        for u, w in edges:
            if state >> u & 1 and state >> w & 1:
                ru, rw = root(u), root(w)
                if ru != rw:
                    parent[ru] = rw
        labels = []
        for t, (v, real) in enumerate(gidx):
            labels.append(root(v) if real and state >> v & 1 else n + 1 + t)
        key = label_string(labels)
        out[key] = out.get(key, 0) + weight[bin(state).count("1")]
    return out


def refines(x: str, y: str) -> bool:
    rep: dict[str, str] = {}
    for cx, cy in zip(x, y):
        if rep.setdefault(cx, cy) != cy:
            return False
    return True


def ghost_permutations(L: int, z, ghosts):
    where = {g: t for t, g in enumerate(ghosts)}
    perms = []
    for m00, m01, m10, m11 in SYMS:
        perm = []
        for (x, y), (sx, sy) in ghosts:
            u, v = 2 * (x - z[0]) - (L - 1), 2 * (y - z[1]) - (L - 1)
            u2, v2 = m00 * u + m01 * v, m10 * u + m11 * v
            cell = (z[0] + (u2 + L - 1) // 2, z[1] + (v2 + L - 1) // 2)
            g = (cell, (m00 * sx + m01 * sy, m10 * sx + m11 * sy))
            if g not in where:
                return None
            perm.append(where[g])
        perms.append(perm)
    return perms


def permute(perm: list[int], x: str) -> str:
    new = [""] * len(x)
    for t, c in enumerate(x):
        new[perm[t]] = c
    return label_string([ord(c) for c in new])


def check_stage(st: dict) -> tuple[bool, str]:
    G, Gp, L, z = st["G"], st["Gp"], int(st["L"]), tuple(st["z"])
    if L < 2 or L % 2 or L > 4:
        return False, "tile side must be 2 or 4"
    p, pp = Fraction(*st["p"]), Fraction(*st["pp"])
    if not (0 < p < 1 and 0 < pp < 1):
        return False, "parameters must lie in (0, 1)"
    _, _, cG = tile(G, L, z)
    _, _, cH = tile(Gp, L, z)
    if not cG <= cH:
        return False, "a crossing edge of G is not a crossing edge of G'"
    ghosts = sorted(cH, key=lambda g: (g[0][1] - z[1], g[0][0] - z[0], STEPS.index(g[1])))
    n = L * L
    sG, sH = pp.denominator**n, p.denominator**n
    lawG = law(G, L, z, ghosts, p, sG)
    lawH = law(Gp, L, z, ghosts, pp, sH)
    total = (p.denominator * pp.denominator) ** n
    if sum(lawG.values()) != total or sum(lawH.values()) != total:
        return False, "laws do not sum to the total"
    perms = ghost_permutations(L, z, ghosts)
    if perms is None:
        return False, "ghost set not symmetric"
    outG: dict[str, int] = {}
    outH: dict[str, int] = {}
    for x0, y0, fs in st["flow"]:
        f = int(fs, 16) * int(st["unit"])
        if f <= 0:
            return False, "non-positive flow"
        if x0 not in lawG or y0 not in lawH:
            return False, "flow uses a partition outside the laws"
        if not refines(x0, y0):
            return False, f"arc {x0} -> {y0} is not a refinement"
        for perm in perms:
            gx, gy = permute(perm, x0), permute(perm, y0)
            if not refines(gx, gy):
                return False, "symmetry broke an arc"
            outG[gx] = outG.get(gx, 0) + f
            outH[gy] = outH.get(gy, 0) + f
    for x, m in lawG.items():
        if outG.get(x, 0) != 8 * m:
            return False, f"G marginal wrong at {x}"
    for y, m in lawH.items():
        if outH.get(y, 0) != 8 * m:
            return False, f"G' marginal wrong at {y}"
    if set(outG) - set(lawG) or set(outH) - set(lawH):
        return False, "coupling mass outside the laws"
    return True, f"{G}({p}) <= {Gp}({pp}) on {L}x{L} tiles at {z}: {len(st['flow'])} arcs"


def no_duplicates(pairs: list[tuple[str, object]]) -> dict:
    """a JSON object with no key given twice"""
    out = dict(pairs)
    if len(out) != len(pairs):
        raise ValueError("a key is given twice")
    return out


BASE = "p_c(site, LG) = 1/2 (LG = line graph of Z^2; Kesten 1980)"


def well_formed(rec: object) -> bool:
    """the keys of the record, whole numbers where whole numbers are meant, and the base fact as it is used"""
    def whole(x: object, n: int) -> bool:
        return isinstance(x, list) and len(x) == n and all(type(v) is int for v in x)
    return (
        isinstance(rec, dict) and set(rec) == {"base", "bound", "claim", "stages"}
        and rec["base"] == BASE and whole(rec["bound"], 2) and isinstance(rec["stages"], list)
        and all(
            isinstance(st, dict) and set(st) == {"G", "Gp", "L", "flow", "p", "pp", "unit", "z"}
            and type(st["L"]) is int and whole(st["z"], 2) and whole(st["p"], 2) and whole(st["pp"], 2)
            and isinstance(st["unit"], str) and st["unit"].isascii() and st["unit"].isdigit()
            for st in rec["stages"]
        )
    )


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rec = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicates)
        if not well_formed(rec):
            print("malformed input: keys, types or the base fact", file=sys.stderr)
            return 1
        stages = rec["stages"]
        if not stages or stages[0]["G"] != "LG" or stages[-1]["Gp"] != "S":
            print("chain must start at LG and end at S", file=sys.stderr)
            return 1
        if Fraction(*stages[0]["p"]) <= Fraction(1, 2):
            print("first parameter must exceed 1/2", file=sys.stderr)
            return 1
        for s, t in zip(stages, stages[1:]):
            if s["Gp"] != t["G"] or s["pp"] != t["p"]:
                print("stages do not chain", file=sys.stderr)
                return 1
        for st in stages:
            ok, msg = check_stage(st)
            print(("ok: " if ok else "FAIL: ") + msg)
            if not ok:
                return 1
        bound = Fraction(*stages[-1]["pp"])
        if Fraction(*rec["bound"]) != bound:
            print("recorded bound does not match the last stage", file=sys.stderr)
            return 1
        if rec["claim"] != f"p_c(site, Z^2) <= {bound}":
            print("recorded claim does not state the bound", file=sys.stderr)
            return 1
    except (OSError, KeyError, TypeError, ValueError, IndexError, ZeroDivisionError) as exc:
        print(f"malformed input: {exc}", file=sys.stderr)
        return 1
    print(f"verified: p_c(site, Z^2) <= {bound}")
    print(f"CLAIM: p_c(site, Z^2) <= {bound}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
