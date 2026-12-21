"""Drive the C enumerator for OEIS A303933 (odd primitive abundant numbers by omega).

Run from the repo root:
    python3 problems/a303933_opan_six_primes/search.py --quick     # small reproductions (seconds)
    python3 problems/a303933_opan_six_primes/search.py --full      # the recorded runs (about an hour)

Programs (C, built with gcc; opan links the system libgmp.so.10 through hand-written
prototypes):
    opan K ECAP [OMEGA] [LOG2_PI_TABLE] [BIGFILE]
        count of odd primitive abundant N with omega(N) = K, every exponent <= ECAP (and
        Omega(N) = OMEGA if OMEGA > 0); last-prime intervals beyond the pi table go to BIGFILE.
    pcount FILE [SHORT]        primes in each interval of FILE (segmented sieve / Lucy).
    picount FILE [T] [SHORT] [cap]   same with a 2^T table and Meissel's formula; "cap" cuts
        each interval at 2^T (exact count of a subset, for lower bounds).
The quick mode checks the C output against result.json; verify.py re-checks result.json
with independent Python code.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent


def build(tmp: Path) -> dict[str, Path]:
    out = {}
    for name, extra in (("opan", ["-l:libgmp.so.10"]), ("opan2", ["-l:libgmp.so.10"]), ("pcount", []), ("picount", []), ("pisweep", [])):
        exe = tmp / name
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / f"{name}.c"), "-lm", *extra], check=True)
        out[name] = exe
    return out


def run_opan(exe: Path, k: int, ecap: int, omega: int = 0, log2: int = 26, big: Path | None = None) -> tuple[int, int]:
    args = [str(exe), str(k), str(ecap), str(omega), str(log2), str(big) if big else "/dev/null"]
    p = subprocess.run(args, capture_output=True, text=True)
    m = re.search(r"count_small=(\d+).*big_intervals=(\d+)", p.stdout)
    if not m or p.returncode not in (0, 3):
        raise RuntimeError(f"opan failed: {p.stdout} {p.stderr}")
    return int(m.group(1)), int(m.group(2))


def quick() -> int:
    rec = json.loads((HERE / "result.json").read_text())
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        exe = build(tmp)
        checks = [
            ((3, 60, 0), rec["published"]["A303933"]["3"]),
            ((4, 60, 0), rec["published"]["A303933"]["4"]),
            ((5, 1, 0), rec["squarefree"]["5"]),
            ((6, 1, 0), rec["squarefree"]["6"]),
            ((6, 2, 0), rec["six_prime_exponent_cap"]["2"]["count"]),
        ]
        for m in ("5", "6", "7"):
            for k, v in rec["by_omega_and_Omega"][m].items():
                if int(k) <= 6:
                    checks.append(((int(k), int(m), int(m)), v))
        ok = True
        for (k, e, om), want in checks:
            big = tmp / "big.txt"
            got, nbig = run_opan(exe["opan"], k, e, om, 27, big)
            if nbig:
                out = subprocess.run([str(exe["pcount"]), str(big)], capture_output=True, text=True, check=True).stdout
                got += int(out.strip().splitlines()[-1].split("count=")[1])
            status = "ok" if got == want else "MISMATCH"
            ok &= got == want
            print(f"k={k} ecap={e} Omega={om or 'any'}: {got} (recorded {want}) {status}")
        # opan2: no exponent cap at all; every loop must end by a proved stop (caphit = 0)
        # and the existence test must never give up (exist_unknown = 0).
        for k in (3, 4, 5):
            p = subprocess.run([str(exe["opan2"]), str(k), "0", "0", "28"], capture_output=True, text=True)
            m = re.search(r"count_small=(\d+) caphit=(\d+) exist_calls=(\d+) exist_unknown=(\d+).*big_intervals=(\d+)", p.stdout)
            want = rec["published"]["A303933"][str(k)]
            good = bool(m) and p.returncode == 0 and int(m.group(1)) == want and m.group(2) == "0" and m.group(4) == "0" and m.group(5) == "0"
            ok &= good
            print(f"opan2 k={k} uncapped: {m.group(1) if m else p.stdout!r} (published {want}) {'ok' if good else 'MISMATCH'}")
        p = subprocess.run([str(exe["pisweep"]), "--check", "27"], capture_output=True, text=True)
        good = p.returncode == 0 and "WRONG" not in p.stdout and "pi(10^12) = 37607912018 ok" in p.stdout
        ok &= good
        print(f"pisweep --check 27: {'ok' if good else 'FAILED'}")
        return 0 if ok else 1


FULL = """Recorded runs (each under nice -n 10; times on the shared 4-core box, 2026-12-21):
  opan 3 60 0 28; opan 4 60 0 28                      # a(3)=8, a(4)=576
  opan 5 30 0 30; opan 5 45 0 30                      # 3913172 (26 s, 89 s)
  opan 5 1; opan 6 1 0 32; opan 7 1 0 32              # squarefree 87, 14172, 101053625
  opan K m m 30 for m=5..8, K=3..6; opan 7 8 8 32 B   # Omega splits; pcount B
  opan 6 E 0 32 B_E for E=2..8 (19 s .. 299 s)        # six-prime caps
  pcount B_E 300000000 (E=4,5,6) or picount B_E 32    # pi parts (data/pi_counts_*.txt)
  picount B_E 34 0 cap (E=7,8)                         # lower bounds (177 s for both)"""


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if "--full" in args:
        print(FULL)
        return 0
    return quick()


if __name__ == "__main__":
    raise SystemExit(main())
