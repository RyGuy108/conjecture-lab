"""Pick run parameters for each free-fall orbit and record the ones verify.py certifies.

Run from the repo root:
    uv run python problems/three_body_orbit_proofs/search.py NAME [NAME ...] [--out PATH]
    uv run python problems/three_body_orbit_proofs/search.py all --out result.json

For each named seed it tries the parameter presets in order (precision, Taylor orders, box
radii, and for the brake test at T/2 the three velocity components) and keeps the first that
verify.py's certify() accepts. Seeds listed in SYMMETRY use the reflection test at T/4
instead of the brake test at T/2 (verify.py's docstring and RESULT.md state the lemma).
Seeds that no preset certifies are reported and left out of the output.
Runs the seeds in parallel processes. The seeds are copied from Hristov, Hristova,
Dmitrašinović and Tanikawa, arXiv:2308.16159, Tables 1 and 2 (35 significant digits).
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent

_spec = importlib.util.spec_from_file_location("three_body_verify", HERE / "verify.py")
verify = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(verify)

# name: (x, y, T, where it comes from)
SEEDS = {
    "selfdual_1": (
        "0.26853656879186094505164950733431843e-2",
        "0.42051392341346323788698432377477461e0",
        "0.17803915330283836111234811629291376e1",
        "arXiv:2308.16159 Table 2, self-dual orbit 1 (control: certified by Takimoto 2026 as Euler row 1)",
    ),
    "table1_ic2": (
        "0.20815094099721241496659892075009882e-4",
        "0.18872009777437048186293267026882646e0",
        "0.13906231911063024951694149536454744e1",
        "arXiv:2308.16159 Table 1, i.c. 2 (same orbit as i.c. 1)",
    ),
    "table1_ic4": (
        "0.61578935253763924971145321654327012e-3",
        "0.64969497713782767052402395395661754e-1",
        "0.14078864983457596220282927174180473e1",
        "arXiv:2308.16159 Table 1, i.c. 4 (same orbit as i.c. 3)",
    ),
    "selfdual_4": (
        "0.19608584373815407759186511872283212e0",
        "0.12660087703751815111408497535170496e0",
        "0.19217736055334080320628254532331719e1",
        "arXiv:2308.16159 Table 2, self-dual orbit 4",
    ),
    "selfdual_5": (
        "0.21274288450316301296609635701735616e0",
        "0.17736655380296837596730716436202892e0",
        "0.19915034464414970230624542166422446e1",
        "arXiv:2308.16159 Table 2, self-dual orbit 5",
    ),
    "selfdual_6": (
        "0.18896979078998075365597202763735798e0",
        "0.10009595939299847925976966044966423e0",
        "0.18986434607202684769707963605898842e1",
        "arXiv:2308.16159 Table 2, self-dual orbit 6",
    ),
    "selfdual_7": (
        "0.15490107430442084270412195964824131e0",
        "0.64608703728749114087928822042577474e0",
        "0.47578526770531448171326235767256789e1",
        "arXiv:2308.16159 Table 2, self-dual orbit 7",
    ),
}

# Reflection-type self-dual orbits: the symmetry that fixes the state at T/4 (a float check
# showed the conditions vanish there; verify.py proves it). Self-dual 5 also has the syzygy
# symmetry; it stays recorded with the brake test, and controls/verify/good/selfdual_5_syzygy.json
# checks it the other way.
SYMMETRY = {"selfdual_4": "syzygy", "selfdual_6": "syzygy", "selfdual_7": "isosceles"}

# Cheapest first. order and var_order are the Taylor orders of the flow and of its derivative.
PRESETS = [
    {"bits": 192, "order": 24, "var_order": 12, "step_tol_bits": 140, "radius_exp": 90, "radius_T_exp": 90},
    {"bits": 192, "order": 24, "var_order": 12, "step_tol_bits": 150, "radius_exp": 90, "radius_T_exp": 90},
    {"bits": 224, "order": 24, "var_order": 12, "step_tol_bits": 180, "radius_exp": 90, "radius_T_exp": 90},
]
COMPONENTS = [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]]


def short_lower_bound(q: Fraction) -> Fraction:
    """A decimal lower bound for q > 0 within a factor 2."""
    k = 1
    while True:
        lb = Fraction((q.numerator * 10**k) // q.denominator, 10**k)
        if lb > 0 and 2 * lb > q:
            return lb
        k += 1


def attempt(name: str) -> tuple[str, dict | None, list[str]]:
    x, y, T, source = SEEDS[name]
    notes = []
    test = SYMMETRY.get(name)
    for preset in PRESETS:
        for comps in [None] if test else COMPONENTS:
            orb = {"name": name, "source": source, "x": x, "y": y, "T": T, **preset}
            if test:
                orb["test"] = test
            else:
                orb["components"] = comps
            t0 = time.monotonic()
            try:
                res = verify.certify(orb)
            except (verify.Fail, ArithmeticError) as exc:
                notes.append(f"{name} {preset} {comps or test}: {exc} ({time.monotonic() - t0:.0f} s)")
                if "nondegeneracy" in str(exc) or "singular" in str(exc):
                    continue  # another choice of components may work
                break  # a different preset is needed
            lb = short_lower_bound(res["min_sq_dist"])
            orb["min_sq_dist_at_least"] = f"{lb.numerator}/{lb.denominator}"
            notes.append(f"{name}: certified with {preset} {comps or test} in {time.monotonic() - t0:.0f} s")
            return name, orb, notes
    return name, None, notes


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else list(argv)
    out = HERE / "result.json"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i : i + 2]
    names = list(SEEDS) if args in ([], ["all"]) else args
    unknown = [n for n in names if n not in SEEDS]
    if unknown:
        print(f"unknown seeds: {unknown}; known: {list(SEEDS)}", file=sys.stderr)
        return 2
    with ProcessPoolExecutor(max_workers=min(len(names), os.cpu_count() or 1)) as pool:
        results = list(pool.map(attempt, names))
    orbits = []
    for _, orb, notes in results:
        for line in notes:
            print(line)
        if orb is not None:
            orbits.append(orb)
    out.write_text(json.dumps({"orbits": orbits}, indent=1) + "\n")
    print(f"wrote {len(orbits)} of {len(names)} orbits to {out}")
    return 0 if orbits else 1


if __name__ == "__main__":
    raise SystemExit(main())
