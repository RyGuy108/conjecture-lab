"""Search tools for the size-24 Fractran holdouts (see STATEMENT.md).

Run from the repo root:
    python3 problems/fractran_bbf24/search.py record        # write result.json
    python3 problems/fractran_bbf24/search.py sample STEPS  # C simulation of every holdout

`sample` compiles sim.c (gcc) and prints one summary line per program. `record` checks the
hand-derived macro map of the slow holdout [14/15, 1/66, 9/2, 121/3, 5/7, 10/11] against
direct simulation and writes result.json (no program is decided; see RESULT.md).
macro257.c runs that macro map far (gcc -O2 macro257.c; ./a.out ITERATIONS).
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
LIST = HERE / "holdouts_sz24_2117.txt"
PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23]
SLOW = "[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]"


def exps(n: int) -> list[int]:
    out = []
    for p in PRIMES:
        c = 0
        while n % p == 0:
            n //= p
            c += 1
        out.append(c)
    if n != 1:
        raise ValueError("prime factor too large")
    return out


def parse(line: str) -> tuple[list[list[int]], list[list[int]]]:
    """Return (numerator exponents, denominator exponents), trimmed to the primes used."""
    fr = [tuple(map(int, t.strip().split("/"))) for t in line.strip().strip("[]").split(",")]
    num = [exps(a) for a, _ in fr]
    den = [exps(b) for _, b in fr]
    d = max([i + 1 for v in num + den for i, x in enumerate(v) if x] + [1])
    return [v[:d] for v in num], [v[:d] for v in den]


def step(v: list[int], num, den) -> tuple[int, list[int]] | None:
    for i, (a, b) in enumerate(zip(num, den)):
        if all(x >= y for x, y in zip(v, b)):
            return i, [x - y + z for x, y, z in zip(v, b, a)]
    return None


def slow_macro(n: int, e: int) -> tuple[int, int] | None:
    """Macro map S(n,e) -> S(n+1,e') for SLOW, where S(n,e) = 2*5^n*11^e (the state right
    after rule 10/11 fires). Derived by hand from the rule order; None means it halts."""
    if n % 2 == 0:
        a, ee = 1 + n // 2, e
    elif e >= 1:
        a, ee = (n - 1) // 2, e - 1
    else:
        return n + 1, 4 * ((n - 1) // 2) + 5
    j = min(a // 3, ee // 2)
    a, ee = a - 3 * j, ee - 2 * j
    if a == 0:
        return None if ee == 0 else (n + 1, ee - 1)
    if a == 1:
        return n + 1, ee + 3
    if a == 2:
        return n + 1, 7 if ee == 0 else ee
    return n + 1, 4 * a - 1 if ee == 0 else 4 * a - 7


def check_slow_macro(iterations: int) -> list[list[int]]:
    """Simulate SLOW directly; return [step, n, e] at each firing of rule 5 (10/11) and
    assert that the macro map predicts each one from the previous."""
    num, den = parse(SLOW)
    v = [1] + [0] * (len(num[0]) - 1)
    seen: list[list[int]] = []
    t = 0
    while len(seen) < iterations:
        r = step(v, num, den)
        assert r is not None, "halted"
        i, v = r
        t += 1
        if i == 5:
            assert v[0] == 1 and v[1] == 0 and v[3] == 0
            if seen:
                assert slow_macro(seen[-1][1], seen[-1][2]) == (v[2], v[4])
            seen.append([t, v[2], v[4]])
    return seen


def record(iterations: int = 300) -> dict:
    seen = check_slow_macro(iterations)
    return {
        "holdout_list": LIST.name,
        "holdout_list_sha256": hashlib.sha256(LIST.read_bytes()).hexdigest(),
        "decided": [],
        "macro_check": {
            "program": SLOW,
            "iterations": iterations,
            "first": seen[0],
            "last": seen[-1],
        },
    }


def sample(steps: int) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "sim"
        subprocess.run(["gcc", "-O2", "-w", "-o", str(exe), str(HERE / "sim.c")], check=True)
        for line in LIST.read_text().splitlines():
            num, den = parse(line)
            src = f"{len(num[0])} {len(num)}\n" + "".join(
                " ".join(map(str, den[i] + num[i])) + "\n" for i in range(len(num))
            )
            out = subprocess.run(
                [str(exe)], input=src + f"{steps} 0\n", capture_output=True, text=True
            ).stdout
            print(line, out.strip(), flush=True)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "sample":
        sample(int(args[1]) if len(args) > 1 else 10**6)
        return 0
    data = record()
    (HERE / "result.json").write_text(json.dumps(data, indent=1) + "\n")
    print(json.dumps(data["macro_check"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
