"""Independently re-check a ring loading lower-bound certificate (Schrijver–Seymour–Winkler beta).

Run from the repo root:
    python3 problems/ring_loading_beta/verify.py            # the recorded result.json
    python3 problems/ring_loading_beta/verify.py PATH       # another input, e.g. a control

Input JSON: {"denominator": N, "u": [ints], "v": [ints], "alpha": [p, q], ...}, meaning
u_i/N, v_i/N. Checks: integer data, N >= 1, 0 <= u_i, v_i and u_i + v_i <= N, 1 <= m <= 22,
and that alpha(u, v) = min over all 2^m choices z_i in {v_i, -u_i} of
max_{k=1..m} |P_k - (S - P_k)| equals exactly p/q (so beta >= p/q).
Plain enumeration with Python ints and Fraction; no import from this folder.
Exit 0 only if every check passes.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MAX_M = 22


def is_int(x) -> bool:
    return type(x) is int  # rejects bool, float, str


def alpha_numerator(u: list[int], v: list[int], last_k: int) -> int:
    """min over z of max_{k=1..last_k} |2 P_k - S|, all in numerator units."""
    m = len(u)
    best = None
    for signs in product((0, 1), repeat=m):
        z = [v[i] if s == 0 else -u[i] for i, s in enumerate(signs)]
        total = sum(z)
        prefix = 0
        worst = 0
        for k in range(last_k):
            prefix += z[k]
            worst = max(worst, abs(2 * prefix - total))
        if best is None or worst < best:
            best = worst
    return best


def check(data) -> str | None:
    """Return None if the certificate verifies, else the reason it fails."""
    if not isinstance(data, dict):
        return "top level is not an object"
    n, u, v, a = data.get("denominator"), data.get("u"), data.get("v"), data.get("alpha")
    if not is_int(n) or n < 1:
        return "denominator must be a positive int"
    if not isinstance(u, list) or not isinstance(v, list) or len(u) != len(v):
        return "u and v must be lists of equal length"
    m = len(u)
    if not 1 <= m <= MAX_M:
        return f"m = {m} outside 1..{MAX_M}"
    if not all(is_int(x) for x in u + v):
        return "u and v entries must be ints"
    for i in range(m):
        if u[i] < 0 or v[i] < 0 or u[i] + v[i] > n:
            return f"pair {i + 1} violates 0 <= u, v and u + v <= 1"
    if not (isinstance(a, list) and len(a) == 2 and all(is_int(x) for x in a) and a[1] > 0):
        return "alpha must be [p, q] with ints, q > 0"
    claimed = Fraction(a[0], a[1])
    got = Fraction(alpha_numerator(u, v, m), n)
    if got != claimed:
        return f"alpha is {got}, not the claimed {claimed}"
    print(f"m = {m}, N = {n}: alpha = {got} (k = 1..m); "
          f"k = 1..m-1 convention gives {Fraction(alpha_numerator(u, v, m - 1), n)}")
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
    if reason:
        print(f"verify.py: REJECT {path.name}: {reason}", file=sys.stderr)
        return 1
    print(f"verify.py: OK {path.name}: beta >= {Fraction(data['alpha'][0], data['alpha'][1])}")
    print(f"CLAIM: beta >= {Fraction(data['alpha'][0], data['alpha'][1])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
