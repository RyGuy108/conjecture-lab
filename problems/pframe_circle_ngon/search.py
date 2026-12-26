"""Search for examples or counterexamples: Equally spaced lines minimize the p-frame energy of N points on the circle for 2 floor(N/2) - 2 < p < 2 floor(N/2).

Run from the repo root: uv run python problems/pframe_circle_ngon/search.py

Write whatever verify.py needs to re-check a result (a witness, a counterexample, a bound)
to a data file in this folder.
"""

from __future__ import annotations


def main() -> int:
    raise NotImplementedError("define the search space and implement the search")


if __name__ == "__main__":
    raise SystemExit(main())
