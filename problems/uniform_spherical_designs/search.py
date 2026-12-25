"""Find a design and write its certificate: k generic orbits of T, O or I, plus special orbits.

    cd problems/uniform_spherical_designs
    uv run --with numpy --with scipy --with numba --with python-flint python search.py GROUP T_FIRST T_LAST [OUTDIR]

For each degree it takes the smallest orbit structure of the group with at least as many unknowns as equations,
runs Levenberg-Marquardt from random starts (search_numerics.py, double precision), refines to a dyadic
certificate (search_refine.py) and keeps it only if verify.py's test accepts it. An icosahedral design takes 10 s to
a few minutes for t up to 160, a tetrahedral one of degree 100 to 110 up to an hour.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) not in (3, 4) or args[0] not in ("T", "O", "I"):
        print(__doc__, file=sys.stderr)
        return 2
    from search_numerics import search
    from search_refine import V, refine
    from search_table import opts

    group, first, last = args[0], int(args[1]), int(args[2])
    out = Path(args[3]) if len(args) == 4 else Path("found")
    out.mkdir(exist_ok=True)
    for t in range(first, last + 1):
        size, _, k, special, free = min(o for o in opts(group, t) if o[2] > 0)
        x = search(group, t, k, special, 60, 7000 + t, 5400, False)
        if x is None:
            print(f"t = {t}: none found")
            continue
        start = {"group": group, "t": t, "k": k, "special": special, "N": size, "free": free, "X": x.tolist()}
        cert, _ = refine(start)
        error = V.check_certificate(cert)
        print(f"t = {t}: {size} points: {error or 'proved by verify.py'}")
        if error is None:
            (out / f"{group}{t:03d}.json").write_text(json.dumps(cert) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
