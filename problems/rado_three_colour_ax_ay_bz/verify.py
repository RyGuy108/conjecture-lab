"""Re-check the recorded bounds for R3(a, b), the three-colour Rado number of ax + ay = bz.

Run from the repo root:
    uv run python problems/rado_three_colour_ax_ay_bz/verify.py         # both records
    uv run python problems/rado_three_colour_ax_ay_bz/verify.py PATH    # one record file

A record file is {"runs": [...]}. Each run is one of:

- Lower bound {a, b, n, d}: n = a^3 b - 1 and d is a string of a b - 1 digits 0/1. The
  colouring of {1, ..., n} is: colour 2 if a | i and a^2 does not divide i; colour 0 or 1 for
  a not dividing i, by whether 2 (i mod ab) < ab (0) or not (1); colour d[i / a^2] (the digit
  at position i / a^2, counted from 1) if a^2 | i. This script checks that no solution of
  a x + a y = b z in {1, ..., n} (x, y, z not necessarily distinct) is monochromatic. It counts,
  for each colour k, the ordered pairs (x, y) of colour k with x + y = s for every s at once by
  squaring an integer that encodes the colour class (Kronecker substitution), then requires the
  count to be 0 at s = b t for every t with a t <= n and a t of colour k. Since gcd(a, b) = 1,
  every solution has z = a t and x + y = b t. So R3(a, b) > n, i.e. R3(a, b) >= a^3 b.
- Upper bound {a, b, n, subset_size, clauses, result, cnf_sha256, lrat_sha256, lrat_bytes,
  lrat_checked, ...}: n = a^3 b, result "UNSAT" with lrat_checked true. This script rebuilds,
  with its own code, CNF(S) for S = {i <= n : a^2 | i or b | i or (a | i and i/a = 1 mod b)},
  checks each solution clause against the equation as it is made, and compares the clause
  count, |S| and SHA-256 with the record. Every clause is a clause of the full instance on
  {1, ..., n} or the unit "n has colour 0" (colours are interchangeable), so if the recorded
  CNF is unsatisfiable, every 3-colouring of {1, ..., n} has a monochromatic solution. The
  unsatisfiability itself rests on the LRAT proof that check_lrat.py accepted when the run was
  made (the proof is not committed; search.py regenerates it), so it is computational evidence.

Canonical CNF (the SHA-256 depends on it): header "p cnf 3n C"; variable 3(i - 1) + c + 1 means
"i has colour c"; the colour clauses of S in increasing i; then for t = 1, 2, ... while a t <= n,
if a t is in S, for x = max(1, b t - n), ..., floor(b t / 2) with x and y = b t - x in S, the
clauses for colours 0, 1, 2 over the distinct members of {x, y, a t} in increasing order; then
the unit clause for n. Exits 0 only if every run in the input passes.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

RECORDS = [Path(__file__).with_name("lower_bounds.json"),
           Path(__file__).with_name("subset_upper.json")]


def gcd(m: int, n: int) -> int:
    while n:
        m, n = n, m % n
    return m


def check_pair(a, b) -> None:
    assert type(a) is int and type(b) is int, "a, b must be integers"
    assert a % 2 == 1 and 3 <= a < b <= 2 * a - 1 and gcd(a, b) == 1, \
        f"(a, b) = ({a}, {b}) is outside Conjecture 1.2's hypotheses"


def colour_of(i: int, a: int, b: int, d: str) -> int:
    if i % a:
        return 0 if 2 * (i % (a * b)) < a * b else 1
    if (i // a) % a:
        return 2
    return int(d[i // (a * a) - 1])


def check_lower_fields(run: dict) -> None:
    assert set(run) == {"a", "b", "n", "d"}, f"unexpected fields {sorted(run)}"
    a, b, n, d = run["a"], run["b"], run["n"], run["d"]
    check_pair(a, b)
    assert type(n) is int and n == a**3 * b - 1, "n must be a^3 b - 1"
    assert isinstance(d, str) and len(d) == a * b - 1 and set(d) <= {"0", "1"}, "bad d"


def check_lower(run: dict) -> None:
    check_lower_fields(run)
    a, b, n, d = run["a"], run["b"], run["n"], run["d"]
    col = [colour_of(i, a, b, d) for i in range(0, n + 1)]
    width = (2 * n).bit_length() + 2          # bits per coefficient: counts are < 2^width
    for k in range(3):
        members = [i for i in range(1, n + 1) if col[i] == k]
        poly = 0
        for i in members:
            poly |= 1 << (i * width)
        sq = poly * poly                      # coefficient of X^s: ordered pairs summing to s
        mask = (1 << width) - 1
        t = 1
        while a * t <= n:
            if col[a * t] == k:
                count = (sq >> (b * t * width)) & mask
                assert count == 0, f"monochromatic solution with z = {a * t}, colour {k}"
            t += 1


def rebuild(a: int, b: int, n: int) -> tuple[str, int, int]:
    in_s = bytearray(n + 1)
    for i in range(1, n + 1):
        if i % (a * a) == 0 or i % b == 0 or (i % a == 0 and (i // a) % b == 1):
            in_s[i] = 1
    size = sum(in_s)

    def solution_triples():
        t = 1
        while a * t <= n:
            z = a * t
            if in_s[z]:
                s = b * t
                x = max(1, s - n)
                while 2 * x <= s:
                    y = s - x
                    if in_s[x] and in_s[y]:
                        assert a * x + a * y == b * z and 1 <= x <= y <= n and z <= n
                        yield tuple(sorted({x, y, z}))
                    x += 1
            t += 1

    count = size + 3 * sum(1 for _ in solution_triples()) + 1
    h = hashlib.sha256()
    buf = [f"p cnf {3 * n} {count}\n"]
    for i in range(1, n + 1):
        if in_s[i]:
            buf.append(f"{3 * i - 2} {3 * i - 1} {3 * i} 0\n")
    for tri in solution_triples():
        for c in range(3):
            buf.append(" ".join(str(-(3 * (i - 1) + c + 1)) for i in tri) + " 0\n")
        if len(buf) > 100000:
            h.update("".join(buf).encode())
            buf = []
    buf.append(f"{3 * n - 2} 0\n")
    h.update("".join(buf).encode())
    return h.hexdigest(), count, size


def check_upper_fields(run: dict) -> None:
    need = {"a", "b", "n", "subset_size", "clauses", "result", "solver", "solver_seconds",
            "cnf_sha256", "lrat_sha256", "lrat_bytes", "lrat_checked", "check_seconds"}
    assert set(run) == need, f"unexpected fields {sorted(set(run) ^ need)}"
    a, b, n = run["a"], run["b"], run["n"]
    check_pair(a, b)
    assert type(n) is int and n == a**3 * b, "n must be a^3 b"
    assert run["result"] == "UNSAT" and run["lrat_checked"] is True, "not a checked refutation"
    for key in ("subset_size", "clauses", "lrat_bytes", "solver_seconds", "check_seconds"):
        assert type(run[key]) is int and run[key] >= 0, f"bad {key}"


def check_upper(run: dict) -> None:
    check_upper_fields(run)
    a, b, n = run["a"], run["b"], run["n"]
    sha, count, size = rebuild(a, b, n)
    assert size == run["subset_size"], f"|S| = {size}, recorded {run['subset_size']}"
    assert count == run["clauses"], f"{count} clauses, recorded {run['clauses']}"
    assert sha == run["cnf_sha256"], "CNF SHA-256 differs from the record"


def check_file(path: Path) -> list[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    runs = data["runs"]
    assert isinstance(runs, list) and runs, "no runs"
    # The fields of every run first: the full checks take a minute or more, and a wrong field already fails.
    for run in runs:
        (check_lower_fields if "d" in run else check_upper_fields)(run)
    claims = []
    for run in runs:
        if "d" in run:
            check_lower(run)
            print(f"{path.name}: (a, b) = ({run['a']}, {run['b']}): colouring of "
                  f"1..{run['n']} has no monochromatic solution")
            claims.append(f"CLAIM: R3({run['a']},{run['b']}) >= {run['n'] + 1}")
        else:
            check_upper(run)
            print(f"{path.name}: (a, b) = ({run['a']}, {run['b']}): CNF(S) matches the record "
                  f"({run['clauses']} clauses, refuted with a checked LRAT proof)")
            claims.append(f"CLAIM: R3({run['a']},{run['b']}) <= {run['n']}")
    return claims


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    paths = [Path(args[0])] if args else RECORDS
    claims = []
    try:
        for p in paths:
            claims += check_file(p)
    except (AssertionError, KeyError, TypeError, ValueError, IndexError) as e:
        print(f"verify.py: FAILED: {e}", file=sys.stderr)
        return 1
    for line in claims:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
