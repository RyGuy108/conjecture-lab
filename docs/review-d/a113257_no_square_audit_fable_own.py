"""Audit driver (account D, 2027-01-01), own code, for a113257_sieve.c and a113257_cert.c.

    python3 a113257_no_square_audit_fable_own.py STEP CHECKOUT
Steps: exact | cert | certfull | tables | variants | sieve | sieve11
Everything is compiled into this output folder; the checkout is only read.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent
MODULI = "64 729 25 49 11 13 17 19 23 29 31 37 41 43 47 53 59 61 67 71 73 79 83 89 97 101 103 107 109 113 127 131".split()
PRIMES_199 = [str(p) for p in range(11, 200) if all(p % d for d in range(2, int(p**0.5) + 1))]
MODULI11 = ["64", "729", "25", "49"] + PRIMES_199


def sh(cmd: list[str], check: bool = True) -> tuple[str, float, int]:
    t = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    if check and p.returncode != 0:
        raise SystemExit(f"{cmd[:3]} failed: {p.stderr[-400:]}")
    return p.stdout, time.time() - t, p.returncode


def build(co: Path) -> dict[str, Path]:
    d = co / "problems/a113257_no_square"
    exe = {"cert": OUT / "bin_a113257_cert", "sieve": OUT / "bin_a113257_sieve", "own": OUT / "bin_a113257_own"}
    sh(["cc", "-O2", "-o", str(exe["cert"]), str(d / "a113257_cert.c")])
    sh(["cc", "-O2", "-o", str(exe["sieve"]), str(d / "a113257_sieve.c")])
    sh(["cc", "-O2", f'-DSIEVE_PATH="{d / "a113257_sieve.c"}"', "-o", str(exe["own"]), str(OUT / "a113257_no_square_audit_fable_own.c")])
    return exe


def a_exact(n: int) -> int:
    return sum((i * i) ** ((n - i + 1) ** 2) for i in range(1, n + 1))


def a_mod(n: int, m: int) -> int:
    return sum(pow(i * i, (n - i + 1) ** 2, m) for i in range(1, n + 1)) % m


def odd_primes(limit: int) -> list[int]:
    return [p for p in range(3, limit, 2) if all(p % d for d in range(3, int(p**0.5) + 1, 2))]


def first_cert(n: int, qmax: int, exact: int | None = None) -> tuple[int, int]:
    for m in [4] + odd_primes(qmax):
        r = exact % m if exact is not None else a_mod(n, m)
        if r not in {y * y % m for y in range(m)}:
            return m, r
    return 0, 0


def step_exact() -> None:
    t = time.time()
    sq = []
    for n in range(1, 71):
        v = a_exact(n)
        if math.isqrt(v) ** 2 == v:
            sq.append(n)
    print(f"exact a(n), n = 1..70, from the definition: squares at n = {sq} (a(1..4) = {[a_exact(n) for n in range(1, 5)]}) ({time.time() - t:.0f} s)")


def step_cert(co: Path) -> None:
    exe = build(co)
    N = 1500
    out, dt, _ = sh([str(exe["cert"]), "2", str(N), "2000"])
    rows = [tuple(int(x) for x in ln.split()) for ln in out.splitlines()]
    assert [r[0] for r in rows] == list(range(2, N + 1))
    t = time.time()
    bad = 0
    for n, m, r in rows:
        ex = a_exact(n) if n <= 60 else None
        if (m, r) != first_cert(n, 2000, ex):
            bad += 1
    print(f"a113257_cert 2..{N} ({dt:.1f} s) against the definition (exact integers to n = 60, then full exponents mod m; squares mod m by listing): differences {bad} ({time.time() - t:.0f} s)")
    # a planted square must come out as "n 0 0": n = 1 is the only square, and the program accepts LO = 1
    out1, _, _ = sh([str(exe["cert"]), "1", "1", "2000"])
    print(f"a113257_cert on n = 1 (a(1) = 1 is a square): prints {out1.strip()!r} (must be '1 0 0')")


def step_certfull(co: Path) -> None:
    exe = build(co)
    rec = json.loads((co / "problems/a113257_no_square/result.json").read_text())
    lo, hi = rec["claim_no_square"]
    out, dt, _ = sh([str(exe["own"]), "cert", str(lo), str(hi), "2000"])
    own = [tuple(int(x) for x in ln.split()) for ln in out.splitlines()]
    recd = [(lo + j, m, r) for j, (m, r) in enumerate(zip(rec["m"], rec["r"]))]
    print(f"own first-modulus certificates for n = {lo}..{hi} ({dt:.1f} s): equal to result.json (m and r, {len(recd)} entries): {own == recd}")
    out2, dt2, _ = sh([str(exe["cert"]), str(lo), str(hi), "2000"])
    fold = [tuple(int(x) for x in ln.split()) for ln in out2.splitlines()]
    hist: dict[int, int] = {}
    for _, m, _ in fold:
        hist[m] = hist.get(m, 0) + 1
    print(f"a113257_cert {lo}..{hi} here ({dt2:.1f} s): equal to result.json: {fold == recd}; equal to own: {fold == own}; moduli used: 4:{hist[4]}, 3:{hist[3]}, 5:{hist[5]}, 7:{hist[7]}, 11:{hist[11]}, 13:{hist[13]}, largest {max(hist)}")


def step_tables(co: Path) -> None:
    exe = build(co)
    ms = MODULI + [p for p in PRIMES_199 if p not in MODULI] + ["4", "8", "9", "27", "121", "169", "3", "5", "7"]
    out, dt, rc = sh([str(exe["own"]), "tables", "1500", *ms], check=False)
    print(out.strip())
    print(f"tables: {len(ms)} moduli, {dt:.0f} s, exit code {rc}")


def step_variants(co: Path) -> None:
    d = co / "problems/a113257_no_square"
    text = (d / "a113257_sieve.c").read_text()
    vs = [
        ("K forced to 1 (small exponents of bases divisible by p wrong)", "u64 K = 1; while (2 * K * K < t) K++;", "u64 K = 1;"),
        ("period taken as P instead of P*m/g", "u64 T = P * (m / g);", "u64 T = P;"),
        ("0 not counted as a square", "for (u64 y = 0; y < m; y++) sq[y * y % m] = 1;", "for (u64 y = 1; y < m; y++) sq[y * y % m] = 1; sq[0] = 0;"),
        ("exponent period e taken too small", "if (ok) { e = d; break; }", "if (ok || d > 1) { e = d; break; }"),
    ]
    for what, old, new in vs:
        assert text.count(old) == 1, old
        vp = OUT / "variant_a113257_sieve.c"
        vp.write_text(text.replace(old, new))
        exe = OUT / "bin_a113257_own_variant"
        sh(["cc", "-O2", f'-DSIEVE_PATH="{vp}"', "-o", str(exe), str(OUT / "a113257_no_square_audit_fable_own.c")])
        out, dt, rc = sh([str(exe), "tables", "300", "64", "729", "25", "49", "11", "13", "17", "131"], check=False)
        nbad = sum(1 for ln in out.splitlines() if ln.startswith("m ") and (" table!=own 0 " not in ln or " period failures 0 " not in ln))
        print(f"wrong variant of a113257_sieve.c ({what}): moduli with a difference {nbad} of 8, exit code {rc} (must be non-zero)")
        vp.unlink()
    text = (d / "a113257_cert.c").read_text()
    vs = [
        ("exponent reduced mod q instead of q - 1", "uint64_t k = (n - i + 1) % (q - 1);\n        uint64_t e = k * k % (q - 1);", "uint64_t k = (n - i + 1) % q;\n        uint64_t e = k * k % q;"),
        ("the count of odd i off by one", "uint64_t m4 = ((n + 1) / 2) % 4;", "uint64_t m4 = (n / 2) % 4;"),
        ("residue 0 taken as a non-square", "return r != 0 && powmod(r, (q - 1) / 2, q) == q - 1;", "return r == 0 || powmod(r, (q - 1) / 2, q) == q - 1;"),
    ]
    for what, old, new in vs:
        assert text.count(old) == 1, old
        vp = OUT / "variant_a113257_cert.c"
        vp.write_text(text.replace(old, new))
        exe = OUT / "bin_a113257_cert_variant"
        sh(["cc", "-O2", "-o", str(exe), str(vp)])
        out, _, _ = sh([str(exe), "2", "400", "2000"])
        bad = 0
        for ln in out.splitlines():
            n, m, r = (int(x) for x in ln.split())
            if (m, r) != first_cert(n, 2000):
                bad += 1
        print(f"wrong variant of a113257_cert.c ({what}): lines that differ from the definition for n = 2..400: {bad} (must be > 0)")
        vp.unlink()


def step_sieve(co: Path) -> None:
    exe = build(co)
    out, dt, rc = sh([str(exe["sieve"]), "2", "10000000000", *MODULI], check=False)
    print(f"folder sieve [2, 10^10], 32 moduli ({dt:.0f} s, exit {rc}): {out.strip().splitlines()[-1]}")
    cut = MODULI.index("67") + 1
    out, dt, rc = sh([str(exe["sieve"]), "2", "10000000000", *MODULI[:cut]], check=False)
    lines = out.strip().splitlines()
    print(f"folder sieve [2, 10^10], moduli up to 67 ({dt:.0f} s, exit {rc}): {lines[-1]}; first: {[ln.split()[1] for ln in lines if ln.startswith('survivor')][:3]}")
    out, dt, rc = sh([str(exe["own"]), "sieve", "2", "10000000000", str(cut), *MODULI], check=False)
    print(f"own sieve ({dt:.0f} s, exit {rc}): {out.strip()}")
    out, dt, rc = sh([str(exe["sieve"]), "1", "1000", *MODULI], check=False)
    print(f"folder sieve started at n = 1 (a(1) = 1 is a square): exit {rc}, output {out.strip().splitlines()[-3:]}")


def step_sieve11(co: Path) -> None:
    exe = build(co)
    out, dt, rc = sh([str(exe["sieve"]), "10000000001", "100000000000", *MODULI11], check=False)
    print(f"folder sieve [10^10 + 1, 10^11], {len(MODULI11)} moduli ({dt:.0f} s, exit {rc}): {out.strip().splitlines()[-1]}")
    out, dt, rc = sh([str(exe["own"]), "sieve", "10000000001", "100000000000", "19", *MODULI11], check=False)
    print(f"own sieve ({dt:.0f} s, exit {rc}): {out.strip()}")


def main() -> int:
    step, co = sys.argv[1], Path(sys.argv[2])
    {"exact": lambda c: step_exact(), "cert": step_cert, "certfull": step_certfull, "tables": step_tables,
     "variants": step_variants, "sieve": step_sieve, "sieve11": step_sieve11}[step](co)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
