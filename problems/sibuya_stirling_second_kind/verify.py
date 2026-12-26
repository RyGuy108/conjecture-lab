"""Independently re-check the record for Sibuya's (3.5) for Stirling numbers of the second kind.

Run from the repo root:
    uv run python problems/sibuya_stirling_second_kind/verify.py            # result.json
    uv run python problems/sibuya_stirling_second_kind/verify.py PATH       # another record, e.g. a control

What is checked, in Python integers, with S(n, m) from the recurrence S(n+1, m) = m S(n, m) + S(n, m-1):
  1. (3.5), that is (m-1)^2 (n-m) S(n,m)^2 > m^2 (n-m+1) S(n,m-1) S(n,m+1), for 3 <= n <= n_to, 2 <= m <= n-1.
  2. The finite cases left over in PROOF.md, section 4 (m = 2, n <= 9 and m = 3, n <= 8), with both sides as recorded.
  3. The complete list of (n, m) with n <= n_to at which the bound R > f of PROOF.md fails. It must lie inside the
     cases of 2, so that no other pair rests on it.
The theorem for all n is the written proof in PROOF.md; this script does not prove it. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"n_from", "n_to", "small_cases", "ratio_bound_fails"}
LIMIT = 1000


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object) -> bool:
    return type(x) is int


def check(record: object) -> int:
    need(type(record) is dict and set(record) == KEYS, "wrong keys")
    n_to = record["n_to"]
    need(whole(record["n_from"]) and record["n_from"] == 3, "the range must start at n = 3")
    need(whole(n_to) and 9 <= n_to <= LIMIT, f"n_to must be an integer from 9 to {LIMIT}")
    small: list[list[object]] = []
    fails: list[list[int]] = []
    row = [0, 1, 1, 0]  # S(2, 0), S(2, 1), S(2, 2), S(2, 3)
    for n in range(3, n_to + 1):
        row = [0] + [m * row[m] + row[m - 1] for m in range(1, n)] + [1, 0]
        for m in range(2, n):
            left = (m - 1) ** 2 * (n - m) * row[m] ** 2
            right = m * m * (n - m + 1) * row[m - 1] * row[m + 1]
            need(left > right, f"(3.5) fails at n = {n}, m = {m}")
            if m == 2 and n <= 9 or m == 3 and n <= 8:
                small.append([n, m, str(left), str(right)])
            d = n - m
            if 2 * m * m * (d + 1) * row[m - 1] <= (m - 1) * (m**3 - d * (m * m - m - 1)) * row[m]:
                fails.append([n, m])
    # compared as text, since 3.0 == 3 and True == 1 in Python
    need(json.dumps(record["small_cases"]) == json.dumps(small), "small_cases differs from the recomputed list")
    need(json.dumps(record["ratio_bound_fails"]) == json.dumps(fails), "ratio_bound_fails differs from the recomputed list")
    covered = {(case[0], case[1]) for case in small}
    need(all((n, m) in covered for n, m in fails), "the bound fails outside the small cases")
    return n_to


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        n_to = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print("small cases of PROOF.md, section 4, and the list of pairs where R > f fails: as recorded")
    print(f"CLAIM: {statement(n_to)}")
    return 0


def statement(n_to: int) -> str:
    return f"(m-1)^2/(n-m+1) * S(n,m)/S(n,m-1) is strictly decreasing in m, 2 <= m <= n, for every n from 3 to {n_to}"


if __name__ == "__main__":
    raise SystemExit(main())
