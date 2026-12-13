"""Search: leading principal minors of the square-sum and cube-sum 0/1 Hankel matrices (A228624).

Run from the repo root:
    python3 problems/hankel_square_cube_det/search.py [N] [--inv]   # writes result.json (default N = 10000)

S_n(i,j) = [i+j is a square], C_n(i,j) = [i+j is a cube], i, j = 1..n. The C helper
hankel_minors.c lists every n <= N with det = 0 (mod p): mode `bm` (Berlekamp-Massey, O(N^2)) and
mode `inv` (generic bordered inverse with Schur look-ahead, O(N^3), no Hankel theory). For every n
that is singular mod p this script finds an exact rational kernel vector (Fraction elimination),
so a zero over F_p is either explained by a zero over Z or reported as needing another prime.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "hankel_minors.c"
PRIMES = [2147483647, 2147483629]
FAMILIES = {"square": 2, "cube": 3}
_BUILD = Path(tempfile.gettempdir()) / "hankel_minors_build"


def is_power(v: int, k: int) -> bool:
    r = math.isqrt(v) if k == 2 else round(v ** (1 / 3))
    return any(c >= 0 and c**k == v for c in (r - 1, r, r + 1))


def matrix(n: int, k: int) -> list[list[int]]:
    return [[1 if is_power(i + j, k) else 0 for j in range(1, n + 1)] for i in range(1, n + 1)]


def build_helper(p: int) -> Path | None:
    _BUILD.mkdir(exist_ok=True)
    exe = _BUILD / f"hm_{p}"
    if exe.exists() and exe.stat().st_mtime >= SRC.stat().st_mtime:
        return exe
    r = subprocess.run(["gcc", "-O2", f"-DPRIME={p}u", "-o", str(exe), str(SRC), "-lm"], capture_output=True)
    return exe if r.returncode == 0 else None


def singular_mod_p(mode: str, k: int, N: int, p: int) -> set[int]:
    exe = build_helper(p)
    if exe is None:
        raise RuntimeError("gcc failed")
    out = subprocess.run([str(exe), mode, str(k), str(N)], capture_output=True, text=True, check=True).stdout
    lines = out.split("\n")
    assert lines[0] == f"P {p}" and f"DONE {N}" in lines
    return {int(x.split()[1]) for x in lines if x.startswith("Z ")}


def rational_kernel(A: list[list[int]]) -> list[int] | None:
    """A nonzero primitive integer vector x with A x = 0, or None if A is nonsingular over Q."""
    n = len(A)
    M = [[Fraction(v) for v in row] for row in A]
    pivcols, r = [], 0
    for c in range(n):
        piv = next((i for i in range(r, n) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = 1 / M[r][c]
        M[r] = [v * inv for v in M[r]]
        for i in range(n):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        pivcols.append(c)
        r += 1
    free = [c for c in range(n) if c not in pivcols]
    if not free:
        return None
    f = free[0]
    x = [Fraction(0)] * n
    x[f] = Fraction(1)
    for row, c in enumerate(pivcols):
        x[c] = -M[row][f]
    den = math.lcm(*(v.denominator for v in x))
    xi = [int(v * den) for v in x]
    g = math.gcd(*xi)
    return [v // g for v in xi]


def run(N: int, use_inv: bool = False, inv_N: int | None = None) -> dict:
    fams = {}
    for name, k in FAMILIES.items():
        sing = singular_mod_p("bm", k, N, PRIMES[0])
        if use_inv:
            m = inv_N or N
            assert singular_mod_p("inv", k, m, PRIMES[0]) == {n for n in sing if n <= m}, "bm and inv disagree"
        zeros, kernels, primes = [], {}, [PRIMES[0]]
        unresolved = set()
        for n in sorted(sing):
            x = rational_kernel(matrix(n, k))
            if x is None:
                unresolved.add(n)
            else:
                zeros.append(n)
                kernels[str(n)] = x
        for p in PRIMES[1:]:
            if not unresolved:
                break
            primes.append(p)
            unresolved &= singular_mod_p("bm", k, N, p)
        if unresolved:
            raise RuntimeError(f"{name}: unresolved n {sorted(unresolved)}")
        fams[name] = {"N": N, "primes": primes, "zeros": zeros, "kernels": kernels}
        print(f"{name}: N = {N}, {len(zeros)} zeros, last {zeros[-1]}, primes {primes}")
    return {"families": fams}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    N = int(args[0]) if args and args[0].isdigit() else 10000
    data = run(N, use_inv="--inv" in args, inv_N=min(N, 3000))
    (HERE / "result.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
