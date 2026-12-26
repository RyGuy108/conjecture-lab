"""Reviewer's recount for problems/half_manhattan_polygons (account D, 2026-12-25).

Builds half_manhattan_fable_count.c (see its header for the method) and adds up its output. Nothing is imported from
problems/. The published terms a(0..22) were read on the OEIS page of A336742 on 2026-12-25 and typed in below; the
terms after them are the ones the folder claims.

    python3 half_manhattan_fable_check.py small            brute force, and the sweep with and without pruning, against OEIS
    python3 half_manhattan_fable_check.py count N [PROCS]  a(2..N) by the sweep; compared with OEIS and the claimed terms

A cycle of width w and height h (in edges) is counted by the sweep over rows in the strip of width w when w <= h, and
by the sweep over columns in the strip of height h when w > h; so the strips are at most N/2 wide.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OEIS = [1, 0, 1, 1, 2, 6, 17, 49, 156, 520, 1762, 6110, 21713, 78469, 287393, 1065951, 3998286, 15140500, 57817817,
        222478829, 861952579, 3360043843, 13171307962]
CLAIMED = {23: 51894886362, 24: 205420633520, 25: 816624163018, 26: 3259225963170, 27: 13055466213540,
           28: 52473638492982, 29: 211571974053146, 30: 855561120573610, 31: 3469258526739618,
           32: 14103914152082999, 33: 57476669428988291, 34: 234763278378049541, 35: 960944812779609853,
           36: 3941343653030845464, 37: 16196451288839722524, 38: 66677773780974912970}


def build(folder: str) -> str:
    exe = os.path.join(folder, "hm_count")
    subprocess.run(["cc", "-O3", "-o", exe, os.path.join(HERE, "half_manhattan_fable_count.c")], check=True)
    return exe


def sweep(exe: str, ori: str, f: int, lmax: int, prune: bool) -> list[tuple[int, int, int]]:
    args = [exe, "sweep", ori, str(f), str(lmax)] + ([] if prune else ["noprune"])
    out = subprocess.run(args, check=True, capture_output=True, text=True).stdout
    rows = []
    for line in out.splitlines():
        o, ff, layer, length, count = line.split()
        assert o == ori and int(ff) == f
        rows.append((int(layer), int(length), int(count)))
    return rows


def terms(exe: str, n_max: int, prune: bool, procs: int) -> list[int]:
    jobs = [("A", f) for f in range(2, n_max // 2 + 2)] + [("B", f) for f in range(2, (n_max + 1) // 2 + 1)]
    jobs.sort(key=lambda job: -job[1])
    total = [0] * (n_max + 1)
    with ThreadPoolExecutor(procs) as pool:
        results = pool.map(lambda job: (job, sweep(exe, job[0], job[1], 2 * n_max, prune)), jobs)
        for (ori, f), rows in results:
            first = f - 1 if ori == "A" else f  # A: height >= width = f - 1; B: width > height = f - 1
            for layer, length, count in rows:
                if layer >= first:
                    assert length % 2 == 0
                    total[length // 2] += count
    return total


def compare(total: list[int], low: int = 2) -> int:
    bad = 0
    for n in range(low, len(total)):
        if n < len(OEIS):
            want, source = OEIS[n], "OEIS"
        elif n in CLAIMED:
            want, source = CLAIMED[n], "the folder's claim"
        else:
            print(f"a({n}) = {total[n]}; nothing to compare with")
            continue
        ok = total[n] == want
        bad += not ok
        print(f"a({n}) = {total[n]}; {source}: {'equal' if ok else 'DIFFERENT, ' + str(want)}", flush=True)
    return bad


def main(argv: list[str]) -> int:
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="hm_fable_") as tmp:
        exe = build(tmp)
        if len(argv) >= 2 and argv[1] == "small":
            out = subprocess.run([exe, "brute", "13"], check=True, capture_output=True, text=True).stdout
            brute = {int(a): int(b) for a, b in (line.split() for line in out.splitlines())}
            bad = sum(brute[n] != OEIS[n] for n in range(2, 14))
            print(f"brute force from the definition, a(2..13): {'equal to OEIS' if not bad else 'DIFFERENT'}")
            for prune in (False, True):
                total = terms(exe, 15, prune, 4)
                wrong = sum(total[n] != OEIS[n] for n in range(2, 16))
                bad += wrong
                print(f"sweep {'with' if prune else 'without'} pruning, a(2..15): "
                      f"{'equal to OEIS' if not wrong else 'DIFFERENT'}")
            print(f"small: {'ok' if not bad else 'FAILED'}  [{time.time() - t0:.0f} s]")
            return 1 if bad else 0
        if len(argv) >= 3 and argv[1] == "count":
            n_max = int(argv[2])
            procs = int(argv[3]) if len(argv) >= 4 else 4
            bad = compare(terms(exe, n_max, True, procs))
            print(f"count to {n_max}: {'ok' if not bad else 'FAILED'}  [{time.time() - t0:.0f} s, {procs} processes]")
            return 1 if bad else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
