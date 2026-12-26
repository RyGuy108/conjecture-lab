"""Compute the h*-vectors of the r-stable second hypersimplices and record them in result.json.

Run from the repo root:
    uv run python problems/r_stable_second_hypersimplex/search.py            # the record, n <= 13, about 1 second
    uv run python problems/r_stable_second_hypersimplex/search.py --far      # log-concavity for larger n, about 1 minute, no file

This counts closed lattice paths on the strip r <= v - u <= n - r by their corners away from a central path (PROOF.md, Lemma 4). verify.py uses neither
paths nor corners. The option --far counts the sets of Theorem A with a transfer matrix instead, so it rests on Theorem A.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path


def centre(n: int, time: int) -> int:
    s = n // 2
    if n % 2:
        return s if (time - s) % 2 == 0 else s + 1
    if (time - s) % 2 == 0:
        return s
    return s + 1 if time % (2 * n) < n else s - 1


def h_star(n: int, r: int) -> list[int]:
    """Closed paths have d(time + n) = n - d(time), so n steps fix them; the step after the last is the reverse of the first."""
    total: dict[int, int] = defaultdict(int)
    for start in range(r, n - r + 1):
        if start % 2:
            continue  # the time 0 is even
        for first in (1, -1):
            table = {(start, first, 0): 1} if r <= start + first <= n - r else {}
            table = {(d + step, step, a): c for (d, step, a), c in table.items()}
            for time in range(1, n + 1):  # at `time` with the last step known, choose the next step
                following: dict[tuple[int, int, int], int] = defaultdict(int)
                for (d, last, a), number in table.items():
                    for step in (1, -1):
                        if time == n and (d != n - start or step != -first):
                            continue
                        if not r <= d + step <= n - r:
                            continue
                        away = (last > step and d > centre(n, time)) or (last < step and d < centre(n, time))
                        following[d + step, step, a + away] += number
                table = following
            for (_, _, a), number in table.items():
                total[a] += number
    return [total[i] for i in range(max(total) + 1)]


def balanced(n: int, r: int, i: int) -> int:
    """The number of sets of 2i elements of Z_n with at most i in each window of r + 1, by a transfer matrix."""
    if i == 0:
        return 1
    full = (1 << (r + 1)) - 1
    answer = 0
    for first in range(1 << (r + 1)):
        if first.bit_count() > i:
            continue
        table = {(first, 0): 1}
        for _ in range(n):
            following: dict[tuple[int, int], int] = defaultdict(int)
            for (window, size), number in table.items():
                for bit in (0, 1):
                    new = (window << 1 | bit) & full
                    if size + bit <= 2 * i and new.bit_count() <= i:
                        following[new, size + bit] += number
            table = following
        answer += table.get((first, 2 * i), 0)
    return answer


def far() -> None:
    for r, top in ((1, 40), (2, 40), (3, 30), (4, 22), (5, 18)):
        for n in range(2 * r + 1, top + 1):
            values = [balanced(n, r, i) for i in range(n // 2 + 1)]
            while values[-1] == 0:
                values.pop()
            if min(values) <= 0 or any(values[i - 1] * values[i + 1] > values[i] ** 2 for i in range(1, len(values) - 1)):
                raise SystemExit(f"not log-concave: n = {n}, r = {r}, {values}")
        print(f"r = {r}: log-concave without internal zeros for {2 * r + 1} <= n <= {top}", flush=True)


def main() -> None:
    if sys.argv[1:] == ["--far"]:
        far()
        return
    top = 13
    rows = [
        {"n": n, "r": r, "h_star": h_star(n, r)}
        for n in range(3, top + 1)
        for r in range(1, (n - 1) // 2 + 1)
    ]
    text = ",\n".join("  " + json.dumps(row) for row in rows)
    Path(__file__).with_name("result.json").write_text(f'{{"n_max": {top}, "rows": [\n{text}\n]}}\n')
    print(f"{len(rows)} rows written")


if __name__ == "__main__":
    main()
