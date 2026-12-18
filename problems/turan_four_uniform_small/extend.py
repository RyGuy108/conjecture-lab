"""Add one vertex to a Turán (n,7,4)-system: T(n+1,7,4) <= b + (least 3-graph on [n] meeting every
6-subset of [n] that contains no block).

A 7-subset of [n+1] that avoids the new vertex n+1 is already covered by the n-vertex family. One
that contains n+1 is S + {n+1} for a 6-subset S of [n]; it is covered when S contains a block, or
when some 3-subset T of S has T + {n+1} added as a block. So the new blocks are T + {n+1} for a
set of 3-subsets meeting every block-free 6-subset, chosen by an integer program (HiGHS, time
limited, so the result depends on the time limit and is not always optimal).

This is a search aid, not a check: verify.py re-checks every recorded family from scratch.
highspy is not a lab dependency, so run it as

    uv run --with highspy python problems/turan_four_uniform_small/extend.py IN.txt SECONDS OUT.txt

IN.txt and OUT.txt hold one block per line (vertices 1..n), as rwls.c writes them.
"""

from __future__ import annotations

import itertools
import sys

import highspy


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    src, seconds, dst = args[0], float(args[1]), args[2]
    blocks = [tuple(sorted(map(int, line.split()))) for line in open(src) if line.strip()]
    n = max(max(b) for b in blocks)
    fam = set(blocks)
    free = [s for s in itertools.combinations(range(1, n + 1), 6)
            if not any(t in fam for t in itertools.combinations(s, 4))]
    triples = list(itertools.combinations(range(1, n + 1), 3))
    index = {t: i for i, t in enumerate(triples)}
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("time_limit", seconds)
    for i in range(len(triples)):
        h.addVar(0, 1)
        h.changeColCost(i, 1)
        h.changeColIntegrality(i, highspy.HighsVarType.kInteger)
    for s in free:
        cols = [index[t] for t in itertools.combinations(s, 3)]
        h.addRow(1, highspy.kHighsInf, len(cols), cols, [1.0] * len(cols))
    h.run()
    info = h.getInfo()
    x = h.getSolution().col_value
    new = [t + (n + 1,) for i, t in enumerate(triples) if x[i] > 0.5]
    out = sorted(blocks) + new
    with open(dst, "w") as f:
        f.write("\n".join(" ".join(map(str, b)) for b in out) + "\n")
    print(f"n={n}: {len(blocks)} blocks, {len(free)} block-free 6-subsets, {len(new)} new blocks "
          f"(dual bound {info.mip_dual_bound:.0f}); T({n + 1},7,4) <= {len(out)} if verify.py accepts it")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
