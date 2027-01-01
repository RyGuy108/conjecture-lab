"""Independently re-check an order of the steps P_k = 1 + D^2/(2 pi k)^2 for one real-analytic closed curve.

Run from the repo root:
    uv run python problems/curve_to_ellipse_steps/verify.py            # result.json
    uv run python problems/curve_to_ellipse_steps/verify.py PATH       # another record, e.g. a control

The curve has the Fourier coefficients a_l = q^(-|l|), q = "base". P_k multiplies a_l by 1 - l^2/k^2. With whole numbers only, this script
checks that
  1. "order" is a list of different whole numbers k >= 2;
  2. for each pair [n, e] of "marks", after the first n steps of this order and after every later one, each coefficient with |l| >= 2 is at
     most 10^(-e). After a set S of steps the coefficient at l is N_l/(Q q^l) with N_l = prod |l^2 - k^2| and Q = prod k^2. It is computed for
     l up to twice the largest step M. For l > M the quotient of the coefficients at l + 1 and l is prod ((l+1)^2 - k^2)/(l^2 - k^2)/q. It falls
     with l and grows with S, so it is enough that it is at most 1 at l = 2M for the full set;
  3. for "natural" = [l, m, e], m < l: after the steps 2, 3, ..., m the coefficient at l is larger than 10^e.
That such an order exists for all steps k >= 2 and all real-analytic curves at once is the written proof (PROOF.md, Corollary 5). Nothing is
imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LARGEST = 1000


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def numbers(x: object, name: str, least: int, most: int) -> list[int]:
    need(type(x) is list and len(x) > 0, f"{name}: a list is needed")
    need(all(type(y) is int and least <= y <= most for y in x), f"{name}: whole numbers from {least} to {most} are needed")
    return x


def check(record: object) -> str:
    need(type(record) is dict and set(record) == {"base", "order", "marks", "natural"}, "wrong keys")
    q = record["base"]
    need(type(q) is int and 2 <= q <= 100, "base: a whole number from 2 to 100 is needed")
    order = numbers(record["order"], "order", 2, LARGEST)
    need(len(set(order)) == len(order), "a step is used twice")
    need(type(record["marks"]) is list and len(record["marks"]) > 0, "marks: a list is needed")
    marks = [numbers(pair, "marks", 1, LARGEST) for pair in record["marks"]]
    need(all(len(pair) == 2 and pair[0] <= len(order) for pair in marks), "marks: pairs of a step and an exponent are needed")
    need(all(a[0] < b[0] and a[1] < b[1] for a, b in zip(marks, marks[1:])), "marks: both entries must increase")

    top = 2 * max(order)
    power = [1]
    for _ in range(top + 1):
        power.append(power[-1] * q)
    product = [1] * (top + 2)
    denominator = 1
    for n, k in enumerate(order, start=1):
        denominator *= k * k
        for l in range(2, top + 2):
            product[l] *= abs(l * l - k * k)
        reached = [e for start, e in marks if start <= n]
        if reached:
            scale = 10 ** reached[-1]
            for l in range(2, top + 1):
                need(product[l] * scale <= denominator * power[l], f"after step {n} the coefficient at {l} is larger than 10^-{reached[-1]}")
    need(product[top + 1] <= q * product[top], f"the coefficients after l = {top} are not seen to fall")

    last, m, e = (numbers(record["natural"], "natural", 1, LARGEST) + [0, 0, 0])[:3]
    need(len(record["natural"]) == 3 and 2 <= m < last, "natural: [l, m, e] with 2 <= m < l is needed")
    above, below = 1, q**last
    for k in range(2, m + 1):
        above *= last * last - k * k
        below *= k * k
    need(above > below * 10**e, f"in the natural order the coefficient at {last} after step {m} is not larger than 10^{e}")
    kept = ", ".join(f"10^-{e} from step {n} on" for n, e in marks)
    return (
        f"for the closed curve with the Fourier coefficients {q}^-|l| there is an order of {len(order)} different steps k >= 2 in which all"
        f" coefficients with |l| >= 2 are at most {kept}; in the natural order the coefficient at {last} after the steps 2 to {m} is larger"
        f" than 10^{e}"
    )


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        statement = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: {statement}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
