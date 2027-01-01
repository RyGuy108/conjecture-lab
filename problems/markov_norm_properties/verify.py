"""Independently re-check a norm on polynomials that has A. Markov's inequality but very large middle derivatives.

Run from the repo root:
    uv run python problems/markov_norm_properties/verify.py            # result.json
    uv run python problems/markov_norm_properties/verify.py PATH       # another record, e.g. a control

The record holds weights b_0, ..., b_L with L = 2 * 4^J, each as [base, exponent] for base^exponent. The norm of a_0 + ... + a_L z^L is the
sum of b_k |a_k|. With whole numbers only, this script checks that
  1. every weight is at least 1, so that this is a norm and a monic polynomial of degree n has norm at least b_n;
  2. ||P'|| <= n (1 + floor(log_4 n)) ||P|| for P of degree at most n. As the norm is a weighted sum of |a_k|, it is enough that
     k b_(k-1) <= k (1 + floor(log_4 k)) b_k for all k from 1 to L, because the factor does not decrease;
  3. for n = 2 * 4^j, j = 1, ..., J: ||z^n|| = 1, and the derivative of order n/2 of z^n, which is (n/2)! binom(n, n/2) z^(n/2), has norm at
     least (n/2)! binom(n, n/2) (1 + j)^(n/2).
V. Markov's inequality with constants M and s would bound 1 + j by M (2e)^s for every j; that all j occur is the written proof (PROOF.md,
Theorem 1). Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LARGEST = 2 * 4**5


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


def growth(n: int) -> int:
    """1 + floor(log_4 n)."""
    out = 1
    while n >= 4:
        n //= 4
        out += 1
    return out


def binomial(n: int, k: int) -> int:
    out = 1
    for i in range(1, k + 1):
        out = out * (n - k + i) // i
    return out


def derivative(coefficients: list[int]) -> list[int]:
    return [k * a for k, a in enumerate(coefficients)][1:]


def check(record: object) -> tuple[int, int]:
    need(type(record) is dict and set(record) == {"weights"}, "wrong keys")
    given = record["weights"]
    need(type(given) is list and len(given) <= LARGEST + 1, "weights must be a list")
    last = len(given) - 1
    levels = growth(max(last, 1)) - 1
    need(levels >= 1 and last == 2 * 4**levels, "the number of weights must be 2 * 4^J + 1")
    b = []
    for k, pair in enumerate(given):
        need(type(pair) is list and len(pair) == 2 and all(whole(x) for x in pair), f"weight {k}: a pair of whole numbers is needed")
        base, exponent = pair
        need(1 <= base <= 100 and 0 <= exponent <= 2 * LARGEST, f"weight {k}: out of range")
        b.append(base**exponent)
    need(all(x >= 1 for x in b), "a weight is below 1")
    for k in range(1, last + 1):
        need(k * b[k - 1] <= k * growth(k) * b[k], f"degree {k}: the derivative of z^{k} is too large")
    for j in range(1, levels + 1):
        n = 2 * 4**j
        half = n // 2
        need(b[n] == 1, f"z^{n} does not have norm 1")
        p = [0] * n + [1]
        for _ in range(half):
            p = derivative(p)
        factorial = 1
        for i in range(2, half + 1):
            factorial *= i
        norm = sum(b[k] * a for k, a in enumerate(p))
        need(norm >= factorial * binomial(n, half) * (1 + j) ** half, f"degree {n}: the derivative of order {half} is too small")
    return last, levels


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        last, levels = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(
        f"CLAIM: there is a norm on the polynomials of degree at most {last} with ||P'|| <= n (1 + floor(log_4 n)) ||P|| for deg P <= n <= {last}"
        f" and, for n = 2 * 4^j with j = 1 to {levels}, with ||z^n|| = 1 <= ||P|| for every monic P of degree n"
        " and ||(z^n)^(n/2)|| >= (n/2)! binom(n, n/2) (1 + j)^(n/2)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
