"""Find and certify T-symmetric spherical t-designs for 52 <= t <= 54.

Run from the repo root:
    uv run python problems/tetrahedral_spherical_designs_52_54/search.py t [STARTS] [SEED]
    (recorded certificates: seed 1000 + t; see RESULT.md)

The method is problems/symmetric_spherical_designs/search_harmonic.py (Levenberg-Marquardt on
the Weyl sums of orthonormal real spherical harmonics over k generic orbits of the chiral
tetrahedral group T, then search.py's 80-digit Newton step and Krawczyk test); this wrapper
writes the certificate into this problem's certificates/. verify.py re-checks it
independently and loads none of that code.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).parent
# loaded under a private name, without touching sys.path (other problems import their own
# top-level `search`)
_spec = importlib.util.spec_from_file_location(
    "_symmetric_spherical_designs_search_harmonic",
    HERE.parent / "symmetric_spherical_designs" / "search_harmonic.py",
)
search_harmonic = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(search_harmonic)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    t = args[0]
    starts = args[1] if len(args) > 1 else "8"
    seed = args[2] if len(args) > 2 else str(1000 + int(t))
    return search_harmonic.main(["T", t, starts, seed, str(HERE / "certificates")])


if __name__ == "__main__":
    raise SystemExit(main())
