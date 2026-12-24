"""Independently re-check recorded digit sums of Fermat numbers (OEIS A108301).

a(n) = sum of the decimal digits of F_n = 2^(2^n) + 1 (formal-conjectures `OeisA108301.a`).

    python3 problems/fermat_digit_sum_prime/verify.py [PATH]   # default: result.json

Input JSON: {"terms": [{"n", "digits", "a", "prime", "factor"}, ...], optional
"claim_no_prime": [lo, hi] (every n in lo..hi listed, every a(n) composite) and optional
"claim_witness": n (a(n) prime, n > 11). For each term the decimal expansion is recomputed with
CPython's int -> str (search.py uses GMP's mpz_get_str, a different implementation), its length,
leading digit, last 30 digits (against F_n mod 10^30) and residue mod 9 are cross-checked, and for
n <= 22 the string is converted back and compared with F_n. Primality: trial division up to
isqrt(a); compositeness: the recorded factor f with 1 < f < a, f | a. Exact integers only.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"n", "digits", "a", "prime", "factor"}


def is_int(v: object) -> bool:
    return type(v) is int


def is_prime(m: int) -> bool:
    if m < 2:
        return False
    for d in range(2, math.isqrt(m) + 1):
        if m % d == 0:
            return False
    return True


def check_term(t: object) -> str | None:
    if not isinstance(t, dict) or set(t) != KEYS:
        return f"bad term record {t!r}"
    n, digits, a, prime, factor = (t[k] for k in ("n", "digits", "a", "prime", "factor"))
    if not (is_int(n) and is_int(digits) and is_int(a) and is_int(factor) and type(prime) is bool):
        return f"non-integer field in {t!r}"
    if not 0 <= n <= 40:
        return f"n = {n} out of range"
    x = (1 << (1 << n)) + 1
    s = str(x)
    if len(s) != digits or s[0] == "0":
        return f"n = {n}: digit count {len(s)} != recorded {digits}"
    tail = 10**30
    if int(s[-30:]) != x % tail:
        return f"n = {n}: last digits do not match F_n mod 10^30"
    b = s.encode()
    total = sum(d * b.count(bytes([48 + d])) for d in range(1, 10))
    if len(b) != sum(b.count(bytes([48 + d])) for d in range(10)):
        return f"n = {n}: non-digit character in the expansion"
    if total != a:
        return f"n = {n}: digit sum {total} != recorded {a}"
    if (a - x) % 9 != 0:
        return f"n = {n}: digit sum not congruent to F_n mod 9"
    if n <= 22 and int(s) != x:
        return f"n = {n}: round trip failed"
    if prime:
        if factor != a or not is_prime(a):
            return f"n = {n}: a = {a} recorded prime but is not"
    else:
        if not (1 < factor < a and a % factor == 0):
            return f"n = {n}: recorded factor {factor} does not show a = {a} composite"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    sys.set_int_max_str_digits(0)
    try:
        data = json.loads(path.read_text())
        terms = data["terms"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"FAIL: cannot read {path}: {e}", file=sys.stderr)
        return 1
    if not isinstance(terms, list) or not terms:
        print("FAIL: no terms", file=sys.stderr)
        return 1
    byn: dict[int, dict] = {}
    for t in terms:
        err = check_term(t)
        if err:
            print(f"FAIL: {err}", file=sys.stderr)
            return 1
        if t["n"] in byn:
            print(f"FAIL: duplicate n = {t['n']}", file=sys.stderr)
            return 1
        byn[t["n"]] = t
    if "claim_no_prime" in data:
        rng = data["claim_no_prime"]
        if not (isinstance(rng, list) and len(rng) == 2 and all(is_int(v) for v in rng)):
            print("FAIL: bad claim_no_prime", file=sys.stderr)
            return 1
        lo, hi = rng
        for n in range(lo, hi + 1):
            if n not in byn or byn[n]["prime"]:
                print(f"FAIL: claim_no_prime fails at n = {n}", file=sys.stderr)
                return 1
        print(f"no prime a(n) for {lo} <= n <= {hi}")
    if "claim_witness" in data:
        w = data["claim_witness"]
        if not (is_int(w) and w > 11 and w in byn and byn[w]["prime"]):
            print("FAIL: claim_witness not a verified prime a(n) with n > 11", file=sys.stderr)
            return 1
        print(f"witness: a({w}) = {byn[w]['a']} is prime")
    print(f"OK: {len(byn)} terms re-checked ({path.name})")
    for n, t in byn.items():
        print(f"CLAIM: A108301 a({n}) = {t['a']}")
    if "claim_no_prime" in data:
        lo, hi = data["claim_no_prime"]
        if lo <= hi:
            print(f"CLAIM: A108301: the decimal digit sum a(n) of 2^(2^n)+1 is not prime for any n from {lo} up to {hi}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
