"""Breadth-first walk over equal-size swap neighbours of a no-four-coplanar set, with nbhd.c.

Run from the repo root:
    python3 problems/cube_no_four_coplanar/plateau.py START.txt DEX DSWAP MAXNODES SECONDS

START.txt is "n k" then k points. For each set reached (deduplicated up to the 48 symmetries of
the cube), nbhd.c checks every (drop d, add d+1) exchange with d <= DEX (a hit is a (k+1)-set,
written to plateau_hit.txt and the walk stops), then lists every (drop d, add d) swap with
d <= DSWAP; the new k-sets join the queue. Stops after MAXNODES sets or SECONDS seconds.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from collections import deque
from pathlib import Path

HERE = Path(__file__).parent


def canon(n: int, pts: list[tuple[int, int, int]]) -> tuple:
    best = None
    m = n - 1
    for perm in ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)):
        for flips in range(8):
            q = []
            for p in pts:
                r = [p[perm[0]], p[perm[1]], p[perm[2]]]
                for i in range(3):
                    if flips >> i & 1:
                        r[i] = m - r[i]
                q.append(tuple(r))
            key = tuple(sorted(q))
            if best is None or key < best:
                best = key
    return best


def parse_sets(text: str) -> list[tuple[int, list[tuple[int, int, int]]]]:
    toks = text.split()
    out, i = [], 0
    while i < len(toks):
        n, k = int(toks[i]), int(toks[i + 1])
        pts = [tuple(int(toks[i + 2 + 3 * j + t]) for t in range(3)) for j in range(k)]
        out.append((n, pts))
        i += 2 + 3 * k
    return out


def write_set(path: Path, n: int, pts) -> None:
    path.write_text(f"{n} {len(pts)}\n" + "\n".join(" ".join(map(str, p)) for p in pts) + "\n")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    start, dex, dswap, maxnodes, secs = Path(args[0]), int(args[1]), int(args[2]), int(args[3]), int(args[4])
    (n, pts0), = parse_sets(start.read_text())
    t0 = time.time()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        exe = tmp / "nbhd"
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "nbhd.c")], check=True)
        seen = {canon(n, pts0)}
        queue = deque([(pts0, 0)])
        done = 0
        depth_count: dict[int, int] = {}
        while queue and done < maxnodes and time.time() - t0 < secs:
            pts, dep = queue.popleft()
            cur = tmp / "cur.txt"
            write_set(cur, n, pts)
            hit = tmp / "hit.txt"
            env = dict(os.environ, DELTA="1", BRUTE_MAX="0")
            r = subprocess.run([str(exe), str(cur), str(dex), str(hit)], env=env, capture_output=True, text=True)
            done += 1
            depth_count[dep] = depth_count.get(dep, 0) + 1
            if r.returncode == 0:
                (HERE / "plateau_hit.txt").write_text(hit.read_text())
                print(f"HIT at node {done} (depth {dep}); written to plateau_hit.txt")
                return 0
            if r.returncode != 1:
                print(r.stderr)
                return 2
            sw = tmp / "swaps.txt"
            env = dict(os.environ, DELTA="0", BRUTE_MAX="0")
            subprocess.run([str(exe), str(cur), str(dswap), str(sw)], env=env, capture_output=True, text=True)
            new = 0
            for _, q in parse_sets(sw.read_text()) if sw.exists() and sw.stat().st_size else []:
                key = canon(n, q)
                if key not in seen:
                    seen.add(key)
                    queue.append((q, dep + 1))
                    new += 1
            if done % 10 == 0 or done <= 3:
                print(f"node {done} depth {dep}: {new} new swap neighbours, queue {len(queue)}, "
                      f"seen {len(seen)}, {time.time() - t0:.0f}s", flush=True)
        print(f"no (k+1)-set: {done} sets exhausted at d <= {dex} (by depth {depth_count}); "
              f"{len(seen)} distinct sets seen, queue left {len(queue)}, {time.time() - t0:.0f}s")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
