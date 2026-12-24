"""Tie the refutations behind the knight bounds to the statements they are about.

Run from the repo root: uv run python problems/representation_number_chessboards/verify_knight.py [PATH]

Each entry of "refutations" in knight.json says: the knight graph on the M x N board without the squares "removed" has no
k-uniform representing word, because a certain CNF is unsatisfiable. This script rebuilds that CNF from the definition
(PROOF.md, Lemma 12) with its own code, compares SHA-256 with the record, and accepts only the hashes in PROVED below.
**It does not check that a CNF is unsatisfiable.** For the hashes in PROVED that was done outside CI, by LRAT proofs accepted by
cake_lpr and by lrat-check (RESULT.md); for any other formula, for example a satisfiable one with its right hash, the
script says no. It also checks that each board in "at_least" contains the board of a refutation, so that the bound
R >= k + 1 carries over.
"""

from __future__ import annotations

import hashlib
import json
import sys
from itertools import combinations, permutations
from pathlib import Path

RECORDED = Path(__file__).with_name("knight.json")

# SHA-256 of the CNFs whose LRAT proofs were accepted by cake_lpr and lrat-check on 2026-12-24, outside CI (RESULT.md).
PROVED = {
    "a6dfc63700b807b93b65c9a5e11acb5c5d45e80c7fd8d8e32b884803747be333",  # 5 x 6 without its corners, k = 3
    "a49f687b44f37a09fbe27ac1f5f3561ff7a16241b873485c8079a70c979a52b2",  # 4 x 8, k = 3
}


def integer(value: object, low: int, high: int) -> int:
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{str(value)[:40]} is not an integer in [{low}, {high}]")
    return value


def cnf_sha256(m: int, n: int, k: int, first: int, removed: list[int]) -> str:
    """Letters are the squares left. Variable for each two occurrences of different letters, numbered by position
    among the pairs of occurrences in lexicographic order; then one variable for each edge."""
    squares = [x for x in range(m * n) if x not in removed]
    index = {x: i for i, x in enumerate(squares)}
    total = len(squares) * k

    def code(x: int, i: int) -> int:
        return index[x] * k + i

    table: dict[tuple[int, int], int] = {}
    for a in range(total):
        for b in range((a // k + 1) * k, total):
            table[a, b] = len(table) + 1

    def less(a: int, b: int) -> int:
        return table[a, b] if a < b else -table[b, a]

    lines = []
    for a, b, c in combinations(range(total), 3):
        if a // k < b // k < c // k:
            ab, bc, ac = less(a, b), less(b, c), less(a, c)
            lines.append(f"{-ab} {-bc} {ac} 0\n{ab} {bc} {-ac} 0\n")
    for x, y in permutations(squares, 2):
        for i in range(k):
            for j in range(k - 1):
                lines.append(f"{-less(code(x, i), code(y, j))} {less(code(x, i), code(y, j + 1))} 0\n")
    extra = len(table)
    for x, y in combinations(squares, 2):
        sides = []
        for p, q in ((x, y), (y, x)):  # the pattern p q p q ... : p_i < q_i, then q_i < p_(i+1)
            sides.append(
                [less(code(p, i), code(q, i)) for i in range(k)]
                + [less(code(q, i), code(p, i + 1)) for i in range(k - 1)]
            )
        if sorted((abs(x // n - y // n), abs(x % n - y % n))) == [1, 2]:
            extra += 1
            lines += [f"{sign * extra} {lit} 0\n" for sign, side in zip((-1, 1), sides) for lit in side]
        else:
            lines += [" ".join(str(-lit) for lit in side) + " 0\n" for side in sides]
    lines += [f"{less(code(first, 0), code(x, 0))} 0\n" for x in squares if x != first]
    text = "".join(lines)
    return hashlib.sha256(f"p cnf {extra} {text.count(chr(10))}\n{text}".encode()).hexdigest()


def check_refutation(e: object) -> tuple[int, int, int]:
    keys = {"m", "n", "k", "first", "removed", "cnf_sha256", "lrat_sha256", "proof"}
    if not isinstance(e, dict) or set(e) != keys:
        raise ValueError(f"a refutation must have the keys {sorted(keys)}")
    m, n, k = integer(e["m"], 1, 8), integer(e["n"], 1, 8), integer(e["k"], 1, 4)
    removed = e["removed"]
    if not isinstance(removed, list) or len(set(map(str, removed))) != len(removed):
        raise ValueError("removed is not a list of different squares")
    for x in removed:
        integer(x, 0, m * n - 1)
    if integer(e["first"], 0, m * n - 1) in removed:
        raise ValueError("the first letter is a removed square")
    if cnf_sha256(m, n, k, e["first"], removed) != e["cnf_sha256"]:
        raise ValueError(f"{m} x {n}, k = {k}: the CNF for these parameters has another SHA-256")
    if e["cnf_sha256"] not in PROVED:
        raise ValueError(f"{m} x {n}, k = {k}: no checked proof is known for this CNF")
    return m, n, k


def check(record: object) -> list[str]:
    if not isinstance(record, dict) or set(record) != {"refutations", "at_least"}:
        raise ValueError("the record must have the keys refutations and at_least")
    for key in ("refutations", "at_least"):
        if not isinstance(record[key], list) or not record[key]:
            raise ValueError(f"{key} is not a non-empty list")
    refuted = [check_refutation(e) for e in record["refutations"]]
    lines = []
    for b in record["at_least"]:
        if not isinstance(b, dict) or set(b) != {"m", "n", "value"}:
            raise ValueError("a bound needs m, n and value")
        rows, columns = integer(b["m"], 1, 100), integer(b["n"], 1, 100)
        inside = [k for m, n, k in refuted if (m <= rows and n <= columns) or (n <= rows and m <= columns)]
        if not inside:
            raise ValueError(f"the {rows} x {columns} board contains no board of a refutation")
        if integer(b["value"], 1, 100) != max(inside) + 1:
            raise ValueError(f"the refutations give the bound {max(inside) + 1}, not {b['value']}")
        lines.append(f"CLAIM: R(Knight_{{{rows},{columns}}}) >= {b['value']}")
    return lines


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        lines = check(json.loads(path.read_text()))
    except (ValueError, OSError) as error:
        print(f"REJECTED {path.name}: {error}")
        return 1
    print("Each CNF is the one of its statement and is one of those whose LRAT proofs were accepted by cake_lpr and")
    print("lrat-check outside CI. This script does not check that they are unsatisfiable; the bounds rest on those proofs.")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
