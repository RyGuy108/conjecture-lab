"""Independently re-check a lower-bound certificate for the Spencer discrepancy constant C_10c.

Run from the repo root:
    uv run python problems/spencer_discrepancy_lower/verify.py            # the recorded result.json
    uv run python problems/spencer_discrepancy_lower/verify.py PATH       # another input, e.g. a control

Input JSON:
    {"n": n, "denominator": D, "matrix": [[a_ij, ...], ...],      # entries a_ij / D
     "disc": [p, q],                                               # claimed disc(A) = p/q
     "record": {"disc": [p0, q0], "n": n0},                        # a bound d0/sqrt(n0)
     "compare": "equal" | "greater", ...}

Checks, all with Python ints: integer data (no floats or bools), D >= 1, A square n x n with
1 <= n <= 22, every |a_ij| <= D (entries in [-1,1]); disc(A) = min over x in {-1,1}^n of
max_i |(Ax)_i| equals p/q exactly, by a Gray-code walk over the 2^(n-1) vectors with x_1 = +1
(x and -x give the same value); and disc(A)/sqrt(n) compared with d0/sqrt(n0) as stated,
via disc^2 * n0 versus d0^2 * n. Exit 0 only if every check passes.
Independent of search.py and of every other file in problems/.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MAX_N = 22


def is_int(x) -> bool:
    return type(x) is int  # rejects bool, float, str


def disc_numerator(rows: list[list[int]]) -> int:
    """min over x in {-1,1}^n of max_i |sum_j rows[i][j] x_j|, integer entries."""
    n = len(rows)
    cols = [[rows[i][j] for i in range(n)] for j in range(n)]
    x = [1] * n
    s = [sum(r) for r in rows]
    best = max(abs(v) for v in s)
    # Gray code over coordinates 1..n-1 (coordinate 0 stays +1).
    for k in range(1, 1 << (n - 1)):
        j = (k & -k).bit_length()  # flip coordinate j in 1..n-1
        c = cols[j]
        if x[j] == 1:
            x[j] = -1
            s = [a - 2 * b for a, b in zip(s, c)]
        else:
            x[j] = 1
            s = [a + 2 * b for a, b in zip(s, c)]
        m = max(map(abs, s))
        if m < best:
            best = m
    return best


def check(data) -> str | None:
    """Return None if the certificate verifies, else the reason it fails."""
    if not isinstance(data, dict):
        return "input is not a JSON object"
    for key in ("n", "denominator", "matrix", "disc", "record", "compare"):
        if key not in data:
            return f"missing field {key}"
    n, den, mat = data["n"], data["denominator"], data["matrix"]
    if not is_int(n) or not 1 <= n <= MAX_N:
        return f"n must be an int in 1..{MAX_N}"
    if not is_int(den) or den < 1:
        return "denominator must be a positive int"
    if not isinstance(mat, list) or len(mat) != n:
        return "matrix must have n rows"
    for row in mat:
        if not isinstance(row, list) or len(row) != n:
            return "matrix must be square n x n"
        for a in row:
            if not is_int(a):
                return f"non-integer entry {a!r}"
            if abs(a) > den:
                return f"entry {a}/{den} outside [-1,1]"
    d = data["disc"]
    if not (isinstance(d, list) and len(d) == 2 and all(map(is_int, d)) and d[1] > 0):
        return "disc must be [p, q] with ints, q > 0"
    claimed = Fraction(d[0], d[1])
    actual = Fraction(disc_numerator(mat), den)
    if actual != claimed:
        return f"disc(A) = {actual}, not the claimed {claimed}"
    rec = data["record"]
    if not isinstance(rec, dict) or "disc" not in rec or "n" not in rec:
        return "record must be {disc: [p0, q0], n: n0}"
    rd, rn = rec["disc"], rec["n"]
    if not (isinstance(rd, list) and len(rd) == 2 and all(map(is_int, rd)) and rd[1] > 0):
        return "record disc must be [p0, q0] with ints, q0 > 0"
    if not is_int(rn) or rn < 1:
        return "record n must be a positive int"
    d0 = Fraction(rd[0], rd[1])
    lhs = actual * actual * rn  # disc^2 * n0
    rhs = d0 * d0 * n  # d0^2 * n
    cmp = data["compare"]
    if cmp == "equal":
        if lhs != rhs:
            return f"disc/sqrt(n) is not equal to the record ({lhs} vs {rhs})"
    elif cmp == "greater":
        if not lhs > rhs:
            return f"disc/sqrt(n) does not beat the record ({lhs} vs {rhs})"
    else:
        return "compare must be 'equal' or 'greater'"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        print(f"verify.py: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    reason = check(data)
    if reason is not None:
        print(f"verify.py: REJECT {path}: {reason}", file=sys.stderr)
        return 1
    print(
        f"verify.py: OK {path}: n = {data['n']}, disc = {data['disc'][0]}/{data['disc'][1]}, "
        f"{data['compare']} to {data['record']['disc'][0]}/{data['record']['disc'][1]}"
        f" / sqrt({data['record']['n']})"
    )
    print(f"CLAIM: C_10c * sqrt({data['n']}) >= {Fraction(*data['disc'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
