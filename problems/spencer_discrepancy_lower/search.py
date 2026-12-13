"""Search for n x n matrices with large discrepancy (lower bounds for Tao's C_10c).

Run from the repo root (one core; each case is capped by --seconds):
    uv run python problems/spencer_discrepancy_lower/search.py               # the session's cases
    uv run python problems/spencer_discrepancy_lower/search.py 15 1 7        # one case: n q T

A case (n, q, T) asks for an integer matrix with entries in [-q, q] (so A/q has entries in
[-1,1]) whose every sign vector x has a row with |(A x)_i| >= T, i.e. disc(A/q) >= T/q.
Compiles disc_sa.c (gcc) to a temporary binary and runs its tabu search (moves: change one
entry so that some row covers a chosen uncovered sign vector; energy: uncovered sign classes).
A hit is written to found_n<n>_q<q>_T<T>.json in verify.py's format; it counts only after
verify.py re-checks it. Floats appear only inside the C heuristic, never in a recorded result.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "disc_sa.c"

# (n, q, T): the cases of session 2026-12-13-anneal-n13-20, each beating 5/sqrt(8) if found
# (8 T^2 > 25 n q^2).
CASES = [(13, 2, 13), (13, 4, 26), (14, 1, 7), (14, 2, 14), (15, 1, 7), (15, 2, 14),
         (18, 1, 8), (19, 1, 8), (20, 1, 8)]


def build() -> Path:
    exe = Path(tempfile.mkdtemp()) / "disc_sa"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(SRC), "-lm"], check=True)
    return exe


def evaluate(exe: Path, rows: list[list[int]]) -> int:
    """Scaled discrepancy min_x max_i |(A x)_i| computed by the C helper (brute force)."""
    n = len(rows)
    text = "\n".join(" ".join(map(str, r)) for r in rows) + "\n"
    out = subprocess.run([str(exe), "--eval", str(n), "1"], input=text, check=True,
                         capture_output=True, text=True).stdout
    return int(out.split()[0])


def tabu(exe: Path, n: int, q: int, t: int, *, seed: int = 11, seconds: int = 300,
         steps: int = 400000, tenure: int = 10, maxcand: int = 40, zero_frac: float = 0.05,
         restarts: int = 1000) -> tuple[list[list[int]] | None, int | None]:
    """Run the tabu search; return (matrix or None, least uncovered count seen)."""
    cmd = [str(exe), "--tabu", str(n), str(q), str(t), str(steps), str(seed), str(tenure),
           str(maxcand), str(zero_frac), str(restarts)]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=seconds).stdout
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
    lines = out.splitlines()
    best = None
    for line in lines:
        if line.startswith("BEST") or line.startswith("START"):
            v = int(line.split()[1])
            best = v if best is None else min(best, v)
    if "FOUND" in lines:
        k = lines.index("FOUND")
        rows = [[int(v) for v in line.split()] for line in lines[k + 1:k + 1 + n]]
        return rows, 0
    return None, best


def record(n: int, q: int, t: int, rows: list[list[int]]) -> Path:
    """Write a hit in verify.py's format, compared with the record 5/sqrt(8)."""
    beats = 8 * t * t > 25 * n * q * q
    path = HERE / f"found_n{n}_q{q}_T{t}.json"
    data = {"n": n, "denominator": q, "matrix": rows, "disc": [t, q],
            "record": {"disc": [5, 1], "n": 8}, "compare": "greater" if beats else "equal",
            "source": f"disc_sa.c --tabu n={n} q={q} T={t}; disc claimed equal to T/q, "
                      "re-check with verify.py (the true disc may be larger)"}
    path.write_text(json.dumps(data, indent=1) + "\n")
    return path


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    cases = [tuple(int(a) for a in args[:3])] if len(args) >= 3 else CASES
    exe = build()
    for n, q, t in cases:
        rows, best = tabu(exe, n, q, t)
        if rows is None:
            print(f"n={n} q={q} T={t}: nothing found; least uncovered sign classes {best}")
            continue
        d = evaluate(exe, rows)
        path = record(n, q, d, rows)
        print(f"n={n} q={q} T={t}: FOUND, scaled disc {d}; wrote {path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
