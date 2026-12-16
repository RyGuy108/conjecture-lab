"""Random search for 6-regular Cayley graphs of girth 9 or 10 (cage numbers n(6,9), n(6,10)).

Run from the repo root:
    python3 problems/cage_degree6_girth9_10/search.py            # re-find both recorded graphs
    python3 problems/cage_degree6_girth9_10/search.py --out PATH # write the hits as result-style JSON

Cay(G, S) with G = SL(2,q) or PSL(2,q), times Z_m, and S = {x1^±1, x2^±1, x3^±1}. The C helpers
sample random generator triples and test girth >= 2R+1 by counting the ball of radius R around
the identity in the reduced-word tree (girth >= 10 additionally needs no reduced word of length 5
in that ball), then BFS the subgroup to get its order and exact girth. cayley_search.c handles
q prime, cayley_gf.c handles q = p^e by table arithmetic. Found 2026-12-16 with:
    cayley_search 0 11 0 2000000 5 9 3          -> SL(2,11) x Z_3, girth 9, 3960 vertices
    cayley_gf 1 9 0 1000000 31 10 18 1 3 2 10   -> PSL(2,9) x Z_18, girth 10, 6480 vertices
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
FOUND = re.compile(r"FOUND type=(\d) p=(\d+) zm=(\d+) ninv=0 size=(\d+) girth=(\d+) gens: (.*)")


def build(name: str, tmp: Path) -> Path:
    exe = tmp / name
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / f"{name}.c")], check=True)
    return exe


def run(args: list[str], exe: Path, field: tuple[int, int, list[int]] | None, limit: int = 1) -> list[dict]:
    out = subprocess.run([str(exe), *args], capture_output=True, text=True, check=True).stdout
    hits = []
    for line in out.splitlines():
        m = FOUND.match(line)
        if not m:
            continue
        kind = "SL2" if m.group(1) == "0" else "PSL2"
        gens = [[int(x) for x in g.strip("[]").split(",")] for g in m.group(6).split()]
        if field is None:
            p, e, modulus = int(m.group(2)), 1, [0, 1]
        else:
            p, e, modulus = field
        def coeffs(v: int) -> list[int]:
            return [(v // p**i) % p for i in range(e)]
        hits.append({
            "k": 6, "g": int(m.group(5)), "n": int(m.group(4)),
            "group": {"kind": kind, "p": p, "modulus": modulus, "cyclic": int(m.group(3))},
            "generators": [{"matrix": [coeffs(x) for x in v[:4]], "z": v[4]} for v in gens],
        })
        if len(hits) >= limit:
            break
    return hits


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        cs, cg = build("cayley_search", tmp), build("cayley_gf", tmp)
        graphs = run(["0", "11", "0", "2000000", "5", "9", "3"], cs, None)
        graphs += run(["1", "9", "0", "1000000", "31", "10", "18", "1", "3", "2", "10"], cg, (3, 2, [1, 0, 1]))
    for G in graphs:
        print(f"girth {G['g']} on {G['n']} vertices: {G['group']}")
    if a.out:
        a.out.write_text(json.dumps({"graphs": graphs}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
