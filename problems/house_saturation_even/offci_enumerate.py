"""Off-CI: all house-saturated graphs on N vertices with x <= X, by the enumeration of search.py.

    uv run python problems/house_saturation_even/offci_enumerate.py N [X]      # X = 1 if not given

Prints how many there are for each x, how many of them are primitive (no pendant triangle), the
primitive ones in graph6, and for even N whether the graphs with x = 1 are exactly the family
members D(i,j), Q(i,j), R(i,j), B'(i) of PROOF.md. Run times on one core: N = 10, X = 3: 20 s;
N = 11, X = 2 and N = 12, X = 1: see RESULT.md. It is evidence for the lists, not part of CI.
"""

from __future__ import annotations

import sys
from collections import Counter

from search import excess, families, isomorphic, pendant_triangles, saturated_graphs, to_graph6


def main() -> int:
    n = int(sys.argv[1])
    x_max = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    graphs = saturated_graphs(n, x_max)
    print(f"N = {n}: {len(graphs)} house-saturated graphs with x <= {x_max}")
    print("by x:", dict(sorted(Counter(excess(g) for g in graphs).items())))
    primitive = [g for g in graphs if not pendant_triangles(g)]
    print("primitive by x:", dict(sorted(Counter(excess(g) for g in primitive).items())))
    for g in primitive:
        print(f"  primitive, x = {excess(g)}, minimum degree {min(m.bit_count() for m in g)}: {to_graph6(g)}")
    if n % 2 == 0 and x_max >= 1:
        ones = [g for g in graphs if excess(g) == 1]
        members = [g for _, g in families(n)]
        same = len(ones) == len(members) and all(any(isomorphic(g, h) for h in members) for g in ones)
        print(f"x = 1: {len(ones)} graphs; they are the {len(members)} family members: {same}")
        for g in sorted(to_graph6(g) for g in ones):
            print(f"  {g}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
