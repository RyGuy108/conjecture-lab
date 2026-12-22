"""Review checker (account D): identifying codes in F_2^n, discriminating codes, linear codes.

Run from the repo root:
    python3 docs/review-d/hypercube_identifying_codes_check.py [result.json]
Integers only. The exhaustive linear search is in the C file of the same stem (needs cc).
"""

import json
import subprocess
import sys
import tempfile
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parents[1] / "problems/hypercube_identifying_codes/result.json"


def ball_offsets(n, r):
    return [sum(1 << i for i in s) for k in range(r + 1) for s in combinations(range(n), k)]


def signatures(n, r, words):
    """sig[x] has bit i set when words[i] is within distance r of x (built from the codewords)."""
    sig = [0] * (1 << n)
    offs = ball_offsets(n, r)
    for i, c in enumerate(words):
        for e in offs:
            sig[c ^ e] |= 1 << i
    return sig


def identifying(n, r, words):
    sig = signatures(n, r, words)
    return all(sig) and len(set(sig)) == len(sig)


def discriminating(n, r, words):
    """Charon et al.: even-weight words whose r-balls cover and separate the odd-weight words."""
    if any(w.bit_count() % 2 for w in words):
        return False
    sig = signatures(n, r, words)
    odd = [sig[x] for x in range(1 << n) if x.bit_count() % 2]
    return all(odd) and len(set(odd)) == len(odd)


def translation_stabilizer(words):
    s = set(words)
    return [v for v in (words[0] ^ w for w in words) if {w ^ v for w in s} == s]


def is_linear(words):
    s = set(words)
    return 0 in s and all(a ^ b in s for a in s for b in s)


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    codes = json.loads(path.read_text())["codes"]
    bad = 0
    for e in codes:
        n, r, w = e["n"], e["r"], e["words"]
        ok = len(set(w)) == len(w) and all(0 <= x < 1 << n for x in w) and identifying(n, r, w)
        bad += not ok
        removable = sum(identifying(n, r, w[:i] + w[i + 1 :]) for i in range(len(w)))
        print(f"M_{r}({n}) <= {len(w)}: identifying={ok} linear={is_linear(w)} "
              f"translations={len(translation_stabilizer(w))} removable_words={removable}")
        if r % 2 and ok:
            ext = [x | ((x.bit_count() & 1) << n) for x in w]
            d = discriminating(n + 1, r, ext)
            bad += not d
            print(f"   D_{r}({n + 1}) <= {len(ext)}: parity extension discriminating={d}")

    print("exhaustive linear codes (parity-check side):")
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "lin"
        src = HERE / "hypercube_identifying_codes_check.c"
        subprocess.run(["cc", "-O2", "-o", str(exe), str(src)], check=True)
        # (n, r, k, expect_any). A superset of an identifying code is identifying, so "none at
        # dimension k" also excludes every smaller dimension.
        cases = [(11, 5, 4, False), (9, 4, 3, False), (11, 2, 6, False), (12, 2, 7, False),
                 (9, 4, 4, True), (9, 3, 4, True), (10, 4, 4, True), (10, 5, 4, True)]
        for n, r, k, expect in cases:
            out = subprocess.run([str(exe), str(n), str(r), str(k)], check=True,
                                 capture_output=True, text=True).stdout.strip()
            found = int(out.split("identifying=")[1].split()[0])
            print("  " + out, flush=True)
            if (found > 0) != expect:
                print("   UNEXPECTED")
                bad += 1
    print("FAIL" if bad else "OK")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
