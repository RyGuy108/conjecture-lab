"""Re-check the recorded lower-bound colourings for R3(ax + 11y = 11z).

Run from the repo root:
    uv run python problems/rado_three_colour_b11/verify.py         # lower_bounds.json
    uv run python problems/rado_three_colour_b11/verify.py PATH    # another record, e.g. a control

For each entry {a, n, colouring} the record must give a 3-colouring of {1, ..., n}, with
n = a^3 + a^2 + 23a, for an a that meets the hypotheses of the conjecture, such that no
colour class holds x, y, z (not necessarily distinct) with a*x + 11*y = 11*z. That shows
R3 > n, the conjectured lower bound for that a. It says nothing about the upper bound.
No solver and no code from search.py. Exits 0 only if every entry passes.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Sequence
from pathlib import Path

RECORDED = Path(__file__).with_name("lower_bounds.json")
B = 11


def gcd(m: int, n: int) -> int:
    while n:
        m, n = n, m % n
    return m


def monochromatic_solution(a: int, colours: Sequence[int]) -> tuple[int, int, int] | None:
    """colours[i - 1] is the colour of i. a*x + 11*y = 11*z with gcd(a, 11) = 1 forces
    x = 11t, and then z = a*t + y."""
    n = len(colours)
    for t in range(1, n // B + 1):
        x = B * t
        for y in range(1, n - a * t + 1):
            z = a * t + y
            if colours[x - 1] == colours[y - 1] == colours[z - 1]:
                return x, y, z
    return None


def check_entry(entry: object) -> str | None:
    if not isinstance(entry, dict) or set(entry) != {"a", "n", "colouring"}:
        return f"entry {entry!r:.80} is not {{a, n, colouring}}"
    a, n, text = entry["a"], entry["n"], entry["colouring"]
    if type(a) is not int or type(n) is not int or not isinstance(text, str):
        return f"entry for a = {a!r} has the wrong types"
    if not (a > B and gcd(a, B) == 1 and a * a + a + B > B * B + a * B):
        return f"a = {a} is outside the conjecture's hypotheses"
    if n != a**3 + a * a + 23 * a:
        return f"a = {a}: n = {n}, expected a^3 + a^2 + 23a = {a**3 + a * a + 23 * a}"
    if len(text) != n or set(text) - {"0", "1", "2"}:
        return f"a = {a}: the colouring is not a 3-colouring of 1..{n}"
    found = monochromatic_solution(a, [int(c) for c in text])
    if found:
        x, y, z = found
        return f"a = {a}: {a}*{x} + {B}*{y} = {B}*{z} is monochromatic"
    return None


def main(argv: Sequence[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"verify: FAIL: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    if not isinstance(record, dict) or record.get("b") != B or record.get("colors") != 3:
        print(f"verify: FAIL: {path.name} is not a 3-colour record for b = {B}", file=sys.stderr)
        return 1
    entries = record.get("colourings")
    if not isinstance(entries, list) or not entries:
        print(f"verify: FAIL: {path.name} has no colourings", file=sys.stderr)
        return 1
    failures = [f for f in map(check_entry, entries) if f]
    for failure in failures:
        print(f"verify: FAIL: {failure}", file=sys.stderr)
    if failures:
        return 1
    shown = ", ".join(f"a = {e['a']} (n = {e['n']})" for e in entries)
    print(f"verify: ok: no monochromatic solution, so R3 > n, for {shown}")
    for e in entries:
        print(f"CLAIM: R3({e['a']}) >= {e['n'] + 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
