"""Write the record for verify.py: a fraction between the two largest squared spectral norms, and the numbers of the transitive tournament.

Run from the repo root: uv run python problems/tournament_singular_values/search.py [OUT]

The spectral norms come from numpy. The tournaments of order n are found from those of order n - 1 by adding one vertex, and tournaments with
the same key are kept once. Nothing here has to be right: verify.py goes through all tournaments with whole numbers.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path

import numpy as np

ORDERS = range(3, 8)


def extremal(n: int) -> np.ndarray:
    """S_n: every i beats every j > i, except that n beats 1."""
    m = np.triu(np.ones((n, n), dtype=int), 1)
    m[0, n - 1], m[n - 1, 0] = 0, 1
    return m


def irreducible(m: np.ndarray) -> bool:
    n = len(m)
    return bool((np.linalg.matrix_power(m + np.eye(n, dtype=int), n - 1) > 0).all())


def spectra(orders: range) -> dict[int, list[float]]:
    """For each order the squared spectral norms of the irreducible tournaments, largest first, without repetitions."""
    known, out = [np.zeros((1, 1), dtype=int)], {}
    for n in range(2, orders[-1] + 1):
        seen: dict[tuple[object, ...], np.ndarray] = {}
        for m in known:
            for row in product((0, 1), repeat=n - 1):
                big = np.zeros((n, n), dtype=int)
                big[:-1, :-1], big[-1, :-1], big[:-1, -1] = m, row, 1 - np.array(row)
                power = big @ big
                # Copies have the same key. Tournaments with the same key but no copies of each other would be lost here, not in verify.py.
                rows = sorted((int(big[i].sum()), int(power[i].sum()), int((power @ big)[i].sum()), int((power @ power)[i, i])) for i in range(n))
                key = (tuple(rows), tuple(np.round(np.linalg.eigvalsh(big @ big.T), 6)))
                seen.setdefault(key, big)
        known = list(seen.values())
        if n in orders:
            out[n] = sorted({round(float(np.linalg.norm(m, 2)) ** 2, 9) for m in known if irreducible(m)}, reverse=True)
    return out


def between(low: float, high: float) -> Fraction:
    """The fraction with the least denominator strictly between low and high, with some room on both sides."""
    room = (high - low) / 10
    for bottom in range(1, 10**6):
        top = int((high - room) * bottom)
        if top > (low + room) * bottom:
            return Fraction(top, bottom)
    raise ValueError("no room between the two numbers")


def least_numbers(n: int) -> list[int]:
    """e_k of the squared singular values of U_n."""
    return [comb(n - 1 + k, 2 * k) for k in range(n + 1)]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    norms = spectra(ORDERS)
    record = []
    for n in ORDERS:
        best = float(np.linalg.norm(extremal(n), 2)) ** 2
        others = [v for v in norms[n] if v < best - 1e-7]
        bound = between(others[0], best) if others else Fraction(1)
        record.append({"order": n, "bound": [bound.numerator, bound.denominator], "least": least_numbers(n)})
    out.write_text("[\n" + ",\n".join("  " + json.dumps(entry) for entry in record) + "\n]\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
