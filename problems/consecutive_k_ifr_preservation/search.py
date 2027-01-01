"""Write the record for verify.py: which systems preserve IFR by the rules of PROOF.md, and a witness for each one that does not.

Run from the repo root:
    uv run python problems/consecutive_k_ifr_preservation/search.py [OUT]
    uv run python problems/consecutive_k_ifr_preservation/search.py --shape    # the two observations in RESULT.md, nothing is written

"consecutive" is the consecutive-k-out-of-n:F system: it fails when k neighbouring parts have failed. "within" is the
2-within-consecutive-k-out-of-n:F system: it fails when k neighbouring parts contain two failed ones. The parts stand in a line or in a circle.

The answer comes from the lists of Theorems 2 and 3. For a system that loses IFR the witness is the least power of two z for which the failure
rate of the system with exponential parts falls at the time when the parts work with probability p = 1/(1 + z). The numbers N_i of working states
with i failed parts are taken from binomial formulas. verify.py uses neither the lists nor these formulas.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import pairwise
from math import comb
from pathlib import Path

LARGEST_K = 16
FACTOR = 8  # n goes from k to FACTOR * k
FAMILIES = [("consecutive", "line"), ("consecutive", "circle"), ("within", "line"), ("within", "circle")]


def product(first: int, last: int) -> int:
    out = 1
    for x in range(first, last + 1):
        out *= x
    return out


def listed(system: str, shape: str, n: int, k: int) -> bool:
    """The lists of Theorem 2 and Theorem 3"""
    if system == "within":
        if shape == "line":
            d, rest = divmod(n + k - 1, k)
            return product(rest + 1, rest + k) >= product(rest + d + 1, rest + d + k - 1)
        d, rest = divmod(n, k)
        return d == 1 or product(rest + 1, rest + k) >= product(rest + d, rest + d + k - 2)
    if shape == "circle" and n == k:
        return True
    v = n + 1 if shape == "line" else n
    q = (v - 1) // k
    x = (q + 1) * k - v
    over, under = product(x + k + 1, x + k + q + 1), product(x + 1, x + q)  # G_q(x) = over / under
    if shape == "line":
        return (q <= 3 and over <= under * (x + (q + 1) ** 2 * k + q + 1)) or (n, k) == (8, 2)
    return (q <= 3 and over <= under * (q + 1) * (q + 2) * k) or (n == 4 * k + 1 and k <= 12) or (n, k) == (11, 2)


def compositions(parts: int, total: int, k: int) -> int:
    """Compositions of total into this many parts from 1, ..., k"""
    return sum((-1) ** j * comb(parts, j) * comb(total - j * k - 1, parts - 1) for j in range(parts + 1) if total - j * k >= parts)


def working_states(system: str, shape: str, n: int, k: int) -> list[int]:
    """N_0, ..., N_d"""
    counts = []
    for i in range(n):
        if system == "within":
            if shape == "line":
                room = n - (i - 1) * (k - 1)
                count = comb(room, i) if room >= i else 0
            else:
                count = 1 if i == 0 else n * comb(n - i * (k - 1) - 1, i - 1) // i if n >= i * k else 0
        elif shape == "line":
            count = compositions(n - i + 1, n + 1, k)
        else:
            # n / (n - i) circles for each composition of n into the n - i gaps; for n = k one working part is enough
            count = comb(n, i) if n == k else n * compositions(n - i, n, k) // (n - i)
        if count == 0:
            break
        counts.append(count)
    return counts


def falls(counts: list[int], n: int, z: int) -> bool:
    """Does p h'(p)/h(p) = n - (sum i N_i z^i + sum i N_i z^(i-1)) / sum N_i z^i fall as z grows? Sign of its derivative."""
    m = sum(c * z**i for i, c in enumerate(counts))
    m1 = sum(i * c * z ** (i - 1) for i, c in enumerate(counts) if i)
    m2 = sum(i * (i - 1) * c * z ** (i - 2) for i, c in enumerate(counts) if i > 1)
    # g = (1 + z) m1 / m, and g' has the sign of (m1 + (1 + z) m2) m - (1 + z) m1^2
    return (m1 + (1 + z) * m2) * m - (1 + z) * m1 * m1 > 0


def witness(system: str, shape: str, n: int, k: int) -> int | None:
    if listed(system, shape, n, k):
        return None
    counts = working_states(system, shape, n, k)
    return next(2**e for e in range(4 * n) if falls(counts, n, 2**e))


def shape_of_b(most_k: int = 13) -> bool:
    """For "consecutive": does b_i = n - i - (i + 1) N_(i+1)/N_i first rise and then fall, and is 1/pi_m(v) convex in m (PROOF.md, section 4)?"""
    fine = True
    for k in range(2, most_k + 1):
        for shape in ("line", "circle"):
            for n in range(k, FACTOR * k + 1):
                counts = [*working_states("consecutive", shape, n, k), 0]
                b = [n - i - Fraction((i + 1) * counts[i + 1], counts[i]) for i in range(len(counts) - 1)]
                steps = [y - x for x, y in pairwise(b) if x != y]
                fine &= not any(x < 0 < y for x, y in pairwise(steps))
                inverse = [Fraction(n - i) / value for i, value in enumerate(b) if value > 0]
                fine &= shape == "circle" or all(x + z >= 2 * y for x, y, z in zip(inverse, inverse[1:], inverse[2:]))
    return fine


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["--shape"]:
        fine = shape_of_b()
        print("both observations hold for k <= 13 and n <= 8k" if fine else "an observation fails")
        return 0 if fine else 1
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    record = [
        {"system": system, "shape": shape, "k": k, "witness": [witness(system, shape, n, k) for n in range(k, FACTOR * k + 1)]}
        for system, shape in FAMILIES
        for k in range(2, LARGEST_K + 1)
    ]
    out.write_text("[\n" + ",\n".join(json.dumps(r) for r in record) + "\n]\n")
    print(f"{sum(len(r['witness']) for r in record)} systems, {sum(r['witness'].count(None) for r in record)} preserve IFR; {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
