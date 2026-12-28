"""Write the example of PROOF.md, Theorem 1 (b), with two unary operations, to result.json.

Run from the repo root: uv run python problems/p_compatible_finite_basis/search.py [OUTPUT]

The seven code words are f f g^i f g^(9-i) for i = 1, ..., 7. The record holds the five identities that define the variety K, as pairs of
words, and the two sides of the identities I_n for n = 0, ..., 8. A word u stands for the term u(x), first letter outermost.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

LAST = 8
P, Q, A, B, T, S, C = ("ff" + "g" * i + "f" + "g" * (9 - i) for i in range(1, 8))
IDENTITIES = [[P, "g" + C + A], [Q, "g" + C + B], [A + T, T + A], [B + T, T + B], [A + S, B + S]]


def record(last: int = LAST) -> dict[str, object]:
    return {"identities": IDENTITIES, "consequences": [[P + T * n + S, Q + T * n + S] for n in range(last + 1)]}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else Path(__file__).with_name("result.json")
    path.write_text(json.dumps(record(), indent=1) + "\n")
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
