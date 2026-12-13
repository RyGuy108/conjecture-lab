"""Search for Hamilton cycles in Sun's primitive-root graphs (arXiv:1309.1679) and record the result.

Run from the repo root:
    python3 problems/sun_primitive_root_cycles/search.py            # C runs to the evidence ranges
    python3 problems/sun_primitive_root_cycles/search.py --quick    # small ranges only (tests)

Compiles cycles.c (gcc -O2), runs one family at a time on one core, and writes
  result.json               ranges re-checked by verify.py, the exact no-cycle lists, and the
                            larger C-search ranges as evidence (each C cycle is checked in C);
  luo_she_exceptions.json   prime powers 8 <= q <= 18,888,871 where the per-q inequality of
                            Luo and She (arXiv:2610.06289), phi(q-1) >= 3 W(q-1) sqrt(q) + 2 with
                            W = 2^omega(q-1), fails (integer test (phi-2)^2 >= 9 W^2 q).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "result.json"
EXCEPTIONS = HERE / "luo_she_exceptions.json"
LUO_SHE_BOUND = 18_888_871

# ranges re-checked by verify.py (pure Python) and searched in C
VERIFY_RANGES = {"F": (4, 500), "S": (7, 10000), "D": (7, 10000), "H": (7, 10000), "K": (7, 10000)}
EVIDENCE_RANGES = {"F": (4, 5000), "S": (7, 200_000), "D": (7, 200_000), "H": (7, 100_000), "K": (7, 100_000)}
QUICK_RANGES = {"F": (4, 60), "S": (7, 400), "D": (7, 400), "H": (7, 400), "K": (7, 400)}


def build(tmp: Path) -> Path:
    exe = tmp / "cycles"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "cycles.c")], check=True)
    return exe


def run_family(exe: Path, fam: str, lo: int, hi: int) -> dict:
    t0 = time.time()
    out = subprocess.run([str(exe), fam, str(lo), str(hi)], check=True, capture_output=True, text=True).stdout
    secs = round(time.time() - t0)
    none, unresolved = [], []
    for line in out.splitlines():
        m = re.match(r"(?:q|p)=(\d+)(?: a0=(\d+))? (NONE|UNRESOLVED)", line)
        if m:
            key = [int(m[1]), int(m[2])] if fam == "F" else int(m[1])
            (none if m[3] == "NONE" else unresolved).append(key)
    summ = dict(re.findall(r"(\w+)=(\d+)", out.splitlines()[-1]))
    return {"lo": lo, "hi": hi, "instances": int(summ["instances"]), "found": int(summ["found"]),
            "no_cycle": none, "unresolved": unresolved, "seconds": secs}


def luo_she_exceptions(bound: int = LUO_SHE_BOUND) -> list[int]:
    import numpy as np

    spf = np.zeros(bound + 1, dtype=np.int32)
    for i in range(2, int(bound**0.5) + 1):
        if spf[i] == 0:
            blk = spf[i * i::i]
            blk[blk == 0] = i
    idx = np.arange(bound + 1, dtype=np.int32)
    isp = spf == 0
    isp[:2] = False
    primes = np.nonzero(isp)[0]
    phi = np.arange(bound + 1, dtype=np.int64)
    om = np.zeros(bound + 1, dtype=np.int64)
    for p in primes:
        phi[p::p] -= phi[p::p] // p
        om[p::p] += 1
    ispp = isp.copy()
    for p in primes[primes * primes <= bound]:
        x = int(p) * int(p)
        while x <= bound:
            ispp[x] = True
            x *= int(p)
    q = idx[ispp].astype(np.int64)
    q = q[q >= 8]
    f, w = phi[q - 1], 2 ** om[q - 1]
    ok = (f - 2 >= 0) & ((f - 2) ** 2 >= 9 * w * w * q)
    return [int(x) for x in q[~ok]]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    quick = "--quick" in args
    with tempfile.TemporaryDirectory() as tmp:
        exe = build(Path(tmp))
        evid = {f: run_family(exe, f, *(QUICK_RANGES if quick else EVIDENCE_RANGES)[f]) for f in "FSDHK"}
    ver = QUICK_RANGES if quick else VERIFY_RANGES
    fams = {}
    for f, (lo, hi) in ver.items():
        e = evid[f]
        assert not e["unresolved"], (f, e["unresolved"])
        keep = [x for x in e["no_cycle"] if lo <= (x[0] if f == "F" else x) <= hi]
        fams[f] = {"lo": lo, "hi": hi, "no_cycle": keep}
    rec = {
        "counterexample_conj_3_10": {"q": 11, "a0": 2},
        "families": fams,
        "search_evidence": evid,
        "note": "families: re-checked by verify.py; search_evidence: C search, each cycle checked in C",
    }
    if quick:
        print(json.dumps(rec)[:2000])
        return 0
    RESULT.write_text(json.dumps(rec, indent=1) + "\n")
    exc = luo_she_exceptions()
    EXCEPTIONS.write_text(json.dumps({"bound": LUO_SHE_BOUND, "count": len(exc), "max": max(exc),
                                      "q": exc}) + "\n")
    print({f: (e["lo"], e["hi"], e["found"], e["no_cycle"][:20], e["seconds"]) for f, e in evid.items()})
    print("Luo-She exceptional set:", len(exc), "max", max(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
