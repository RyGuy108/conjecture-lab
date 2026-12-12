"""Build the lower-bound colourings for R3(ax + 11y = 11z) and record them.

Run from the repo root: uv run python problems/rado_three_colour_b11/search.py

Nothing is searched yet. For each a in A_VALUES this writes the 3-colouring of
{1, ..., N(a) - 1}, N(a) = a^3 + a^2 + 23a + 1, from the proof of Theorem 1.3 of
Ahmed, Zaman and Bright (arXiv:2505.12085), as encoded in their AutoCase script
AutoCase/thm.a.b.b.py (github.com/laminazaman/RadoNumbers). verify.py re-checks that no
colour class has a solution, which confirms R3 >= N(a) for those a and that this record
reads the equation the same way the paper does.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

B = 11
A_VALUES = (17, 18, 19)
RECORD = Path(__file__).with_name("lower_bounds.json")


def conjectured_value(a: int, b: int = B) -> int:
    return a**3 + a**2 + (2 * b + 1) * a + 1


def in_domain(a: int, b: int = B) -> bool:
    """The hypotheses of Conjecture 1.1: coprime, a > b >= 3, a^2 + a + b > b^2 + ab."""
    return a > b >= 3 and math.gcd(a, b) == 1 and a * a + a + b > b * b + a * b


def colour(x: int, a: int, b: int = B) -> int:
    """Colour of x in the Theorem 1.3 colouring: 0 = D, 1 = R, 2 = B (the paper's names)."""
    if x % b != 0:
        if x <= a * b:
            return 1  # R1
        if x <= b * a * a + b * a:
            return 0  # D1
    elif x <= b * b * a:
        return 1 if x % (b * b) == 0 else 2  # R2, B1
    elif x <= b * a * a + b * a:
        return 2  # B2
    return 0 if x <= a**3 + a * a + (b + 1) * a else 1  # D2, R3


def colouring(a: int, b: int = B) -> str:
    return "".join(str(colour(x, a, b)) for x in range(1, conjectured_value(a, b)))


def record(a_values: tuple[int, ...] = A_VALUES) -> dict:
    return {
        "b": B,
        "colors": 3,
        "colourings": [
            {"a": a, "n": conjectured_value(a) - 1, "colouring": colouring(a)} for a in a_values
        ],
    }


def main() -> int:
    for a in A_VALUES:
        assert in_domain(a), a
    RECORD.write_text(json.dumps(record(), indent=1) + "\n", encoding="utf-8")
    print(f"wrote {RECORD.name}: a = {', '.join(map(str, A_VALUES))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
