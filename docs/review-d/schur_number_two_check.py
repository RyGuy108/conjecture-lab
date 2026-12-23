"""Account D review, 2026-12-22: S(2) = 4 from the definition, with code separate from verify.py.

A colouring of {1..n} is given as a set A (colour 0); colour 1 is the complement B. It is
Schur-free when neither class contains x, y, z (x = y allowed) with x + y = z, that is when
(A + A) does not meet A and (B + B) does not meet B. The script

  1. checks the recorded witness for n = 4,
  2. lists every Schur-free 2-colouring for n = 1..4 and finds none for n = 5..12,
  3. prints the forced deduction for n = 5 that a reader can follow by hand.

Run from the repo root: uv run python docs/review-d/schur_number_two_check.py
"""
import json
from itertools import combinations
from pathlib import Path


def sum_free(cls: frozenset, n: int) -> bool:
    return not any(x + y in cls for x in cls for y in cls if x + y <= n)


def schur_free_colourings(n: int) -> list[frozenset]:
    ground = range(1, n + 1)
    out = []
    for size in range(n + 1):
        for a in combinations(ground, size):
            a = frozenset(a)
            if sum_free(a, n) and sum_free(frozenset(ground) - a, n):
                out.append(a)
    return out


record = json.loads((Path(__file__).resolve().parents[2] / "problems/schur_number_two/witness.json").read_text())
assert record["n"] == 4 and record["colors"] == 2 and len(record["coloring"]) == 4
assert all(type(c) is int and c in (0, 1) for c in record["coloring"])
witness = frozenset(i + 1 for i, c in enumerate(record["coloring"]) if c == 0)
assert sum_free(witness, 4) and sum_free(frozenset(range(1, 5)) - witness, 4)
print("witness colour classes:", sorted(witness), sorted(set(range(1, 5)) - witness), "Schur-free on 1..4")

counts = {n: len(schur_free_colourings(n)) for n in range(1, 13)}
print("number of Schur-free 2-colourings of 1..n:", counts)
assert counts[4] == 2 and all(counts[n] > 0 for n in range(1, 5))
assert all(counts[n] == 0 for n in range(5, 13))
assert set(schur_free_colourings(4)) == {frozenset({1, 4}), frozenset({2, 3})}

print("by hand for n = 5: say 1 is red; 1+1=2 makes 2 blue; 2+2=4 makes 4 red; 1+4=5 makes 5 blue;"
      " 1+3=4 makes 3 blue; then 2+3=5 is all blue.")
print("ok: S(2) = 4")
