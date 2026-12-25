"""Count self-avoiding polygons on the half-Manhattan lattice (OEIS A336742) with
independently written transfer-matrix programs, and write result.json.

Run from the repo root:
    uv run python problems/half_manhattan_polygons/search.py --run 18          # both programs to 2n = 36, compared
    uv run python problems/half_manhattan_polygons/search.py --run 14 --square # rule off: square-lattice polygons
    uv run python problems/half_manhattan_polygons/search.py --brute 12        # brute force, polygons to 2n = 24
    uv run python problems/half_manhattan_polygons/search.py --record          # rebuild result.json from data/

Programs (C++17, g++ -O2; see the comment at the top of each file):
- program_a_tm.cpp: parenthesis states with top/bottom-touch flags, parity form of the rule,
  sweeps along x (w >= h) and along y (h > w).
- program_b_tm.cpp: written separately; directed form of the rule (traversal direction
  stored at each open end), arc labels, inclusion-exclusion over strip heights, a different
  wide/tall split, 128-bit counts.
- program_c_rowsweep.cpp: sweeps whole rows from top to bottom; not run by this script, only its stored output is read.
- brute_force.c: depth-first search over square-lattice polygons with a check of the rule
  on each (used for small n only).
The long runs are kept in data/ (A, B: one file per strip; C: one file per run and modulus); --record only parses those.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"
A_RUN = DATA / "program_a_N38"
B_RUN = DATA / "program_b_N36"
C_RUN = DATA / "program_c_N38"


def build(td: Path) -> tuple[Path, Path]:
    a, b = td / "program_a", td / "program_b"
    subprocess.run(["g++", "-O2", "-std=c++17", "-DWIDE", "-o", str(a), str(HERE / "program_a_tm.cpp")], check=True)
    subprocess.run(["g++", "-O2", "-std=c++17", "-o", str(b), str(HERE / "program_b_tm.cpp")], check=True)
    return a, b


def parse(text: str) -> dict[int, int]:
    out = {}
    for line in text.split("\n"):
        if line.strip():
            p, c = line.split()
            out[int(p)] = int(c)
    return out


def jobs_a(n: int) -> list[tuple[int, int]]:
    return [(0, h) for h in range(1, n // 2 + 1)] + [(1, h) for h in range(1, (n - 1) // 2 + 1)]


def jobs_b(n: int) -> list[tuple[int, int]]:
    m = n // 2
    return [(0, s) for s in range(1, m + 1)] + [(1, s) for s in range(1, n - m)]


def combine_a(n: int, outs: dict[tuple[int, int], dict[int, int]]) -> dict[int, int]:
    """a(k) for 2 <= k <= n: sum over all strips."""
    return {k: sum(o.get(2 * k, 0) for o in outs.values()) for k in range(2, n + 1)}


def combine_b(n: int, outs: dict[tuple[int, int], dict[int, int]]) -> dict[int, int]:
    """a(k) for 2 <= k <= n: inclusion-exclusion G(s) - 2G(s-1) + G(s-2) per mode."""
    m = n // 2
    res = {}
    for k in range(2, n + 1):
        t = 0
        for mode, top in ((0, m), (1, n - m - 1)):
            def g(s: int) -> int:
                return outs[(mode, s)].get(2 * k, 0) if s >= 1 else 0
            for s in range(1, top + 1):
                t += g(s) - 2 * g(s - 1) + g(s - 2)
        res[k] = t
    return res


def run_both(n: int, rule: int, workers: int = 4) -> tuple[dict[int, int], dict[int, int]]:
    with tempfile.TemporaryDirectory() as td:
        a, b = build(Path(td))
        def ra(j: tuple[int, int]):
            return j, parse(subprocess.run([str(a), str(n), str(j[0]), str(j[1]), str(rule)], check=True, capture_output=True, text=True).stdout)
        def rb(j: tuple[int, int]):
            return j, parse(subprocess.run([str(b), str(n), str(j[0]), str(j[1]), str(n // 2), str(rule)], check=True, capture_output=True, text=True).stdout)
        with ThreadPoolExecutor(workers) as ex:
            oa = dict(ex.map(ra, jobs_a(n)))
            ob = dict(ex.map(rb, jobs_b(n)))
    return combine_a(n, oa), combine_b(n, ob)


def brute(n: int) -> dict[int, tuple[int, int]]:
    with tempfile.TemporaryDirectory() as td:
        exe = Path(td) / "brute"
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "brute_force.c")], check=True)
        out = subprocess.run([str(exe), str(n)], check=True, capture_output=True, text=True).stdout
    return {int(k): (int(s), int(h)) for k, s, h in (l.split() for l in out.split("\n") if l.strip())}


def load_dir(d: Path, prefix: str) -> dict[tuple[int, int], dict[int, int]]:
    outs = {}
    for f in sorted(d.glob(prefix + "_*")):
        _, mode, s = f.name.split("_")
        outs[(int(mode), int(s))] = parse(f.read_text())
    return outs


MODULI = {"N38_mod_2pow64.txt": 2**64, "N38_mod_4611686018427387847.txt": 2**62 - 57}


def load_c() -> dict[int, int]:
    """Program C's counts, from its two runs at N = 38 alone. The moduli are coprime (one is odd) and a(n) <= 3^(2n-1) is less than
    their product: a cycle leaves its leftmost top vertex eastward, then has at most 3 choices at each of 2n - 1 steps."""
    (m, p), (r, s) = MODULI.values(), (
        {int(a): int(b) for a, b in (line.split() for line in (C_RUN / name).read_text().splitlines() if line and line[0] != "#")}
        for name in MODULI
    )
    if not r.keys() == s.keys() == set(range(2, 39)) or 3**75 >= m * p:
        raise ValueError("program C's runs do not determine a(2..38)")
    return {n: r[n] + m * ((s[n] - r[n]) * pow(m, -1, p) % p) for n in sorted(r)}


def record() -> int:
    na, nb = 38, 36
    a = combine_a(na, load_dir(A_RUN, "o"))
    b = combine_b(nb, load_dir(B_RUN, "b"))
    terms = [{"n": 0, "values": [1]}, {"n": 1, "values": [0]}]
    c = load_c()
    for k in range(2, na + 1):
        terms.append({"n": k, "values": [a[k], b[k], c[k]] if k <= nb else [a[k], c[k]]})
    data = {
        "description": "A336742: self-avoiding polygons of perimeter 2n on the half-Manhattan lattice; values = [program A, program B, program C] for n = 2..36, [program A, program C] for n = 37, 38",
        "terms": terms,
    }
    (HERE / "result.json").write_text(json.dumps(data, indent=1) + "\n")
    print(f"wrote result.json: a(0..{nb}) from three programs, a({nb + 1}..{na}) from programs A and C")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["--record"]:
        return record()
    if args[:1] == ["--brute"]:
        for k, (sq, hm) in sorted(brute(int(args[1])).items()):
            print(k, sq, hm)
        return 0
    if args[:1] == ["--run"]:
        n = int(args[1])
        rule = 0 if "--square" in args else 1
        a, b = run_both(n, rule)
        ok = a == b
        for k in range(2, n + 1):
            print(k, a[k], b[k], "" if a[k] == b[k] else "DIFFER")
        print("programs agree" if ok else "programs DISAGREE")
        return 0 if ok else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
