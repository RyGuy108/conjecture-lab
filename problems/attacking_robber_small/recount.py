"""Off-CI: all connected graphs of one order on which three cops lose, with verify.py's own routines.

Run from the repo root (order 13 takes about an hour of CPU time in plain Python):
    uv run python problems/attacking_robber_small/recount.py 13 CHECKPOINT_DIR

The work is split by maximum degree and by the number of low vertices outside the closed
neighbourhood of vertex 0; each finished piece is a file in CHECKPOINT_DIR and is not redone.
Prints one line "adjacency-list cc c" for each class, then the number of classes.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify


def main() -> int:
    n, folder = int(sys.argv[1]), Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    classes: list[list[int]] = []
    tried: list[list[int]] = []
    for top in range(3, n):
        r = n - 1 - top
        for low_r in range(r + 1):
            piece = folder / f"n{n}_maxdeg{top}_low{low_r}.json"
            if piece.exists():
                found = json.loads(piece.read_text(encoding="utf-8"))
            else:
                found = []
                high_r = ((1 << r) - 1) & ~((1 << low_r) - 1)
                for rest in verify.marked_graphs(r, low_r, top):
                    verify.extend_rest(n, top, r, low_r, high_r, rest, found)
                piece.write_text(json.dumps(found), encoding="utf-8")
            print(
                f"maximum degree {top}, {low_r} low: {len(found)} labelled graphs",
                file=sys.stderr,
                flush=True,
            )
            for adj in found:
                if any(verify.isomorphic(adj, other) for other in tried):
                    continue
                tried.append(adj)
                if not verify.cops_win(adj, 3, True):
                    classes.append(adj)
                    print(
                        adj,
                        verify.number_of_cops(adj, True),
                        verify.number_of_cops(adj, False),
                        flush=True,
                    )
    print(f"order {n}: {len(classes)} connected graphs with cc >= 4")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
