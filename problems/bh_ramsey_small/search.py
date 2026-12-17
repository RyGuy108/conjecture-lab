"""Search for B_h-Ramsey values and partitions: BR_h(k), the least n with no partition of
{1..n} into k B_h sets.

Run from the repo root:
    uv run python problems/bh_ramsey_small/search.py table        # exact rows -> result.json
    uv run python problems/bh_ramsey_small/search.py c H N K [NODES]  # C search (search_dfs.c) for one instance

`table` recomputes the "exact" rows of result.json with a Python search over integer bitsets
(sums kept as bits of an int) and keeps the "evidence" and "lower_bounds" rows already there
(those come from search_dfs.c; commands in RESULT.md). verify.py re-checks everything with its
own, slower code.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
RESULT = HERE / "result.json"
ROWS = {2: 4, 3: 5, 4: 5}  # h: largest k for the exact rows


def find_partition(h: int, n: int, k: int) -> list[list[int]] | None:
    """A partition of {1..n} into at most k B_h sets, or None if there is none."""
    sums = [[1] + [0] * h for _ in range(k)]  # sums[c][j]: bit s set iff some j-multiset of class c sums to s
    classes: list[list[int]] = [[] for _ in range(k)]

    def fits(c: int, y: int) -> bool:
        t = sums[c]
        # new j-fold sums with i copies of y must miss the old j-fold sums (enough by induction on j)
        return not any((t[j - i] << (i * y)) & t[j] for j in range(2, h + 1) for i in range(1, j + 1))

    def go(y: int, used: int) -> bool:
        if y > n:
            return True
        for c in range(min(used + 1, k)):
            if fits(c, y):
                old = sums[c][:]
                for j in range(h, 0, -1):
                    for i in range(1, j + 1):
                        sums[c][j] |= sums[c][j - i] << (i * y)
                classes[c].append(y)
                if go(y + 1, max(used, c + 1)):
                    return True
                classes[c].pop()
                sums[c] = old
        return False

    return [c for c in classes if c] if go(1, 0) else None


def br(h: int, k: int) -> tuple[int, list[list[int]]]:
    n = 1
    last: list[list[int]] = [[]]
    while True:
        p = find_partition(h, n, k)
        if p is None:
            return n, last
        last, n = p, n + 1


def c_search(h: int, n: int, k: int, nodes: int = 0) -> str:
    exe = HERE / "search_dfs"
    if not exe.exists():
        subprocess.run(["cc", "-O3", "-o", str(exe), str(HERE / "search_dfs.c")], check=True)
    out = subprocess.run([str(exe), str(h), str(n), str(k), str(nodes)], capture_output=True, text=True, check=True)
    return out.stdout


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["c"]:
        print(c_search(*map(int, args[1:])), end="")
        return 0
    if args[:1] != ["table"]:
        print(__doc__)
        return 2
    record = json.loads(RESULT.read_text()) if RESULT.exists() else {}
    exact = []
    for h, kmax in ROWS.items():
        for k in range(1, kmax + 1):
            value, part = br(h, k)
            print(f"BR_{h}({k}) = {value}")
            exact.append({"h": h, "k": k, "value": value, "partition": part})
    record["exact"] = exact
    RESULT.write_text(json.dumps(record, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
