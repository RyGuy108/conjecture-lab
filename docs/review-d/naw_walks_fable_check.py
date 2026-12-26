"""Reviewer's check of problems/naw_bcc_walks and problems/naw_fcc_walks (account D, 2026-12-25).

Counts neighbour-avoiding walks with naw_walks_fable_count.c (same folder), a plain depth-first search written from
the two STATEMENT.md files; nothing of the two problem folders is imported or read. Integers only.

    python3 naw_walks_fable_check.py small            the C program against the definition, and against OEIS
    python3 naw_walks_fable_check.py bcc N [PROCS]    a(N) for the bcc lattice, PROCS processes (default 6)
    python3 naw_walks_fable_check.py fcc N [PROCS]    the same for the fcc lattice

`small` does four things: (1) a count straight from the definition in Python (all sequences of steps, the three
conditions tested pair by pair at the end) for n <= 5 (bcc) and n <= 4 (fcc); (2) the C program without symmetry
for n <= 11 and n <= 9; (3) the C program with symmetry and split into tasks, for the same n and several ways of
splitting; (4) all of these against the terms printed in OEIS A336906 and A336907 (read 2026-12-25, typed below).

Exit code 0 if every comparison holds.
"""

from __future__ import annotations

import itertools
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "naw_walks_fable_count.c")

# OEIS A336906 (bcc), a(0..16), and A336907 (fcc), a(0..15), as on oeis.org on 2026-12-25
OEIS = {
    "bcc": [1, 8, 56, 296, 1640, 8984, 49256, 266600, 1448072, 7820984, 42316952, 227940584, 1229803016, 6612947048,
            35605181720, 191204813288, 1027868658200],
    "fcc": [1, 12, 84, 564, 3804, 25308, 167796, 1108452, 7305132, 48043044, 315466884, 2068604028, 13549151244,
            88658702484, 579649775796, 3786953782764],
}  # fmt: skip
# the terms the two folders claim beyond OEIS
CLAIMED = {
    "bcc": {17: 5514055728440, 18: 29605912267400, 19: 158688978672872},
    "fcc": {16: 24724822825740, 17: 161334270752988},
}


def neighbours(lattice: str) -> list[tuple[int, int, int]]:
    want = 3 if lattice == "bcc" else 2
    return [v for v in itertools.product((-1, 0, 1), repeat=3) if sum(c != 0 for c in v) == want]


def from_definition(lattice: str, n: int) -> int:
    """All sequences of n steps; the conditions of the statement tested on the finished sequence."""
    steps = neighbours(lattice)
    near = set(steps)
    total = 0
    for seq in itertools.product(steps, repeat=n):
        pts = [(0, 0, 0)]
        for s in seq:
            p = pts[-1]
            pts.append((p[0] + s[0], p[1] + s[1], p[2] + s[2]))
        good = len(set(pts)) == n + 1
        if good:
            for i in range(n + 1):
                for j in range(i + 2, n + 1):
                    d = (pts[j][0] - pts[i][0], pts[j][1] - pts[i][1], pts[j][2] - pts[i][2])
                    if d in near:
                        good = False
        total += good
    return total


def build() -> str:
    exe = os.path.join(tempfile.mkdtemp(prefix="naw_fable_"), "naw_count")
    subprocess.run(["cc", "-O3", "-o", exe, SOURCE], check=True)
    return exe


def run(exe: str, *args: object) -> int:
    out = subprocess.run([exe, *map(str, args)], check=True, capture_output=True, text=True).stdout
    return int(out.strip())


def count(exe: str, lattice: str, n: int, procs: int, depth: int) -> int:
    with ThreadPoolExecutor(procs) as pool:
        parts = list(pool.map(lambda r: run(exe, lattice, "sym", n, procs, r, depth), range(procs)))
    return sum(parts)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    exe = build()
    t0 = time.time()
    if argv[1] == "small":
        bad = 0
        for lattice, n_def, n_plain in (("bcc", 5, 11), ("fcc", 4, 9)):
            for n in range(n_plain + 1):
                want = OEIS[lattice][n]
                got = {"plain": run(exe, lattice, "plain", n)}
                if n <= n_def:
                    got["definition"] = from_definition(lattice, n)
                if n >= 2:
                    for procs, depth in ((1, 0), (3, 2), (5, 4), (7, 9)):
                        got[f"sym, {procs} processes, depth {depth}"] = count(exe, lattice, n, procs, depth)
                wrong = [k for k, v in got.items() if v != want]
                bad += len(wrong)
                print(f"{lattice} a({n}) = {want}: {len(got)} counts, {'all equal OEIS' if not wrong else wrong}")
        print(f"small: {'ok' if not bad else 'FAILED'}  [{time.time() - t0:.0f} s]")
        return 1 if bad else 0
    lattice, n = argv[1], int(argv[2])
    procs = int(argv[3]) if len(argv) > 3 else 6
    # tasks are spread over 16 * procs residues so that the processes finish at about the same time
    residues = 16 * procs
    with ThreadPoolExecutor(procs) as pool:
        parts = list(pool.map(lambda r: run(exe, lattice, "sym", n, residues, r, 7), range(residues)))
    got = sum(parts)
    known = OEIS[lattice][n] if n < len(OEIS[lattice]) else CLAIMED[lattice].get(n)
    verdict = "no value to compare with" if known is None else ("equal" if got == known else f"DIFFERENT from {known}")
    source = "OEIS" if n < len(OEIS[lattice]) else "the folder's claim"
    print(f"{lattice} a({n}) = {got}; {source}: {verdict}  [{time.time() - t0:.0f} s, {procs} processes]", flush=True)
    return 0 if known is None or got == known else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
