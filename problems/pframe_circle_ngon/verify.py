"""Independently re-check the claimed result: Equally spaced lines minimize the p-frame energy of N points on the circle for 2 floor(N/2) - 2 < p < 2 floor(N/2).

Run from the repo root:
    uv run python problems/pframe_circle_ngon/verify.py            # the recorded result
    uv run python problems/pframe_circle_ngon/verify.py PATH       # another input, e.g. a control

Exit 0 only if the input re-verifies the claim. `conjecture-lab check` also runs this on
every file in controls/verify/good/ (must exit 0) and controls/verify/bad/ (must not).
Do not import search.py or any other code in this folder: re-check from the recorded data
with the simplest method that works, so a bug in the search cannot also hide in the check.
Use exact arithmetic only (int, fractions.Fraction, sympy); the check rejects floats.
"""

from __future__ import annotations

import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    print(f"verify.py: not implemented (input {path})", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
