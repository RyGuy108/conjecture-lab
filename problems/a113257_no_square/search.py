"""Search for non-square certificates of OEIS A113257 terms (formal-conjectures OeisA113257.conjecture2).

    python3 problems/a113257_no_square/search.py LO HI [OUT.json] [QMAX]

a(n) = sum_{i=1}^n (i^2)^((n-i+1)^2). For each n in [LO, HI] find a modulus m (4, or an odd prime
q < QMAX) with a(n) mod m a non-square mod m, via the C helper a113257_cert.c (built with gcc).
Writes {"sequence", "claim_no_square": [LO, HI], "m": [...], "r": [...]} (entry j is for
n = LO + j, r = a(n) mod m) when every n is certified; uncertified n (square candidates) are printed and make the run exit 1.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "a113257_cert.c"
EXE = Path("/tmp/a113257_cert")


def build_helper() -> Path | None:
    if shutil.which("gcc") is None:
        return None
    if not EXE.exists() or EXE.stat().st_mtime < SRC.stat().st_mtime:
        subprocess.run(["gcc", "-O2", "-o", str(EXE), str(SRC)], check=True)
    return EXE


def a_mod(n: int, m: int) -> int:
    """Pure-Python a(n) mod m (used by tests and as a fallback)."""
    return sum(pow(i * i, (n - i + 1) ** 2, m) for i in range(1, n + 1)) % m


def a_exact(n: int) -> int:
    return sum((i * i) ** ((n - i + 1) ** 2) for i in range(1, n + 1))


def certs(lo: int, hi: int, qmax: int = 2000) -> list[tuple[int, int, int]]:
    exe = build_helper()
    if exe is None:
        raise SystemExit("gcc not found")
    out = subprocess.run([str(exe), str(lo), str(hi), str(qmax)], check=True, capture_output=True, text=True).stdout
    return [tuple(int(x) for x in line.split()) for line in out.splitlines()]  # type: ignore[misc]


def main(argv: list[str]) -> int:
    lo, hi = int(argv[0]), int(argv[1])
    out = Path(argv[2]) if len(argv) > 2 else None
    qmax = int(argv[3]) if len(argv) > 3 else 2000
    t = time.time()
    rows = certs(lo, hi, qmax)
    bad = [n for n, m, _ in rows if m == 0]
    hist: dict[int, int] = {}
    for _, m, _ in rows:
        hist[m] = hist.get(m, 0) + 1
    print(f"n = {lo}..{hi}: {len(rows)} terms in {time.time() - t:.1f} s; uncertified: {bad[:20]}")
    print("moduli used:", dict(sorted(hist.items())[:12]), "max m:", max(m for _, m, _ in rows))
    if bad:
        return 1
    if out is not None:
        assert [n for n, _, _ in rows] == list(range(lo, hi + 1))
        data = {"sequence": "A113257", "claim_no_square": [lo, hi],
                "m": [m for _, m, _ in rows], "r": [r for _, _, r in rows]}
        out.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
