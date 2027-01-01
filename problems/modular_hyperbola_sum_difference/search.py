"""Compute #S(n), #D(n) for 2 <= n <= N and write the record; estimate the density of {n : c(n) < 1} further out.

    uv run python problems/modular_hyperbola_sum_difference/search.py [OUT] [--n N] [--far X]

Method (not the one verify.py uses for the record): the sizes at prime powers come from the definition, and every other n
is put together by multiplicativity (EKSY, Proposition 2). With --far X it also counts, up to X, the n with c(n) < 1,
c(n) = 1 and c(n) > 1 from the prime-power values (floating point is not needed; this is evidence, not part of a claim).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent


def direct(n: int) -> tuple[int, int]:
    sums, differences = set(), set()
    for x in range(1, n):
        try:
            y = pow(x, -1, n)
        except ValueError:
            continue
        sums.add((x + y) % n)
        differences.add((x - y) % n)
    return len(sums), len(differences)


def smallest_factor(top: int) -> list[int]:
    spf = list(range(top + 1))
    for p in range(2, top + 1):
        if spf[p] == p:
            for m in range(p * p, top + 1, p):
                if spf[m] == m:
                    spf[m] = p
    return spf


def table(top: int, prime_power=direct) -> dict[int, tuple[int, int]]:
    spf = smallest_factor(top)
    out = {1: (1, 1)}
    for n in range(2, top + 1):
        p, q = spf[n], spf[n]
        while (n // q) % p == 0:
            q *= p
        if q == n:
            out[n] = prime_power(n)
        else:
            a, b = out[q], out[n // q]
            out[n] = (a[0] * b[0], a[1] * b[1])
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    top, far = 3000, 0
    for flag in ("--n", "--far"):
        if flag in args:
            i = args.index(flag)
            value = int(args[i + 1])
            args = args[:i] + args[i + 2 :]
            if flag == "--n":
                top = value
            else:
                far = value
    out = Path(args[0]) if args else HERE / "result.json"
    t = table(top)
    pairs = [list(t[n]) for n in range(2, top + 1)]
    below = sum(1 for s, d in pairs if s < d)
    equal = sum(1 for s, d in pairs if s == d)
    out.write_text(json.dumps({"n_max": top, "sizes": pairs, "below_one": below, "equal_one": equal, "above_one": len(pairs) - below - equal}) + "\n")
    print(f"n <= {top}: c < 1: {below}, c = 1: {equal}, c > 1: {len(pairs) - below - equal}")
    if far:
        t = table(far)
        below = sum(1 for n in range(2, far + 1) if t[n][0] < t[n][1])
        equal = sum(1 for n in range(2, far + 1) if t[n][0] == t[n][1])
        print(f"n <= {far}: c < 1: {below}, c = 1: {equal}, c > 1: {far - 1 - below - equal}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
