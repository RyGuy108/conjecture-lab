"""Tie the refutation behind the knight bound to the statement it is about.

Run from the repo root: uv run python problems/representation_number_chessboards/verify_knight.py [PATH]

knight.json says: the knight graph on the M x N board without the squares "removed" has no k-uniform representing word,
because a certain CNF is unsatisfiable. This script rebuilds that CNF from the definition (PROOF.md, Lemma 12) with its own code
and compares SHA-256. **It does not check that the CNF is unsatisfiable.** That was done outside CI, by an LRAT proof
accepted by cake_lpr and by lrat-check (RESULT.md). It also checks that each board in "at_least" contains the M x N board, so
that the bound R >= k + 1 carries over.
"""

from __future__ import annotations

import hashlib
import json
import sys
from itertools import combinations, permutations
from pathlib import Path

RECORDED = Path(__file__).with_name("knight.json")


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


def check(record: object) -> list[str]:
    if not isinstance(record, dict) or set(record) != {"refutation", "at_least"}:
        raise ValueError("the record must have the keys refutation and at_least")
    e = record["refutation"]
    keys = {"m", "n", "k", "first", "removed", "cnf_sha256", "lrat_sha256", "proof"}
    if not isinstance(e, dict) or set(e) != keys:
        raise ValueError(f"the refutation must have the keys {sorted(keys)}")
    m, n, k = integer(e["m"], 1, 8), integer(e["n"], 1, 8), integer(e["k"], 1, 4)
    removed = e["removed"]
    if not isinstance(removed, list) or len(set(map(str, removed))) != len(removed):
        raise ValueError("removed is not a list of different squares")
    for x in removed:
        integer(x, 0, m * n - 1)
    if integer(e["first"], 0, m * n - 1) in removed:
        raise ValueError("the first letter is a removed square")
    if not isinstance(record["at_least"], list) or not record["at_least"]:
        raise ValueError("at_least is not a non-empty list")
    lines = []
    for b in record["at_least"]:
        if not isinstance(b, dict) or set(b) != {"m", "n", "value"}:
            raise ValueError("a bound needs m, n and value")
        rows, columns = integer(b["m"], 1, 100), integer(b["n"], 1, 100)
        if not ((m <= rows and n <= columns) or (n <= rows and m <= columns)):
            raise ValueError(f"the {rows} x {columns} board does not contain the {m} x {n} board")
        if integer(b["value"], 1, 100) != k + 1:
            raise ValueError(f"the refutation gives the bound {k + 1}, not {b['value']}")
        lines.append(f"CLAIM: R(Knight_{{{rows},{columns}}}) >= {k + 1}")
    if cnf_sha256(m, n, k, e["first"], removed) != e["cnf_sha256"]:
        raise ValueError("the CNF for these parameters has another SHA-256")
    return lines


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        lines = check(json.loads(path.read_text()))
    except (ValueError, OSError) as error:
        print(f"REJECTED {path.name}: {error}")
        return 1
    print("The CNF is the one of the statement. That it is unsatisfiable was checked outside CI only.")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
