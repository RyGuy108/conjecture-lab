"""Search for small r-identifying codes in F_2^n: Small r-identifying codes in the binary hypercube Q_n.

Three searches in C:

- search.c: simulated annealing over K-subsets of F_2^n. The cost is the number of words with
  an empty identifying set plus the number of pairs of words with equal identifying sets,
  tracked through random 64-bit XOR signatures (so a reported success is re-checked exactly
  here, and again by verify.py).
- search2.c: annealing or tabu search over unions of orbits of a subgroup G of Aut(Q_n)
  (translations, cyclic shifts of coordinates, coordinate swaps; "none" for no symmetry), with
  the same cost; deterministic when the budget is given in iterations ("2M"), wall-clock
  scheduled when it is given in seconds.
- linear.c: exhaustive search over linear codes [I_k | c_1 <= ... <= c_{n-k}] of dimension k,
  which covers every k-dimensional linear code up to coordinate permutation and GL(k, 2).

Run from the repo root:
    uv run python problems/hypercube_identifying_codes/search.py anneal N R K MILLIONS SEED [OUT.json]
    uv run python problems/hypercube_identifying_codes/search.py orbit N R K GROUP MODE BUDGET SEED [OUT.json]
    uv run python problems/hypercube_identifying_codes/search.py linear N R K_DIM

`anneal` and `orbit` write {"description", "codes": [entry]} in verify.py's format when it finds a code;
`linear` prints how many generator matrices were tried and how many give identifying codes.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Upper bounds of Charon-Cohen-Hudry-Lobstein, EJC 31 (2010), Tables 1-5, for the comparison
# field of a written entry (verify.py keeps its own copy and checks it).
TABLE_2010 = {
    (1, 8): 61, (1, 9): 112, (1, 10): 208, (1, 11): 352, (1, 12): 684,
    (2, 8): 21, (2, 9): 32, (2, 10): 57, (2, 11): 100, (2, 12): 177,
    (3, 7): 8, (3, 8): 13, (3, 9): 17, (3, 10): 25, (3, 11): 36, (3, 12): 67,
    (4, 7): 14, (4, 8): 13, (4, 9): 14, (4, 10): 16, (4, 11): 20, (4, 12): 33,
    (5, 7): 32, (5, 8): 21, (5, 9): 17, (5, 10): 16, (5, 11): 17, (5, 12): 22,
}


def build(name: str, outdir: Path) -> Path:
    exe = outdir / name
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / f"{name}.c"), "-lm"], check=True)
    return exe


def identifying(n: int, r: int, words: list[int]) -> bool:
    seen = set()
    for x in range(1 << n):
        s = frozenset(w for w in words if bin(x ^ w).count("1") <= r)
        if not s or s in seen:
            return False
        seen.add(s)
    return True


def anneal(n: int, r: int, k: int, millions: float, seed: int) -> list[int] | None:
    """Return a sorted r-identifying code of k words found by search.c, or None."""
    with tempfile.TemporaryDirectory() as tmp:
        exe = build("search", Path(tmp))
        out = Path(tmp) / "code.txt"
        proc = subprocess.run([str(exe), str(n), str(r), str(k), str(millions), str(seed), str(out)],
                              capture_output=True, text=True)
        if proc.returncode != 0 or not out.exists():
            return None
        words = sorted(int(x) for x in out.read_text().split())
    return words if identifying(n, r, words) else None


def orbit(n: int, r: int, k: int, group: str, mode: str, budget: str, seed: int) -> list[int] | None:
    """Return a sorted r-identifying code of at most k words found by search2.c, or None."""
    with tempfile.TemporaryDirectory() as tmp:
        exe = build("search2", Path(tmp))
        out = Path(tmp) / "code.txt"
        proc = subprocess.run([str(exe), str(n), str(r), str(k), group, mode, budget, str(seed), str(out)],
                              capture_output=True, text=True)
        if proc.returncode != 0 or not out.exists():
            return None
        words = sorted(int(x) for x in out.read_text().split())
    return words if len(words) <= k and identifying(n, r, words) else None


def linear(n: int, r: int, k: int) -> tuple[int, int, list[int] | None]:
    """Run linear.c; return (matrices tried, identifying codes found, first code or None)."""
    with tempfile.TemporaryDirectory() as tmp:
        exe = build("linear", Path(tmp))
        lines = subprocess.run([str(exe), str(n), str(r), str(k), "1"], check=True,
                               capture_output=True, text=True).stdout.splitlines()
    first = None
    for line in lines:
        if line.startswith("CODE"):
            first = sorted(int(x) for x in line.split("words=")[1].split(","))
    summary = lines[-1]
    tried = int(summary.split("tried=")[1].split()[0])
    found = int(summary.split("identifying=")[1])
    if first is not None:
        assert identifying(n, r, first)
    return tried, found, first


def entry(n: int, r: int, words: list[int], note: str) -> dict:
    table = TABLE_2010[(r, n)]
    rel = "below" if len(words) < table else ("equal" if len(words) == table else "above")
    return {"r": r, "n": n, "words": words, "table_2010": table, "relation": rel, "note": note}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "anneal" and len(args) >= 6:
        n, r, k = int(args[1]), int(args[2]), int(args[3])
        millions, seed = float(args[4]), int(args[5])
        words = anneal(n, r, k, millions, seed)
        if words is None:
            print(f"no {k}-word {r}-identifying code of length {n} found (seed {seed})", file=sys.stderr)
            return 1
        note = f"search.py anneal {n} {r} {k} {args[4]} {seed}"
        text = json.dumps({"description": "annealing output", "codes": [entry(n, r, words, note)]}) + "\n"
        if len(args) > 6:
            Path(args[6]).write_text(text)
        else:
            sys.stdout.write(text)
        return 0
    if args and args[0] == "orbit" and len(args) >= 8:
        n, r, k = int(args[1]), int(args[2]), int(args[3])
        group, mode, budget, seed = args[4], args[5], args[6], int(args[7])
        words = orbit(n, r, k, group, mode, budget, seed)
        if words is None:
            print(f"no r-identifying code of <= {k} words found ({group}, {mode}, seed {seed})", file=sys.stderr)
            return 1
        note = f"search.py orbit {n} {r} {k} {group} {mode} {budget} {seed}"
        text = json.dumps({"description": "orbit search output", "codes": [entry(n, r, words, note)]}) + "\n"
        if len(args) > 8:
            Path(args[8]).write_text(text)
        else:
            sys.stdout.write(text)
        return 0
    if args and args[0] == "linear" and len(args) == 4:
        n, r, k = int(args[1]), int(args[2]), int(args[3])
        tried, found, first = linear(n, r, k)
        print(f"n={n} r={r} k={k}: {tried} generator matrices, {found} identifying; first: {first}")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
