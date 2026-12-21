"""Seed CaDiCaL's initial phases from the recorded K_25 colouring of row 6, by renaming
literals: write the n = 26 CNF with the polarity of every variable flipped where the seed is
blue, so that the seed is the all-true assignment (CaDiCaL's default initial phase).

    python3 seed_flip.py RESULT_JSON T CNF_IN CNF_OUT FLIPS_OUT

The seed is the recorded K_25 colouring (row 6 entry of RESULT_JSON) with a new vertex T+1
inserted right after vertex T as its twin (pair {a, T+1} gets the colour of {a, T}; the pair
{T, T+1} is red); old vertices above T move up by one. FLIPS_OUT gets the sorted list of
flipped variables; a model m of CNF_OUT maps back to the original CNF by negating the flipped
variables. Search-side code (evidence only).
"""

from __future__ import annotations

import itertools
import json
import sys

N = 26


def seed_assignment(red25: set[tuple[int, int]], t: int, n: int = N) -> dict[int, bool]:
    def old(v: int) -> int:
        return v if v <= t else v - 1

    seed = {}
    for k, (i, j) in enumerate(itertools.combinations(range(1, n + 1), 2)):
        a, b = old(i), old(j)
        seed[k + 1] = True if a == b else (min(a, b), max(a, b)) in red25
    return seed


def flip_lines(lines: list[str], flip: set[int]) -> list[str]:
    return [lines[0]] + [" ".join(str(-x if abs(x) in flip else x) for x in map(int, ln.split()))
                         for ln in lines[1:]]


def main(argv: list[str]) -> int:
    rec = [r for r in json.load(open(argv[0]))["lower_bounds"] if r["row"] == 6][0]
    t = int(argv[1])
    seed = seed_assignment({tuple(e) for e in rec["red_edges"]}, t)
    assert seed[1], "pair {1,2} must be red to match the CNF's unit clause"
    flip = {v for v, val in seed.items() if not val}
    lines = open(argv[2]).read().splitlines()
    with open(argv[3], "w") as f:
        f.write("\n".join(flip_lines(lines, flip)) + "\n")
    json.dump(sorted(flip), open(argv[4], "w"))
    print(len(flip), "flipped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
