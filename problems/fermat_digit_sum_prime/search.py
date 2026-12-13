"""Search: a(n) = decimal digit sum of the Fermat number F_n = 2^(2^n) + 1 (OEIS A108301).

Looks for n > 11 with a(n) prime (formal-conjectures `OeisA108301.conjecture`). Uses CPython's
GMP's mpz_get_str through the C helper fermat_digitsum.c (built here with gcc and the system
libgmp.so.10), falling back to CPython's int -> str, and trial-divides a(n) (< 10^10 here).
verify.py re-checks with CPython's int -> str, a different conversion.

    python3 problems/fermat_digit_sum_prime/search.py LO HI [OUT.json]

Prints one line per n and, with OUT.json, merges the rows into that file (sorted by n).
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).parent


def smallest_factor(m: int) -> int:
    """Smallest prime factor of m >= 2 (m itself when m is prime)."""
    if m % 2 == 0:
        return 2
    f = 3
    while f * f <= m:
        if m % f == 0:
            return f
        f += 2
    return m


def digit_sum_fermat(n: int) -> tuple[int, int]:
    """(number of decimal digits, digit sum) of 2^(2^n) + 1."""
    sys.set_int_max_str_digits(0)
    s = str((1 << (1 << n)) + 1).encode()
    return len(s), sum(d * s.count(bytes([48 + d])) for d in range(1, 10))


def build_helper() -> Path | None:
    """Compile fermat_digitsum.c against libgmp.so.10; None if that is not possible."""
    exe = Path(tempfile.gettempdir()) / "fermat_digitsum_cl"
    cmd = ["gcc", "-O2", "-o", str(exe), str(HERE / "fermat_digitsum.c"), "-l:libgmp.so.10"]
    try:
        subprocess.run(cmd, check=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return exe


def digit_sum_gmp(exe: Path, n: int) -> tuple[int, int]:
    out = subprocess.run([str(exe), str(n), str(n)], check=True, capture_output=True, text=True)
    m, length, a = map(int, out.stdout.split())
    assert m == n
    return length, a


def row(n: int, exe: Path | None = None) -> dict:
    length, a = digit_sum_gmp(exe, n) if exe else digit_sum_fermat(n)
    f = smallest_factor(a)
    return {"n": n, "digits": length, "a": a, "prime": f == a, "factor": f}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    lo, hi = int(args[0]), int(args[1])
    out = Path(args[2]) if len(args) > 2 else None
    sys.set_int_max_str_digits(0)
    exe = build_helper()
    print("engine:", "GMP mpz_get_str" if exe else "CPython int -> str", flush=True)
    rows = []
    for n in range(lo, hi + 1):
        t = time.time()
        r = row(n, exe)
        rows.append(r)
        print(n, r["digits"], r["a"], "prime" if r["prime"] else f"factor {r['factor']}",
              f"{time.time() - t:.1f}s", flush=True)
    if out is not None:
        old = json.loads(out.read_text())["terms"] if out.exists() else []
        merged = {r["n"]: r for r in old} | {r["n"]: r for r in rows}
        terms = [merged[k] for k in sorted(merged)]
        data = json.loads(out.read_text()) if out.exists() else {"sequence": "A108301"}
        data["terms"] = terms
        out.write_text(json.dumps(data, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
