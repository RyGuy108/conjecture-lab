"""Write result.json for kneser_damage_number: the damage numbers from the formula of PROOF.md, and 5 for KG(5, 2).

    uv run python problems/kneser_damage_number/search.py

verify.py recomputes the rows under `values` from the game. The rows under `off_ci` come from offci/closed_family.cpp
(lower bound) and the cop's strategy (upper bound); see RESULT.md.
"""

from __future__ import annotations

import json
from math import comb
from pathlib import Path


def damage(n: int, k: int) -> int:
    """2 C(n-2, k-1), proved for n >= 2k+2; for n = 2k+1 it is only the upper bound (5 instead of 6 for k = 2)."""
    return 5 if (n, k) == (5, 2) else 2 * comb(n - 2, k - 1)


def record(k2_to: int = 14, k3_to: int = 10) -> dict:
    cases = [(n, 2) for n in range(5, k2_to + 1)] + [(n, 3) for n in range(7, k3_to + 1)]
    return {
        "k2_to": k2_to,
        "k3_to": k3_to,
        "values": [[n, k, damage(n, k)] for n, k in cases],
        "off_ci": [[9, 4, damage(9, 4)]],
    }


if __name__ == "__main__":
    data = record()
    rows = lambda key: ",\n".join("    " + json.dumps(row) for row in data[key])
    head = f'{{\n  "k2_to": {data["k2_to"]},\n  "k3_to": {data["k3_to"]},\n'
    body = f'  "values": [\n{rows("values")}\n  ],\n  "off_ci": [\n{rows("off_ci")}\n  ]\n}}\n'
    Path(__file__).with_name("result.json").write_text(head + body)
