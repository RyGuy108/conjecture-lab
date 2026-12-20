"""Find and certify T-symmetric spherical t-designs for 56 <= t <= 60.

Run from the repo root:
    uv run python problems/tetrahedral_spherical_designs_high/search.py t [STARTS] [SEED]
    (recorded certificates: seed 1000 + t; see RESULT.md)

The method is problems/symmetric_spherical_designs/search_harmonic.py (Levenberg-Marquardt on
the Weyl sums of orthonormal real spherical harmonics over k generic orbits of the chiral
tetrahedral group T, then search.py's 80-digit Newton step and Krawczyk test); this wrapper
writes the certificate into this problem's certificates/. verify.py re-checks it
independently and loads none of that code.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "symmetric_spherical_designs"))
import search_harmonic  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    t = args[0]
    starts = args[1] if len(args) > 1 else "8"
    seed = args[2] if len(args) > 2 else str(1000 + int(t))
    return search_harmonic.main(["T", t, starts, seed, str(HERE / "certificates")])


if __name__ == "__main__":
    raise SystemExit(main())
