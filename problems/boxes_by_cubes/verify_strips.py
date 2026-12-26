"""Prove every list of lengths in result.json, also the ones that verify.py checks only for their form.

    python problems/boxes_by_cubes/verify_strips.py [PATH]      # a few minutes of processor time, needs g++

For each entry of `strips` strip_check.cpp explores the slice graph of the cross-section h x y (PROOF.md, Lemma 3) and proves
that the box h x y x z is tiled by cubes of side at least 2 exactly when z is a sum of the recorded generators, for every z.
That program was written for this check: it shares no code with strip.cpp, which found the lists, or with verify.py, and
covers the lengths in another way (its first lines give the argument). The number of nodes that it finds must equal `states`.
PATH may be any file with a list `strips` in the format of result.json. Integers only.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent


def is_int(x: object, low: int) -> bool:
    return isinstance(x, int) and not isinstance(x, bool) and x >= low


def check_form(strips: object) -> list[dict]:
    if not isinstance(strips, list) or not strips:
        raise ValueError("no strips")
    for s in strips:
        if set(s) != {"h", "y", "states", "generators", "ci"} or not isinstance(s["generators"], list):
            raise ValueError(f"malformed strip {s}")
        if not (is_int(s["h"], 2) and is_int(s["y"], s["h"]) and is_int(s["states"], 1) and isinstance(s["ci"], bool)):
            raise ValueError(f"malformed strip {s}")
        if not all(is_int(g, 2) for g in s["generators"]):
            raise ValueError(f"malformed generators in {s}")
    sides = [(s["h"], s["y"]) for s in strips]
    if len(set(sides)) != len(sides):
        raise ValueError("a cross-section is listed twice")
    return strips


def prove(program: Path, strip: dict) -> None:
    h, y, gens = strip["h"], strip["y"], strip["generators"]
    run = subprocess.run([program, *map(str, [h, y, *gens])], capture_output=True, text=True, check=False)
    if run.returncode or run.stdout.split() != ["PROVED", str(h), str(y), str(strip["states"])]:
        raise ValueError(f"{h} x {y} with generators {gens} and {strip['states']} states: exit {run.returncode}, {run.stdout.strip()!r}")


def main(argv: list[str]) -> int:
    path = Path(argv[0]) if argv else HERE.joinpath("result.json")
    try:
        strips = check_form(json.loads(path.read_text())["strips"])
        with tempfile.TemporaryDirectory() as folder:
            program = Path(folder).joinpath("strip_check")
            subprocess.run(["g++", "-O2", "-std=c++20", "-o", program, HERE.joinpath("strip_check.cpp")], check=True)
            with ThreadPoolExecutor(os.cpu_count()) as pool:  # the largest graphs first
                list(pool.map(lambda s: prove(program, s), sorted(strips, key=lambda s: -s["states"])))
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        print(f"REJECTED: {error}")
        return 1
    seven = {s["y"] for s in strips if s["h"] == 7}
    last = 6
    while last + 1 in seven:
        last += 1
    print(f"{len(strips)} lists proved, the largest graph with {max(s['states'] for s in strips)} nodes up to symmetry")
    print(
        f"CLAIM: for each of the {len(strips)} cross-sections h x y listed in result.json, among them 7 x y for y = 7 to {last}, "
        "the box h x y x z is tileable exactly when z is a sum of the recorded generators, for every z"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
