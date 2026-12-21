"""Search for OEIS A083753 terms (smallest palindrome with exactly n divisors), 46 <= n <= 100.

Run from the repo root:
    python3 problems/a083753_palindrome_divisors/search.py run [paltau|palmod|palsq ...]  # -> data/
    python3 problems/a083753_palindrome_divisors/search.py collect   # data/ -> result.json

`run` compiles three C programs (gcc -O2) into a temporary directory and writes their raw
output to data/:
  paltau.c  every palindrome of 1..14 digits, factored; least palindrome per (length, tau)
  palmod.c  every palindrome of a given length divisible by q^e (meet in the middle), factored
  palsq.c   every palindromic square below 10^32, with tau
  palsq2.c  every palindromic square with 33..40 digits (both-ends search; roots factored here)
  palpow.c  every palindromic 6th power below 10^SIXTH_L (for n = 49, 91, whose shapes are 6th powers)
`collect` reads data/, takes for each n the least palindrome found with tau = n, and records
how verify.py should re-check its minimality ("shape" for even n, "squares" for odd n with a
value below 10^14, "c_squares" for larger odd values, which rest on palsq.c alone).
Minimality of a structured (palmod) value holds only because every palindrome with tau = n is
divisible by q^e for some prime q (STATEMENT.md, shape lemma) and every such q with q^e below
the value is in RUNS; collect checks that coverage before using a palmod value.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"
TARGETS = list(range(46, 101))
EXHAUSTIVE_L = 14  # paltau covers all palindromes with <= 14 digits
SQUARE_L = 32  # palsq covers all palindromic squares below 10^32
SQUARE2_L = 40  # palsq2 covers all palindromic squares with 33..40 digits
SIXTH_L = 96  # palpow (k = 6) covers all palindromic 6th powers below 10^96
BFILE_L = 45  # data/a002779_b951_1940.txt: the A002779 b-file's squares with 39..45 digits
# (q, e, Lmin, Lmax): every palindrome of 15..Lmax digits divisible by q^e
RUNS = [
    (2, 22, 15, 17), (3, 22, 15, 17), (5, 22, 15, 17),
    (2, 30, 15, 26), (3, 30, 15, 19), (3, 36, 15, 23),
    (2, 40, 15, 32), (3, 40, 15, 27), (3, 42, 15, 29), (3, 46, 15, 31),
]
# n -> e: every P with tau(P) = n is divisible by q^e for some prime q (n = 2p or 4p, e = p - 1)
FORCED = {46: 22, 58: 28, 62: 30, 74: 36, 76: 18, 82: 40, 86: 42, 92: 22, 94: 46}


def build(tmp: Path) -> dict[str, Path]:
    out = {}
    for name in ("paltau", "palmod", "palsq", "palsq2", "palpow"):
        exe = tmp / name
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / f"{name}.c"), "-lm"], check=True)
        out[name] = exe
    return out


def run(stages: list[str]) -> int:
    DATA.mkdir(exist_ok=True)
    stages = stages or ["paltau", "palmod", "palsq", "palsq2", "palpow"]
    with tempfile.TemporaryDirectory() as t:
        exe = build(Path(t))
        if "paltau" in stages:
            with open(DATA / f"paltau_L1_{EXHAUSTIVE_L}.txt", "w") as f:
                subprocess.run([str(exe["paltau"]), "1", str(EXHAUSTIVE_L)], stdout=f, check=True)
        for q, e, a, b in RUNS if "palmod" in stages else []:
            with open(DATA / f"palmod_q{q}_e{e}_L{a}_{b}.txt", "w") as f:
                tg = [str(n) for n in TARGETS]
                subprocess.run([str(exe["palmod"]), str(q), str(e), str(a), str(b), *tg], stdout=f, check=True)
        if "palsq" in stages:
            with open(DATA / f"palsq_L1_{SQUARE_L}.txt", "w") as f:
                subprocess.run([str(exe["palsq"]), "1", str(SQUARE_L)], stdout=f, check=True)
        if "palsq2" in stages:
            with open(DATA / f"palsq2_L{SQUARE_L + 1}_{SQUARE2_L}.txt", "w") as f:
                subprocess.run([str(exe["palsq2"]), str(SQUARE_L + 1), str(SQUARE2_L)], stdout=f, check=True)
        if "palpow" in stages and SIXTH_L:
            with open(DATA / f"palpow_k6_L1_{SIXTH_L}.txt", "w") as f:
                subprocess.run([str(exe["palpow"]), "6", "1", str(SIXTH_L)], stdout=f, check=True)
    return 0


def factor(n: int) -> dict[int, int]:
    """Prime factorisation (trial division, then Pollard rho with Miller-Rabin; n < 10^24)."""
    f: dict[int, int] = {}
    d = 2
    while d < 10**4 and d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if probable_prime(m):
            f[m] = f.get(m, 0) + 1
            continue
        c = 1
        while True:
            x = y = 2
            g = 1
            while g == 1:
                x = (x * x + c) % m
                y = (y * y + c) % m
                y = (y * y + c) % m
                g = math.gcd(abs(x - y), m)
            if g != m:
                break
            c += 1
        stack += [g, m // g]
    return f


def probable_prime(n: int) -> bool:
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def square_taus() -> dict[int, int]:
    """tau(x^2) -> least palindromic square x^2 with that tau, over palsq2's range."""
    best: dict[int, int] = {}
    for line in (DATA / f"palsq2_L{SQUARE_L + 1}_{SQUARE2_L}.txt").read_text().split("\n"):
        w = line.split()
        if w and w[0] == "sq":
            t = 1
            for e in factor(int(w[2])).values():
                t *= 2 * e + 1
            best.setdefault(t, int(w[3]))
            best[t] = min(best[t], int(w[3]))
    return best


def collect() -> int:
    best: dict[int, int] = {}

    def offer(n: int, p: int) -> None:
        if 46 <= n <= 100 and (n not in best or p < best[n]):
            best[n] = p

    for line in (DATA / f"paltau_L1_{EXHAUSTIVE_L}.txt").read_text().split("\n"):
        w = line.split()
        if len(w) == 3 and w[0] != "count":
            offer(int(w[1]), int(w[2]))
    exhaustive = dict(best)
    for line in (DATA / f"palsq_L1_{SQUARE_L}.txt").read_text().split("\n"):
        w = line.split()
        if w and w[0] == "sq":
            offer(int(w[4]), int(w[3]))
    for t, p in square_taus().items():
        offer(t, p)
    for q, e, a, b in RUNS:
        txt = (DATA / f"palmod_q{q}_e{e}_L{a}_{b}.txt").read_text()
        for line in txt.split("\n"):
            w = line.split()
            if w and w[0] == "hit":
                offer(int(w[2]), int(w[3]))
            if w and w[0] == "count":
                assert w[3] == "0", f"unfactored candidates: {line}"
    terms = []
    for n in sorted(best):
        p = best[n]
        if n not in exhaustive and n % 2 == 0:
            e = FORCED[n]
            for q in (2, 3, 5, 7, 11, 13):  # every prime q with q^e <= p must be covered
                if q**e > p:
                    break
                cov = [r for r in RUNS if r[0] == q and r[1] <= e and r[3] >= len(str(p))]
                assert cov, f"n={n}: q={q} not covered up to {len(str(p))} digits"
        if n % 2 == 0:
            how = "shape"
        else:  # odd n: a square; re-scan roots in Python only when that is cheap
            how = "squares" if p < 10**14 else "c_squares"
        terms.append({"n": n, "a": p, "min": how})
    open_odd = [n for n in TARGETS if n % 2 == 1 and n not in best and not probable_prime(n)]
    bounds = [{"n": n, "below": 10**SQUARE2_L, "min": "c_squares"} for n in open_odd]
    bounds += [{"n": n, "below": 10**BFILE_L, "min": "bfile_squares"} for n in open_odd]
    if SIXTH_L:
        bounds += [{"n": n, "below": 10**SIXTH_L, "min": "c_sixth_powers"} for n in (49, 91) if n in open_odd]
    out = {"sequence": "A083753", "c_exhaustive_below": 10**EXHAUSTIVE_L,
           "c_squares_below": 10**SQUARE2_L, "terms": terms, "bounds": bounds}
    if SIXTH_L:
        out["c_sixth_powers_below"] = 10**SIXTH_L
    (HERE / "result.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"{len(terms)} terms: " + ", ".join(f"{t['n']}:{t['a']}" for t in terms))
    print(f"open odd n (no square below 10^{SQUARE2_L}): {open_odd}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["run"]:
        return run(args[1:])
    if args == ["collect"]:
        return collect()
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
