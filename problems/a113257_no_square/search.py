"""Search for non-square certificates of OEIS A113257 terms (formal-conjectures OeisA113257.conjecture2).

    python3 problems/a113257_no_square/search.py LO HI [OUT.json] [QMAX]
    python3 problems/a113257_no_square/search.py sieve LO HI OUT.json m1 m2 ...

a(n) = sum_{i=1}^n (i^2)^((n-i+1)^2). For each n in [LO, HI] find a modulus m (4, or an odd prime
q < QMAX) with a(n) mod m a non-square mod m, via the C helper a113257_cert.c (built with gcc).
Writes {"sequence", "claim_no_square": [LO, HI], "m": [...], "r": [...]} (entry j is for
n = LO + j, r = a(n) mod m) when every n is certified; uncertified n (square candidates) are printed and make the run exit 1.

The sieve mode runs a113257_sieve.c: for each prime power m it builds the table of n mod T_m for which
a(n) mod m is not a square mod m (period lemma in the C file and in verify.py), then lists every n in
[LO, HI] that no modulus kills. With none, it adds {"sieve": {"range": [LO, HI], "moduli": [...]}} to
OUT.json (run the per-n mode first; it rewrites the file). It prints each modulus's kill fraction and
the survivor counts stage by stage against the product of (1 - kill fraction), the independence model.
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
SIEVE_SRC = HERE / "a113257_sieve.c"
SIEVE_EXE = Path("/tmp/a113257_sieve")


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


def sieve(lo: int, hi: int, out: Path, moduli: list[int]) -> int:
    if not SIEVE_EXE.exists() or SIEVE_EXE.stat().st_mtime < SIEVE_SRC.stat().st_mtime:
        subprocess.run(["gcc", "-O2", "-o", str(SIEVE_EXE), str(SIEVE_SRC)], check=True)
    t = time.time()
    proc = subprocess.run([str(SIEVE_EXE), str(lo), str(hi), *map(str, moduli)], capture_output=True, text=True)
    lines = proc.stdout.splitlines()
    kill = [(int(w[1]), int(w[3]), int(w[5])) for w in (ln.split() for ln in lines) if w[0] == "modulus"]
    alive = [int(ln.split()[2]) for ln in lines if ln.startswith("alive_before")]
    surv = [int(ln.split()[1]) for ln in lines if ln.startswith("survivor ")]
    print(f"sieve [{lo}, {hi}] with {len(moduli)} moduli: {time.time() - t:.1f} s, survivors {surv[:10]}")
    (m0, t0, k0), (m1, t1, k1) = kill[0], kill[1]
    print(f"  wheel {m0}, {m1}: survival {(t0 - k0) / t0 * (t1 - k1) / t1:.4f}")
    for i, (m, tm, km) in enumerate(kill[2:]):
        nxt = alive[i + 1]
        print(f"  m = {m}: T = {tm}, kill {km / tm:.4f}; survivors {alive[i]} -> {nxt}"
              f" (ratio {nxt / max(alive[i], 1):.4f}, model {1 - km / tm:.4f})")
    if proc.returncode != 0 or surv:
        return 1
    data = json.loads(out.read_text())
    data["sieve"] = {"range": [lo, hi], "moduli": moduli}
    out.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    return 0


def main(argv: list[str]) -> int:
    if argv and argv[0] == "sieve":
        return sieve(int(argv[1]), int(argv[2]), Path(argv[3]), [int(x) for x in argv[4:]])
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
