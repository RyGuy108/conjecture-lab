"""Independently re-check the recorded sizes of the reduced sum and difference sets of the modular hyperbola xy = 1 mod n.

Run from the repo root:
    uv run python problems/modular_hyperbola_sum_difference/verify.py           # result.json
    uv run python problems/modular_hyperbola_sum_difference/verify.py PATH      # another record, e.g. a control

For n >= 2, H_n = {(x, y) : x y = 1 mod n, 1 <= x, y <= n - 1}, S(n) = {(x + y) mod n : (x, y) in H_n} and
D(n) = {(x - y) mod n : (x, y) in H_n} (Eichhorn, Khan, Stein, Yankov, INTEGERS 9 Supplement (2009), Article 3; their S-bar
and D-bar), and c(n) = #S(n)/#D(n). This script computes #S(n) and #D(n) for 2 <= n <= n_max from the definition and checks:
  1. the recorded pairs (#S(n), #D(n));
  2. the facts used by PROOF.md wherever the table reaches them: both counts are multiplicative over coprime factors (F1);
     c(p^k) = 1 for p = 1 mod 4 (F2); #S(p) = (p + 1)/2 and #D(p) = (p - 1)/2 for p = 3 mod 4 (F3);
     #S(9) = 2 and #D(9) = 3 (F4); c(2) = c(4) = 1 (F5);
  3. the recorded numbers of n in [2, n_max] with c(n) < 1, c(n) = 1 and c(n) > 1.
Only integers are used: c(n) < 1 is #S(n) < #D(n). Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from math import gcd
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST = 4000


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object) -> bool:
    return type(x) is int


def inverse(x: int, n: int) -> int:
    """The y in [1, n - 1] with x y = 1 mod n, by the extended Euclidean algorithm (gcd(x, n) = 1, n >= 2)."""
    r0, r1, s0, s1 = n, x, 0, 1
    while r1:
        q = r0 // r1
        r0, r1, s0, s1 = r1, r0 - q * r1, s1, s0 - q * s1
    need(r0 == 1, "not a unit")
    return s0 % n


def sizes(n: int) -> tuple[int, int]:
    sums, differences = set(), set()
    for x in range(1, n):
        if gcd(x, n) == 1:
            y = inverse(x, n)
            sums.add((x + y) % n)
            differences.add((x - y) % n)
    return len(sums), len(differences)


def is_prime(p: int) -> bool:
    return p >= 2 and all(p % d for d in range(2, p) if d * d <= p)


def check(record: object) -> tuple[int, int, int, int]:
    keys = {"n_max", "sizes", "below_one", "equal_one", "above_one"}
    need(type(record) is dict and set(record) == keys, f"the record must have exactly the keys {sorted(keys)}")
    n_max, listed = record["n_max"], record["sizes"]
    need(whole(n_max) and 2 <= n_max <= MOST, f"n_max must be an integer from 2 to {MOST}")
    need(type(listed) is list and len(listed) == n_max - 1, "sizes must list [#S(n), #D(n)] for n = 2, ..., n_max")
    table = {}
    for n, pair in enumerate(listed, 2):
        need(type(pair) is list and len(pair) == 2 and all(whole(a) for a in pair), f"n = {n}: a pair of integers is needed")
        table[n] = sizes(n)
        need(tuple(pair) == table[n], f"n = {n}: the sizes are {list(table[n])}, not {pair}")
    table[1] = (1, 1)  # the empty product, so that F1 reads uniformly
    for m in range(2, n_max + 1):
        for k in range(2, n_max // m + 1):
            if gcd(m, k) == 1:
                need(table[m * k] == (table[m][0] * table[k][0], table[m][1] * table[k][1]), f"F1 fails at {m} * {k}")
    for p in range(2, n_max + 1):
        if not is_prime(p):
            continue
        if p % 4 == 1:
            q = p
            while q <= n_max:
                need(table[q][0] == table[q][1], f"F2 fails at {q}")
                q *= p
        if p % 4 == 3:
            need(table[p] == ((p + 1) // 2, (p - 1) // 2), f"F3 fails at {p}")
    if n_max >= 9:
        need(table[9] == (2, 3), "F4 fails")
    for q in (2, 4):
        if q <= n_max:
            need(table[q][0] == table[q][1], f"F5 fails at {q}")
    below = sum(1 for n in range(2, n_max + 1) if table[n][0] < table[n][1])
    equal = sum(1 for n in range(2, n_max + 1) if table[n][0] == table[n][1])
    above = n_max - 1 - below - equal
    for key, value in (("below_one", below), ("equal_one", equal), ("above_one", above)):
        need(whole(record[key]) and record[key] == value, f"{key} is {value}, not {record[key]}")
    return n_max, below, equal, above


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        n_max, below, equal, above = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"#S(n) and #D(n) for 2 <= n <= {n_max} as recorded; F1 to F5 hold wherever the table reaches them")
    print(f"CLAIM: #{{n in [2, {n_max}] : c(n) < 1}} = {below}")
    print(f"CLAIM: #{{n in [2, {n_max}] : c(n) = 1}} = {equal}")
    print(f"CLAIM: #{{n in [2, {n_max}] : c(n) > 1}} = {above}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
