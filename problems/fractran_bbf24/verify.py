"""Independently re-check result.json for the size-24 Fractran holdouts (see STATEMENT.md).

Run from the repo root:
    python3 problems/fractran_bbf24/verify.py            # the recorded result
    python3 problems/fractran_bbf24/verify.py PATH       # another input, e.g. a control

Checks, with plain integer Fractran (state s; rule p/q applies iff q divides s*p, i.e. s*p % q
== 0; the first applicable rule fires; halt iff none applies):
1. the holdout list file matches its recorded sha256;
2. every entry of "decided" is a program on that list with a certificate this script can
   check. Only {"type": "halt", "program", "steps", "final"} is accepted: the run from 2 must
   reach the integer `final` after exactly `steps` steps (steps <= 10**7) and halt there.
   No non-halting certificate type is accepted yet;
3. "macro_check": run the program from 2 and, at each firing of its sixth rule, compare the
   state 2*5^n*11^e with the macro map restated below, for exactly `iterations` firings.
Exit 0 only if every check passes. Exact integer arithmetic only.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MAX_STEPS = 10**7


def _no_float(text: str) -> int:
    raise ValueError(f"float in record: {text}")


def rules(text: str) -> list[tuple[int, int]]:
    out = []
    for part in text.strip()[1:-1].split(","):
        p, q = part.strip().split("/")
        out.append((int(p), int(q)))
    return out


def fire(s: int, prog: list[tuple[int, int]]) -> tuple[int, int] | None:
    for i, (p, q) in enumerate(prog):
        if (s * p) % q == 0:
            return i, (s * p) // q
    return None


def check_halt(cert: dict) -> bool:
    steps, final = cert["steps"], cert["final"]
    if not (isinstance(steps, int) and isinstance(final, int)) or not 0 <= steps <= MAX_STEPS:
        return False
    prog, s = rules(cert["program"]), 2
    for _ in range(steps):
        r = fire(s, prog)
        if r is None:
            return False
        s = r[1]
    return s == final and fire(s, prog) is None


def power(x: int, p: int) -> int:
    k = 0
    while x % p == 0:
        x //= p
        k += 1
    return k


def next_ne(n: int, e: int) -> tuple[int, int] | None:
    """Restated macro map for [14/15, 1/66, 9/2, 121/3, 5/7, 10/11] (None = halts)."""
    if n % 2 == 1 and e == 0:
        return n + 1, 2 * (n - 1) + 5
    big = n // 2 + 1 if n % 2 == 0 else n // 2
    small = e if n % 2 == 0 else e - 1
    rounds = min(big // 3, small // 2)
    big -= 3 * rounds
    small -= 2 * rounds
    if big == 0:
        return None if small == 0 else (n + 1, small - 1)
    if big == 1:
        return n + 1, small + 3
    if big == 2:
        return n + 1, small if small > 0 else 7
    return n + 1, 4 * big - (1 if small == 0 else 7)


def check_macro(m: dict) -> bool:
    if m["program"] != "[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]":
        return False
    count, prog, s, t, prev = m["iterations"], rules(m["program"]), 2, 0, None
    if not isinstance(count, int) or not 1 <= count <= 2000:
        return False
    seen = []
    while len(seen) < count:
        r = fire(s, prog)
        if r is None:
            return False
        i, s = r
        t += 1
        if i != 5:
            continue
        n, e = power(s, 5), power(s, 11)
        if s != 2 * 5**n * 11**e:
            return False
        if prev is not None and next_ne(*prev) != (n, e):
            return False
        prev = (n, e)
        seen.append([t, n, e])
    return seen[0] == m["first"] and seen[-1] == m["last"]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text(), parse_float=_no_float)
        listed = path.parent.joinpath(data["holdout_list"])
        if not listed.is_file():
            listed = RECORDED.with_name(data["holdout_list"])
        raw = listed.read_bytes()
        if hashlib.sha256(raw).hexdigest() != data["holdout_list_sha256"]:
            print("verify.py: holdout list hash mismatch", file=sys.stderr)
            return 1
        holdouts = set(raw.decode().splitlines())
        for cert in data["decided"]:
            if cert.get("program") not in holdouts:
                print("verify.py: program not on the holdout list", file=sys.stderr)
                return 1
            if cert.get("type") != "halt" or not check_halt(cert):
                print(f"verify.py: certificate rejected: {cert.get('program')}", file=sys.stderr)
                return 1
        if not check_macro(data["macro_check"]):
            print("verify.py: macro_check failed", file=sys.stderr)
            return 1
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"verify.py: bad record: {exc}", file=sys.stderr)
        return 1
    print(f"verify.py: OK ({len(data['decided'])} decided; macro check "
          f"{data['macro_check']['iterations']} iterations)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
