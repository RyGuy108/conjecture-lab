"""Write the weights of the norm of PROOF.md, Theorem 1, for w(n) = 1 + floor(log_4 n), for verify.py.

Run from the repo root: uv run python problems/markov_norm_properties/search.py [OUT]

The norm of a_0 + a_1 z + ... is the sum of b_k |a_k|. The record holds b_0, ..., b_n for n = 2 * 4^LEVELS, each as [base, exponent].
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

LEVELS = 4


def weights(levels: int) -> list[list[int]]:
    out = [[1, 0] for _ in range(2 * 4**levels + 1)]
    for j in range(1, levels + 1):
        for k in range(4**j, 2 * 4**j):
            out[k] = [1 + j, 2 * 4**j - k]
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    record = {"weights": weights(LEVELS)}
    print(f"weights for degrees 0 to {len(record['weights']) - 1}")
    out.write_text(json.dumps(record) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
