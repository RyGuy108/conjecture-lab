"""Search: complete lists of total-collapse primes (OEIS A401667, A400024, A400025, A402158).

    python3 problems/total_collapse_primes/search.py HI [OUTDIR] [FAMILIES]
    python3 problems/total_collapse_primes/search.py --assemble DIR   # from saved tc runs
    python3 problems/total_collapse_primes/search.py --controls

Compiles tc.c (gcc -O2 -march=native), runs it over the primes 5 <= p <= HI for each family
(FAMILIES: comma list of 1, 2, 3, 7; default all) and writes, in OUTDIR (default: this folder),
codes_<oeis>.xz (one code byte per prime, lzma) and result.json (terms, escapes, hashes), the
input of verify.py. Codes: 0 term (full traversal), 1 QR/basin lemma, c in 2..254 the orbit of
x = c closes a cycle avoiding A, 255 the same with the start in "escapes". The primes 2 and 3 are
added to the terms by direct traversal (A400024 and A400025 are defined for every prime).
--controls writes the verify.py controls (hi = 20000, codes inline) under controls/verify/.
--assemble reads DIR/codesF.bin, DIR/outF.txt and DIR/errF.txt (F = 1, 2, 3, 7, those present;
the range is read from the statistics line "[5,HI]") written by running tc by hand
(tc FAM 5 HI DIR/codesFAM.bin > DIR/outFAM.txt) and writes the files into this folder.
"""

from __future__ import annotations

import hashlib
import json
import lzma
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "tc.c"
EXE = Path("/tmp/total_collapse_tc")
FAMS = {1: "A401667", 2: "A400024", 3: "A400025", 7: "A402158"}


def build() -> Path:
    subprocess.run(["gcc", "-O2", "-march=native", "-o", str(EXE), str(SRC), "-lm"], check=True)
    return EXE


def parse(stdout: str) -> tuple[list[int], list[list[int]]]:
    terms, escapes = [], []
    for line in stdout.splitlines():
        f = line.split()
        if f and f[0] == "T":
            terms.append(int(f[1]))
        elif f and f[0] == "E":
            escapes.append([int(f[1]), int(f[2])])
    return terms, escapes


def run(fam: int, lo: int, hi: int, workdir: Path) -> tuple[bytes, list[int], list[list[int]], str]:
    """Run tc for one family; return (codes, terms >= lo, escapes, stderr statistics)."""
    codefile = workdir / f"tc_codes_{fam}.bin"
    res = subprocess.run([str(EXE), str(fam), str(lo), str(hi), str(codefile)],
                         capture_output=True, text=True, check=True)
    terms, escapes = parse(res.stdout)
    codes = codefile.read_bytes()
    codefile.unlink()
    return codes, terms, escapes, res.stderr


def small_terms(fam: int) -> list[int]:
    """Terms among 2, 3 by direct traversal (A401667 starts at 5)."""
    if fam == 1:
        return []
    out = []
    for p in (2, 3):
        if fam == 2:
            def f(x: int, p: int = p) -> int:
                v = (x * x - 2) % p
                v = (v * v - 2) % p
                v = (v * v - 2) % p
                return v * v % p
            target = 1 % p
        elif fam == 3:
            def f(x: int, p: int = p) -> int:
                v = x * (x * x - 3) % p
                v = v * (v * v - 3) % p
                return v * v % p
            target = 0
        else:
            def f(z: int, p: int = p) -> int:
                s = 0
                for c in (1, 5, 6, -2, -4, 2, 9, -1):
                    s = s * z + c
                return ((z + 2) * s + z) % p
            target = (-2) % p
        ok = True
        for x in range(p):
            seen = set()
            while x != target and x not in seen:
                seen.add(x)
                x = f(x)
            ok &= x == target
        if ok:
            out.append(p)
    return out


def record(fam: int, hi: int, codes: bytes, terms: list[int], escapes: list, outdir: Path) -> dict:
    name = FAMS[fam]
    blob = lzma.compress(codes, preset=9 | lzma.PRESET_EXTREME)
    fname = f"codes_{name}.xz"
    (outdir / fname).write_bytes(blob)
    return {"oeis": name, "lo": 5, "hi": hi, "terms": small_terms(fam) + terms, "escapes": escapes,
            "codes_file": fname, "codes_sha256": hashlib.sha256(blob).hexdigest()}


def inline(fam: int, hi: int, codes: bytes, terms: list[int], escapes: list) -> dict:
    import base64
    blob = lzma.compress(bytes(codes), preset=9)
    return {"oeis": FAMS[fam], "lo": 5, "hi": hi, "terms": small_terms(fam) + terms,
            "escapes": escapes, "codes_b64": base64.b64encode(blob).decode()}


def write_controls(hi: int = 20000) -> None:
    """Good: all families to hi. Bad: near misses a buggy check would accept."""
    import tempfile
    build()
    base = HERE / "controls" / "verify"
    (base / "good").mkdir(parents=True, exist_ok=True)
    (base / "bad").mkdir(parents=True, exist_ok=True)
    runs = {}
    with tempfile.TemporaryDirectory() as tmp:
        for fam in FAMS:
            runs[fam] = run(fam, 5, hi, Path(tmp))[:3]

    def dump(path: Path, fams: list[dict], text: str | None = None) -> None:
        path.write_text(text if text is not None else json.dumps({"families": fams}, indent=1) + "\n")

    good = [inline(f, hi, *runs[f]) for f in FAMS]
    dump(base / "good" / "all_families_to_20000.json", good)
    primes = [n for n in range(5, hi + 1) if all(n % d for d in range(2, int(n ** 0.5) + 1))]
    c1, t1, e1 = runs[1]
    c2, t2, e2 = runs[2]

    def with_codes(fam: int, codes: bytes, terms=None, escapes=None, **kw) -> list[dict]:
        out = []
        for f in FAMS:
            c, t, e = runs[f]
            if f == fam:
                c, t, e = codes, t if terms is None else terms, e if escapes is None else escapes
            rec = inline(f, hi, c, t, e)
            if f == fam:
                rec.update(kw)
            out.append(rec)
        return out

    # a term (401 for A401667) dropped and given an orbit code
    k = primes.index(401)
    c = bytearray(c1); c[k] = 4
    dump(base / "bad" / "term_401_dropped.json", with_codes(1, bytes(c), [t for t in t1 if t != 401]))
    # an orbit certificate replaced by one that enters A (x = 2: K(2) = -1)
    k = next(i for i, b in enumerate(c1) if b == 4 and primes[i] > 1000)
    c = bytearray(c1); c[k] = 2
    dump(base / "bad" / "orbit_cert_enters_A.json", with_codes(1, bytes(c)))
    # a lemma code at a prime where no lemma applies
    k = next(i for i, b in enumerate(c2) if b == 2 and primes[i] > 1000)
    c = bytearray(c2); c[k] = 1
    dump(base / "bad" / "false_lemma_code.json", with_codes(2, bytes(c)))
    # a lemma code for A402158 at a prime where P has no root in GF(p)
    c7 = runs[7][0]
    k = next(i for i, b in enumerate(c7) if b == 2 and primes[i] > 2000)
    c = bytearray(c7); c[k] = 1
    dump(base / "bad" / "false_lemma_A402158.json", with_codes(7, bytes(c)))
    # a non-term claimed as a term (code 0)
    k = next(i for i, b in enumerate(c2) if b == 2 and primes[i] > 5000)
    c = bytearray(c2); c[k] = 0
    dump(base / "bad" / "nonterm_claimed.json", with_codes(2, bytes(c), sorted(t2 + [primes[k]])))
    # the last code missing
    dump(base / "bad" / "truncated_codes.json", with_codes(1, c1[:-1], hi=hi))
    # hi raised past the primes the codes cover
    dump(base / "bad" / "overclaimed_hi.json", with_codes(2, c2, hi=hi + 100))
    # an escape certificate with a wrong start (the cycle of x = 1 is A itself)
    c3, t3, e3 = runs[3]
    if e3:
        dump(base / "bad" / "bad_escape_start.json", with_codes(3, c3, escapes=[[e3[0][0], 0]] + e3[1:]))
    # a float
    text = json.dumps({"families": good}, indent=1).replace('"hi": 20000', '"hi": 20000.0', 1)
    dump(base / "bad" / "float_hi.json", [], text)


def main(argv: list[str]) -> int:
    if argv and argv[0] == "--controls":
        write_controls()
        return 0
    if argv and argv[0] == "--assemble":
        src = Path(argv[1])
        records = []
        for fam in FAMS:
            if not (src / f"codes{fam}.bin").exists():
                continue
            stats = (src / f"err{fam}.txt").read_text()
            lo, hi = (int(v) for v in stats.split("[", 1)[1].split("]", 1)[0].split(","))
            assert lo == 5
            terms, escapes = parse((src / f"out{fam}.txt").read_text())
            records.append(record(fam, hi, (src / f"codes{fam}.bin").read_bytes(), terms, escapes, HERE))
        (HERE / "result.json").write_text(json.dumps({"families": records}, indent=1) + "\n")
        return 0
    hi = int(argv[0])
    outdir = Path(argv[1]) if len(argv) > 1 else HERE
    fams = [int(x) for x in argv[2].split(",")] if len(argv) > 2 else list(FAMS)
    build()
    records = []
    for fam in fams:
        t0 = time.time()
        codes, terms, escapes, stats = run(fam, 5, hi, outdir)
        print(stats.strip(), f"({time.time() - t0:.0f} s)")
        records.append(record(fam, hi, codes, terms, escapes, outdir))
        print(FAMS[fam], records[-1]["terms"])
    (outdir / "result.json").write_text(json.dumps({"families": records}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
