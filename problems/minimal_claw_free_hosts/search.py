"""Write the graph of Theorem A (PROOF.md) and hosts for the small graphs that Theorems B and C leave, for verify.py.

The lists come from nauty's geng (all graphs with at most 8 vertices, then the filters of PROOF.md, section 5) and from a SAT solver, which found a
minimal claw-free graph around a given graph. Here they are only written out, with the embeddings.

Run from the repo root: uv run python problems/minimal_claw_free_hosts/search.py [OUT]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

NINE = {0: (3, 6, 7, 8), 1: (4, 5, 6, 7, 8), 2: (4, 5), 3: (6, 7), 4: (5, 6, 8), 5: (7, 8), 6: (8,), 7: (8,)}
HOSTS = (  # graph6
    "JCpeu\\kjYm?",
    "JEhetvRZtW?",
    "JEit\\|etMu?",
    "LEhtt^Q^untgmh",
    "LEh}tvRvj[mki}",
    "N?otTLiLQ_xChTVHKjO",
    "OCpeuhYZijXhPRYkCaP?F",
)
SMALL = """
FCZMg FEhtw FEhuo FEh}o FEj\\w FQjVG G?otTK GCQbRK GCQuUk GCQueS GCXm]s GCXmeS GCZI}k GCZLbS GCZLd[ GCZLew GCZLuw GCZMmw GCZMm{ GCZTeW
GCZTuW GCpdR[ GCpdeo GCpeu[ GCpeug GCrRU[ GCrRUs GCrRUw GEher[ GEhets GEhtl{ GEhtrk GEhtt[ GEhtt{ GEhtu{ GEhuTw GEhuUs GEhurw GEhuts GEhutw
GEhut{ GEhuu{ GEhu|{ GEh}ts GEh}tw GEh}t{ GEh}u{ GEh}|{ GEirtw GEit\\{ GEj\\u{ GQjReW GQjRfK GQjRfW GQjRvG GQjVNk GQjVNo GQjVNw GQjVVK
GQjdmk
""".split()


def from_graph6(text: str) -> list[set[int]]:
    n = ord(text[0]) - 63
    bits = [(ord(c) - 63) >> i & 1 for c in text[1:] for i in range(5, -1, -1)]
    near: list[set[int]] = [set() for _ in range(n)]
    for (a, b), bit in zip(((a, b) for b in range(n) for a in range(b)), bits, strict=False):
        if bit:
            near[a].add(b)
            near[b].add(a)
    return near


def edges(near: list[set[int]]) -> list[list[int]]:
    return [[a, b] for a, x in enumerate(near) for b in sorted(x) if a < b]


def embedding(small: list[set[int]], big: list[set[int]]) -> list[int] | None:
    """A map that makes the one graph an induced subgraph of the other."""

    def extend(f: list[int]) -> list[int] | None:
        v = len(f)
        if v == len(small):
            return f
        for w in range(len(big)):
            if w not in f and all((u in small[v]) == (x in big[w]) for u, x in enumerate(f)):
                found = extend([*f, w])
                if found:
                    return found
        return None

    return extend([])


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    hosts = [from_graph6(h) for h in HOSTS]
    inside = []
    for text in SMALL:
        near = from_graph6(text)
        host, f = next((i, f) for i, h in enumerate(hosts) if (f := embedding(near, h)))
        inside.append({"vertices": len(near), "edges": edges(near), "host": host, "map": f})
    record = {
        "without": [{"vertices": 9, "edges": [[a, b] for a, x in NINE.items() for b in x], "edge": [0, 8]}],
        "largest": 8,
        "hosts": [{"vertices": len(h), "edges": edges(h)} for h in hosts],
        "inside": inside,
    }
    out.write_text(json.dumps(record, separators=(",", ":")) + "\n")
    print(f"{len(inside)} graphs in {len(hosts)} hosts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
