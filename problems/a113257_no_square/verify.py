"""Independently re-check non-square certificates for OEIS A113257 (formal-conjectures
OeisA113257.conjecture2).

    python3 problems/a113257_no_square/verify.py [PATH]   # default: result.json

a(n) = sum_{i=1}^n (i^2)^((n-i+1)^2). Input JSON: {"sequence": "A113257", "claim_no_square":
[lo, hi], "m": [...], "r": [...]}, entry j for n = lo + j. Claim: a(n) is not a perfect square for
every lo <= n <= hi (requires 2 <= lo <= hi). For each n the check recomputes a(n) mod m itself,
compares it with the recorded r, and confirms r is not a square mod m: m = 4 needs r in {2, 3};
otherwise m must be an odd prime (trial division) and r^((m-1)/2) = -1 mod m (Euler's criterion).

How a(n) mod m is computed (search.py loops over i instead). Write the sum over k = n-i+1 in 1..n:
term(k) = ((n+1-k)^2)^(k^2) mod m. For m = 4, (n+1-k)^2 mod 4 is 0 or 1, so term(k) depends only
on k mod 4 (exponent >= 1). For an odd prime m = q, term(k) depends only on (n+1-k) mod q and,
by Fermat (base nonzero mod q; base 0 gives 0 for any exponent >= 1), on k^2 mod (q-1), hence only
on k mod L with L = q(q-1). So a(n) mod m = sum over c = 1..L of term(c) * #{k <= n : k = c mod L},
with term(c) evaluated by pow with the exact exponent c^2. For n <= DIRECT the plain sum over i is
also evaluated and must agree. Exact integers only.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
DIRECT = 3000


def is_odd_prime(q: int) -> bool:
    if q < 3 or q % 2 == 0:
        return False
    return all(q % d for d in range(3, math.isqrt(q) + 1, 2))


def a_mod_grouped(n: int, m: int) -> int:
    period = 4 if m == 4 else m * (m - 1)
    total = 0
    for c in range(1, min(period, n) + 1):
        count = (n - c) // period + 1
        total += count * pow((n + 1 - c) ** 2, c * c, m)
    return total % m


def a_mod_direct(n: int, m: int) -> int:
    return sum(pow(i * i, (n - i + 1) ** 2, m) for i in range(1, n + 1)) % m


def non_square_mod(r: int, m: int) -> bool:
    if m == 4:
        return r in (2, 3)
    return is_odd_prime(m) and 0 < r < m and pow(r, (m - 1) // 2, m) == m - 1


def check(data: object) -> str | None:
    if not isinstance(data, dict) or set(data) != {"sequence", "claim_no_square", "m", "r"}:
        return "bad top-level keys"
    if data["sequence"] != "A113257":
        return "wrong sequence"
    rng, ms, rs = data["claim_no_square"], data["m"], data["r"]
    if not (isinstance(rng, list) and len(rng) == 2 and all(type(v) is int for v in rng)):
        return "bad claim range"
    lo, hi = rng
    if not 2 <= lo <= hi:
        return f"range [{lo}, {hi}] must satisfy 2 <= lo <= hi"
    if not (isinstance(ms, list) and isinstance(rs, list)) or len(ms) != hi - lo + 1 or len(rs) != len(ms):
        return "certificate lists do not cover the range exactly"
    for j, (m, r) in enumerate(zip(ms, rs)):
        n = lo + j
        if type(m) is not int or type(r) is not int:
            return f"n = {n}: non-integer certificate"
        if not (m == 4 or is_odd_prime(m)):
            return f"n = {n}: modulus {m} is not 4 or an odd prime"
        got = a_mod_grouped(n, m)
        if n <= DIRECT and a_mod_direct(n, m) != got:
            return f"n = {n}: grouped and direct a(n) mod {m} disagree"
        if got != r:
            return f"n = {n}: a(n) mod {m} = {got}, recorded {r}"
        if not non_square_mod(r, m):
            return f"n = {n}: {r} is a square mod {m}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        print(f"verify.py: cannot read {path}: {e}", file=sys.stderr)
        return 1
    err = check(data)
    if err:
        print(f"verify.py: FAIL ({path.name}): {err}", file=sys.stderr)
        return 1
    lo, hi = data["claim_no_square"]
    print(f"verify.py: OK ({path.name}): a(n) is not a square for {lo} <= n <= {hi}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
