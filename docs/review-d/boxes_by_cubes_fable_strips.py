"""Reviewer's check of the 80 lists of boxes_by_cubes (review of 2026-12-26, second part).

    uv run python docs/review-d/boxes_by_cubes_fable_strips.py              # all 80 lists, about one minute on 8 cores, 2 GB
    uv run python docs/review-d/boxes_by_cubes_fable_strips.py --plain      # the same without symmetry: about 5 minutes, 10 GB
    uv run python docs/review-d/boxes_by_cubes_fable_strips.py --self-test  # wrong lists must be noticed
    ... [RESULT_JSON]                                                        # another record in place of result.json

It compiles boxes_by_cubes_fable_strips.c (needs cc) and runs it once for each entry of `strips`. That program shares no
code with the problem folder; its first lines give the argument. It covers every length z by least lengths in each class
modulo the least generator, which is another way than the ones of verify.py and strip_check.cpp. Nothing is taken from
`problems/`: only result.json is read. In the default run the number of profiles up to symmetry must equal `states`.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECORD = HERE.parents[1] / "problems" / "boxes_by_cubes" / "result.json"

# (h, y, generators, the right answer): wrong lists next to the right ones
SELF_TEST = [
    (7, 23, [30], True),
    (7, 23, [31], False),
    (7, 23, [30, 31], False),
    (7, 23, [], False),
    (7, 23, [60], False),
    (7, 13, [30, 42], True),
    (7, 13, [30], False),
    (7, 13, [42], False),
    (7, 13, [30, 42, 72], False),
    (7, 13, [30, 42, 108], False),
    (7, 8, [], True),
    (7, 8, [56], False),
    (7, 27, [42, 70, 72, 80, 110, 146, 176, 178], True),
    (7, 27, [42, 70, 72, 80, 110, 146, 176], False),
    (7, 27, [42, 70, 80, 110, 146, 176, 178], False),
    (10, 14, [2], True),
    (10, 14, [4], False),
    (10, 14, [2, 3], False),
    (11, 11, [11, 30], True),
    (11, 11, [11, 30, 31], False),
]


def build(folder: str) -> Path:
    program = Path(folder) / "strips"
    subprocess.run(["cc", "-O2", "-o", program, HERE / "boxes_by_cubes_fable_strips.c"], check=True)
    return program


def ask(program: Path, flags: list[str], h: int, y: int, gens: list[int]) -> tuple[bool, int, str]:
    run = subprocess.run([program, *flags, *map(str, (h, y, *gens))], capture_output=True, text=True, check=False)
    words = run.stdout.split()
    if run.returncode == 0 and words[:3] == ["RIGHT", str(h), str(y)]:
        return True, int(words[3]), run.stdout.strip()
    if run.returncode == 1 and words[:1] == ["WRONG"]:
        return False, 0, run.stdout.strip()
    raise SystemExit(f"{h} x {y}: exit {run.returncode}, {run.stdout.strip()!r}")


def main(argv: list[str]) -> int:
    plain = "--plain" in argv
    self_test = "--self-test" in argv
    paths = [a for a in argv if not a.startswith("--")]
    with tempfile.TemporaryDirectory() as folder:
        program = build(folder)
        if self_test:
            missed = 0
            for h, y, gens, right in SELF_TEST:
                for flags in (["-s"], [], ["-s", "-a"]):
                    answer, _, text = ask(program, flags, h, y, gens)
                    missed += answer != right
                    print(f"{'ok  ' if answer == right else 'MISSED'} {' '.join(flags) or 'plain':5} {h} x {y} {gens}: {text}")
            print(f"self-test: {len(SELF_TEST)} lists in three ways, {missed} wrong answers")
            return 1 if missed else 0
        strips = json.loads((Path(paths[0]) if paths else RECORD).read_text())["strips"]
        strips.sort(key=lambda s: -s["states"])
        flags = [] if plain else ["-s"]
        with ThreadPoolExecutor(2 if plain else 6) as pool:
            answers = list(pool.map(lambda s: ask(program, flags, s["h"], s["y"], s["generators"]), strips))
    failures = 0
    for s, (right, nodes, text) in zip(strips, answers):
        good = right and (plain or nodes == s["states"])
        failures += not good
        if not good:
            print(f"FAILED {s['h']} x {s['y']} {s['generators']} with {s['states']} states: {text}")
    total = sum(nodes for _, nodes, _ in answers)
    print(
        f"{len(strips)} lists, {failures} wrong; {total} profiles in all, "
        + ("without symmetry" if plain else "up to symmetry, each number equal to `states`" if not failures else "up to symmetry")
    )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
