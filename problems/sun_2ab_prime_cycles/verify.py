"""Independently re-check cycles of 1..n with every 2ab-1 (or 2ab+1) prime (Sun, arXiv:1309.1679,
Conj. 3.18; formal-conjectures OeisA229232.conjecture_2 / conjecture_3).

    python3 problems/sun_2ab_prime_cycles/verify.py [PATH]   # default: result.json.gz

Input (JSON, gzip if the name ends in .gz): {"versions": [V, ...]}, each V =
{"sign": s, "lo": lo, "hi": hi, "skip": [...], "steps": [...]} with s in {-1, 1}. Claim of V: for
every n in [lo, hi] not in skip there is a cyclic arrangement of 1..n with 2ab + s prime for every
pair of neighbours (n = 1: the pair (1, 1); n = 2: the pair (1, 2) twice). steps has one entry per
such n, in order:
  - a list: the cycle for n in full; checked to be a permutation of 1..n with every edge prime;
  - an int a: n is inserted into the cycle for n - 1 between a and its successor b. Needs a checked
    cycle for n - 1 (the previous step), 1 <= a <= n - 1, and 2an + s, 2nb + s prime. The result is
    again one cycle through 1..n: the edge (a, b) is replaced by (a, n), (n, b) and every other edge
    is unchanged, so by induction every edge is prime.
skip may only hold n = 4 with s = 1, and only because that case is checked to be impossible here by
brute force over all orders of 1..4. Each version starts at the conjecture's first n (lo = 2 for
s = -1; lo = 1 or 2 for s = 1). The last cycle is re-traversed and re-checked in full.
Primality: trial division by the first 13 primes, then strong (Miller-Rabin) tests to the first k
primes as bases, with k the least index such that n < psi_k, where psi_k is the least strong
pseudoprime to the first k prime bases (Pomerance-Selfridge-Wagstaff 1980 for k <= 4, Jaeschke,
Math. Comp. 61 (1993) for k <= 8, Sorenson-Webster, Math. Comp. 86 (2017) for k <= 13). This is
deterministic for every n < psi_13; larger inputs are refused. Exact integers only; no code from this folder is imported.
"""

from __future__ import annotations

import gzip
import itertools
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json.gz")
BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
# PSI[k-1] = least strong pseudoprime to all of the first k prime bases.
PSI = (2047, 1373653, 25326001, 3215031751, 2152302898747, 3474749660383, 341550071728321,
       341550071728321, 3825123056546413051, 3825123056546413051, 3825123056546413051,
       318665857834031151167461, 3317044064679887385961981)
MR_LIMIT = PSI[-1]


def is_prime(n: int) -> bool:
    if n >= MR_LIMIT:
        raise ValueError("input beyond the proven Miller-Rabin range")
    if n < 2:
        return False
    for p in BASES:
        if n == p:
            return True
        if n % p == 0:
            return False
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    k = 1
    while n >= PSI[k - 1]:
        k += 1
    for a in BASES[:k]:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def is_int(x: object) -> bool:
    return type(x) is int


def cycle_ok(cyc: list[int], n: int, s: int) -> bool:
    if len(cyc) != n or sorted(cyc) != list(range(1, n + 1)):
        return False
    return all(is_prime(2 * cyc[k] * cyc[(k + 1) % n] + s) for k in range(n))


def no_cycle_brute(n: int, s: int) -> bool:
    """True if no order of 1..n is a valid cycle (all n! orders tried)."""
    return not any(cycle_ok(list(p), n, s) for p in itertools.permutations(range(1, n + 1)))


def check_version(v: object) -> str | None:
    if not isinstance(v, dict) or set(v) != {"sign", "lo", "hi", "skip", "steps"}:
        return "bad version record"
    s, lo, hi, skip, steps = v["sign"], v["lo"], v["hi"], v["skip"], v["steps"]
    if not (is_int(s) and is_int(lo) and is_int(hi)) or s not in (-1, 1):
        return "sign, lo, hi must be integers, sign = -1 or 1"
    if not (1 <= lo <= 2 and lo <= hi) or (lo == 1 and s == -1):
        return "range must start at the conjecture's first n"
    if not isinstance(skip, list) or not all(is_int(x) for x in skip):
        return "skip must be a list of integers"
    for x in skip:
        if not (s == 1 and x == 4):
            return f"skip {x} is not allowed"
        if not no_cycle_brute(4, 1):
            return "n = 4 (plus) has a cycle, so it may not be skipped"
    if not isinstance(steps, list):
        return "steps must be a list"
    ns = [n for n in range(lo, hi + 1) if n not in skip]
    if not ns or len(steps) != len(ns):
        return f"{len(steps)} steps for {len(ns)} values of n"
    succ = [0] * (hi + 2)
    have = 0  # the n whose cycle succ currently holds (0: none)
    for n, st in zip(ns, steps):
        if isinstance(st, list):
            if not all(is_int(x) for x in st) or not cycle_ok(st, n, s):
                return f"n = {n}: listed cycle is not valid"
            for k in range(n):
                succ[st[k]] = st[(k + 1) % n]
        elif is_int(st):
            a = st
            if have != n - 1 or not (1 <= a <= n - 1):
                return f"n = {n}: insertion needs a checked cycle for n - 1 and 1 <= a < n"
            b = succ[a]
            if not (is_prime(2 * a * n + s) and is_prime(2 * n * b + s)):
                return f"n = {n}: inserting after {a} gives a non-prime edge"
            succ[a], succ[n] = n, b
        else:
            return f"n = {n}: step must be a list or an int"
        have = n
    cyc, x = [1], succ[1]
    while x != 1 and len(cyc) <= have:
        cyc.append(x)
        x = succ[x]
    if not cycle_ok(cyc, have, s):
        return "final cycle does not re-check"
    return None


def reject_float(text: str) -> int:
    raise ValueError(f"float {text} in the input")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        raw = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
        data = json.loads(raw, parse_float=reject_float)
    except (OSError, ValueError) as exc:
        print(f"FAIL: cannot read {path}: {exc}")
        return 1
    if not isinstance(data, dict) or not isinstance(data.get("versions"), list) or not data["versions"]:
        print("FAIL: no versions")
        return 1
    for v in data["versions"]:
        err = check_version(v)
        if err is not None:
            print(f"FAIL: {err}")
            return 1
        sign = "+1" if v["sign"] == 1 else "-1"
        extra = f", n not in {v['skip']}" if v["skip"] else ""
        print(f"OK: 2ab{sign} prime cycles for {v['lo']} <= n <= {v['hi']}{extra}")
    for v in data["versions"]:
        sign = "+1" if v["sign"] == 1 else "-1"
        but = "".join(f" except {x}" for x in v["skip"])
        print(f"CLAIM: there is a cycle of 1..n with every adjacent 2ab{sign} prime for every n"
              f"{but} with {v['lo']} <= n <= {v['hi']}")
        for x in v["skip"]:  # checked impossible by check_version
            print(f"CLAIM: there is no cycle of 1..{x} with every adjacent 2ab{sign} prime")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
