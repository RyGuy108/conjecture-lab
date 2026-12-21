"""Try to extend L-free 20 x 20 colourings to 21 x 21 with CaDiCaL (evidence only).

Run from the repo root:
    python3 problems/grid_l_three_colour/extend.py LSW_BINARY COUNT K SEED [TIMEOUT]

Each of COUNT rounds runs the weighted local search (lsw, compiled from lsw.c) for an L-free
20 x 20 colouring, places it at each of the four offsets inside the 21 x 21 grid, frees the new
row and column plus the K nearest rows and columns of the placed block, and asks CaDiCaL for an
L-free completion. Prints FOUND and the grid if one completes.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lns  # noqa: E402
from lns import ls_of, mono, solve  # noqa: E402

N = 21


def main(argv: list[str]) -> int:
    lsw, count, k, seed = argv[0], int(argv[1]), int(argv[2]), int(argv[3])
    timeout = int(argv[4]) if len(argv) > 4 else 20
    Ls = ls_of(N)
    stats: dict[str, int] = {}
    for r in range(count):
        out = subprocess.run([lsw, "20", "400000000", str(seed + r), "-", "0", "20", "60"],
                             capture_output=True, text=True).stdout.split()
        if not out or out[0] != "FOUND":
            continue
        g20 = [[int(ch) for ch in row] for row in out[-20:]]
        for di in (0, 1):
            for dj in (0, 1):
                g = [[0] * N for _ in range(N)]
                for i in range(20):
                    for j in range(20):
                        g[i + di][j + dj] = g20[i][j]
                newr = 20 if di == 0 else 0
                newc = 20 if dj == 0 else 0
                free = {(i, j) for i in range(N) for j in range(N)
                        if abs(i - newr) <= k or abs(j - newc) <= k}
                h = solve(g, free, Ls, timeout)
                res = lns.LAST_STATUS
                stats[res] = stats.get(res, 0) + 1
                print(f"round {r} seed {seed + r} offset ({di},{dj}) free={len(free)}: {res}", flush=True)
                if h is not None and not mono(h, Ls):
                    print(f"FOUND {N}")
                    for row in h:
                        print("".join(map(str, row)))
                    return 0
    print("stats", stats)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
