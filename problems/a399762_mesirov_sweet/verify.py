"""Re-check the recorded terms of OEIS A399762 and A398229 (Mesirov-Sweet continuant counts).

Run from the repo root:
    uv run python problems/a399762_mesirov_sweet/verify.py            # the recorded result
    uv run python problems/a399762_mesirov_sweet/verify.py PATH       # another input, e.g. a control

For a monic g in GF(2)[x] of degree n, N(g) is the number of p in GF(2)[x] with deg p < n,
gcd(p, g) = 1, such that every partial quotient of the continued fraction of g/p has degree
1 or 2; equivalently the number of sequences of polynomials of degree 1 or 2 whose continuant
is g. A399762(n) = min N(g) and A398229(n) = sum N(g)^2 over the 2^n monic g of degree n.

The record holds, for each n >= 1, the values (min, sumsq, total) computed by two programs.
This script checks that: the record has the right shape and every value is a positive int;
the two programs agree on every n; total = sum N(g) equals the number of such sequences,
t(n) = 2 t(n-1) + 4 t(n-2) with t(0) = 1, t(1) = 2 (= 2^n Fibonacci(n+1)), for every n; the
published terms n = 1..22 equal OEIS (hard-coded below, read 2026-12-18); every term beyond
them has values from two programs; and n = 1..LIMIT equal a recount by a third method written
here: for every monic g and every p with deg p < n, run the Euclidean algorithm on (g, p) with
polynomials as Python ints (bit i = coefficient of x^i) and count p whose quotients all have
degree <= 2 and whose last nonzero remainder is 1. Integer arithmetic only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
# OEIS, read 2026-12-18. A399762 (D. Niedbala Giraudin, Sep 10 2026), n = 1..22:
OEIS_MIN = [1, 1, 1, 2, 3, 4, 4, 8, 14, 22, 38, 56, 98, 156, 240, 388, 612, 1038, 1620, 2684,
            4372, 6978]
# A398229 (D. Niedbala Giraudin, Aug 27 2026), n = 1..22:
OEIS_SUMSQ = [2, 18, 100, 512, 2604, 13760, 71696, 373606, 1959480, 10253464, 53572120,
              280144068, 1466078320, 7671469892, 40151310456, 210173091264, 1100244959140,
              5760040552004, 30156845751096, 157892327720292, 826697328614856,
              4328517546378256]
LIMIT = 11
FIELDS = ("min", "sumsq", "total")


def sequences(nmax: int) -> list[int]:
    t = [1, 2]
    while len(t) <= nmax:
        t.append(2 * t[-1] + 4 * t[-2])
    return t


def gf2_divmod(a: int, b: int) -> tuple[int, int]:
    q = 0
    db = b.bit_length()
    while a and a.bit_length() >= db:
        s = a.bit_length() - db
        q ^= 1 << s
        a ^= b << s
    return q, a


def n_of(g: int, n: int) -> int:
    count = 0
    for p in range(1, 1 << n):
        a, b, ok = g, p, True
        while b:
            q, r = gf2_divmod(a, b)
            if q.bit_length() - 1 > 2:
                ok = False
                break
            a, b = b, r
        if ok and a == 1:
            count += 1
    return count


def recount(n: int) -> dict[str, int]:
    vals = [n_of((1 << n) | low, n) for low in range(1 << n)]
    return {"min": min(vals), "sumsq": sum(v * v for v in vals), "total": sum(vals)}


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        return fail(f"cannot read {path}: {e}")
    terms = data.get("terms") if isinstance(data, dict) else None
    if not isinstance(terms, list) or len(terms) <= len(OEIS_MIN):
        return fail(f"record needs a list 'terms' (n = 1, 2, ...) extending the {len(OEIS_MIN)} published terms")
    t = sequences(len(terms))
    for i, term in enumerate(terms):
        n = i + 1
        if not isinstance(term, dict) or term.get("n") != n:
            return fail(f"term for n = {n} missing or out of order")
        runs = term.get("values")
        if not isinstance(runs, list) or not runs:
            return fail(f"n = {n} has no values")
        for r in runs:
            if not isinstance(r, dict) or sorted(r) != sorted(FIELDS):
                return fail(f"n = {n}: each value must be an object with keys {FIELDS}")
            for k in FIELDS:
                if type(r[k]) is not int or r[k] <= 0:
                    return fail(f"n = {n}: {k} = {r[k]!r} is not a positive int")
            if r["total"] != t[n]:
                return fail(f"n = {n}: total {r['total']} is not the number of sequences {t[n]}")
            if not r["min"] * (1 << n) <= r["total"] or r["total"] * r["total"] > r["sumsq"] * (1 << n):
                return fail(f"n = {n}: min, sumsq, total are inconsistent")
        if any(r != runs[0] for r in runs):
            return fail(f"n = {n}: programs disagree: {runs}")
        if n <= len(OEIS_MIN):
            if runs[0]["min"] != OEIS_MIN[n - 1] or runs[0]["sumsq"] != OEIS_SUMSQ[n - 1]:
                return fail(f"n = {n}: recorded {runs[0]} differs from OEIS ({OEIS_MIN[n - 1]}, {OEIS_SUMSQ[n - 1]})")
        elif len(runs) < 2:
            return fail(f"new term n = {n} needs values from two programs")
    for n in range(1, LIMIT + 1):
        c = recount(n)
        if c["min"] != OEIS_MIN[n - 1] or c["sumsq"] != OEIS_SUMSQ[n - 1] or c["total"] != t[n]:
            return fail(f"Euclid recount for n = {n} gives {c}, not the published terms")
        if terms[n - 1]["values"][0] != c:
            return fail(f"n = {n}: recorded {terms[n - 1]['values'][0]}, Euclid recount gives {c}")
    new = {term["n"]: (term["values"][0]["min"], term["values"][0]["sumsq"]) for term in terms[len(OEIS_MIN):]}
    print(f"A399762/A398229: Euclid recount n<={LIMIT} ok, totals ok, OEIS terms ok, new (min, sumsq) {new} agree across programs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
