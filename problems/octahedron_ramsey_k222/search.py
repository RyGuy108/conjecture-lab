"""Search for K_{2,2,2}-free 2-colourings of K_n: Two-colour Ramsey number of the octahedron.

Run from the repo root (needs gcc; CaDiCaL for the SAT modes):
    python3 problems/octahedron_ramsey_k222/search.py test            # C counter self-test
    python3 problems/octahedron_ramsey_k222/search.py circ N          # all circulants on Z_N
    python3 problems/octahedron_ramsey_k222/search.py sa N SEED ITERS T0 [INIT]
    python3 problems/octahedron_ramsey_k222/search.py sat N CYCLES [TIMEOUT] [-fix FILE]
    python3 problems/octahedron_ramsey_k222/search.py primesweep TIMEOUT P:K [P:K ...]
    python3 problems/octahedron_ramsey_k222/search.py paley [--out F] # Paley colouring of K_29

The heavy lifting is in c/oct.c (exact counting, circulants, simulated annealing) and
c/gen.c (CNF for colourings of K_n invariant under a permutation with given cycle lengths).
A colouring found here is written as a 0/1 matrix; verify.py re-checks it independently.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = Path(tempfile.gettempdir()) / "octahedron_ramsey_k222_build"


def build() -> tuple[Path, Path]:
    BUILD.mkdir(exist_ok=True)
    oct_bin, gen_bin = BUILD / "oct", BUILD / "gen"
    subprocess.run(["gcc", "-O2", "-o", str(oct_bin), str(HERE / "c" / "oct.c"), "-lm"], check=True)
    subprocess.run(["gcc", "-O2", "-o", str(gen_bin), str(HERE / "c" / "gen.c")], check=True)
    return oct_bin, gen_bin


def sat(n: int, cycles: str, timeout: int, extra: list[str]) -> str:
    """Run gen + CaDiCaL; return the result line, and decode a model into a matrix if SAT."""
    _, gen_bin = build()
    cnf = BUILD / f"k{n}_{cycles.replace(',', '_')}.cnf"
    with open(cnf, "w") as out, open(str(cnf) + ".map", "w") as emap:
        subprocess.run([str(gen_bin), str(n), cycles, *extra], stdout=out, stderr=emap, check=True)
    proc = subprocess.run(["cadical", "-q", "-t", str(timeout), str(cnf)], capture_output=True, text=True)
    lines = proc.stdout.splitlines()
    head = lines[0] if lines else "no output"
    if head.startswith("s SATISFIABLE"):
        lits = {int(x) for ln in lines if ln.startswith("v") for x in ln.split()[1:]}
        red = [["0"] * n for _ in range(n)]
        for ln in Path(str(cnf) + ".map").read_text().splitlines():
            parts = ln.split()
            if len(parts) == 3 and parts[0].isdigit():
                u, v, var = map(int, parts)
                if var in lits:
                    red[u][v] = red[v][u] = "1"
        out_path = HERE / f"found_k{n}.txt"
        out_path.write_text("\n".join("".join(r) for r in red) + "\n")
        head += f" (colouring written to {out_path})"
    return head


def main(argv: list[str] | None = None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if not a:
        print(__doc__)
        return 2
    if a[0] in ("test", "circ", "sa", "count"):
        oct_bin, _ = build()
        return subprocess.run([str(oct_bin), *a]).returncode
    if a[0] == "sat":
        n, cycles = int(a[1]), a[2]
        timeout = int(a[3]) if len(a) > 3 and a[3].isdigit() else 300
        extra = [x for x in a[3:] if not x.isdigit()]
        print(n, cycles, sat(n, cycles, timeout, extra))
        return 0
    if a[0] == "primesweep":
        timeout = int(a[1])
        for spec in a[2:]:
            p, k = map(int, spec.split(":"))
            cycles = ",".join([str(p)] * k + ["1"] * (30 - p * k))
            print(spec, sat(30, cycles, timeout, []), flush=True)
        return 0
    if a[0] == "paley":
        n = 29
        sq = {(x * x) % n for x in range(1, n)}
        red = ["".join("1" if i != j and (i - j) % n in sq else "0" for j in range(n)) for i in range(n)]
        rec = {"problem": "octahedron_ramsey_k222", "n": n, "lower_bound": n + 1, "red": red}
        if len(a) > 2 and a[1] == "--out":
            Path(a[2]).write_text(json.dumps(rec, indent=1))
        else:
            print(json.dumps(rec, indent=1))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
