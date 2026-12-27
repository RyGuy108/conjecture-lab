"""Off CI: the graphs with independence number 2 on 15 vertices in which every edge is needed.

Run from the repo root:
    uv run python problems/inertia_hermitian_alpha2/offci_order15.py search   # about 45 minutes; writes order15.json.gz
    uv run python problems/inertia_hermitian_alpha2/offci_order15.py check    # about 2 minutes, integers only

There are 5036 such graphs, the complements of the maximal triangle-free graphs on 15 vertices. "search"
looks for an exact Hermitian weight matrix with 2 eigenvalues >= 0 for each (search.py; floats, then an
exact test) and writes order15.json.gz: the graphs with a matrix, and the graphs for which none was found.
Finding none proves nothing about a graph.

"check" reads order15.json.gz and uses only the integer code of verify.py: the list of 5036 graphs is
generated again by verify.py's own generator, every recorded matrix is tested exactly, and the graphs
without a matrix must be exactly one graph, the complement of the Clebsch graph minus a vertex.

This is not part of verify.py because it takes too long for CI and the file is large. It shows:
every graph with independence number 2 on 15 vertices that has a matrix-carrying graph as a spanning
subgraph attains the inertia bound, so the only graphs on 15 vertices that may fail to attain it are
those in which every spanning subgraph with independence number 2 and every edge needed is the
complement of the Clebsch graph minus a vertex. By RESULT.md that leaves one question.
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import search  # noqa: E402
import verify  # noqa: E402

RECORD = Path(__file__).with_name("order15.json.gz")
NUMBER = 5036  # maximal triangle-free graphs on 15 vertices, House of Graphs (STATEMENT.md)


def run_search() -> int:
    graphs = search.extend(search.mtf_lists(14)[14])
    print(f"{len(graphs)} maximal triangle-free graphs on 15 vertices", flush=True)
    with_matrix, without = [], []
    for k, mtf in enumerate(graphs):
        found = search.certificate(mtf)
        name = search.to_graph6(search.complement(mtf))
        if found is None:
            without.append(name)
            print(f"no matrix found for {name}", flush=True)
        else:
            with_matrix.append({"graph": name, "z": found[0], "w": found[1]})
        if (k + 1) % 500 == 0:
            print(f"{k + 1} graphs done", flush=True)
    text = json.dumps({"order": 15, "graphs": with_matrix, "without_matrix": without}, separators=(",", ":"))
    with gzip.GzipFile(RECORD, "wb", mtime=0) as handle:
        handle.write(text.encode())
    print(f"wrote {RECORD.name}: {len(with_matrix)} graphs with a matrix, {len(without)} without")
    return 0


def run_check() -> int:
    record = json.loads(gzip.decompress(RECORD.read_bytes()))
    try:
        verify.need(isinstance(record, dict) and sorted(record) == ["graphs", "order", "without_matrix"], "wrong keys")
        verify.no_floats(record)
        verify.need(record["order"] == 15, "order is not 15")
        classes = verify.Classes()
        for position, item in enumerate(record["graphs"]):
            where = f"graph {position}"
            verify.need(isinstance(item, dict) and sorted(item) == ["graph", "w", "z"], f"{where}: needs exactly graph, z, w")
            adj = verify.from_graph6(item["graph"])
            verify.need(len(adj) == 15, f"{where}: not on 15 vertices")
            verify.need(verify.alpha_two_and_edge_critical(adj), f"{where}: alpha is not 2 or an edge can be deleted")
            verify.check_matrix(adj, item["z"], item["w"], where)
            verify.need(classes.add(adj), f"{where}: listed twice up to isomorphism")
        with_matrix = classes.size
        rest = [verify.from_graph6(name) for name in record["without_matrix"]]
        for adj in rest:
            verify.need(len(adj) == 15 and verify.alpha_two_and_edge_critical(adj), "a graph without a matrix is not of the right kind")
            verify.need(classes.add(adj), "a graph without a matrix is listed twice or has a matrix")
        generated = verify.all_lists(15)[15]
        verify.need(len(generated) == NUMBER, f"{len(generated)} graphs generated, {NUMBER} published")
        verify.need(classes.size == NUMBER, f"{classes.size} graphs recorded, {NUMBER} generated")
        verify.need(all(classes.find(g) for g in generated), "a generated graph is not recorded")
        clebsch = verify.clebsch()
        minus = [((row >> 1) & ((1 << 15) - 1)) for row in clebsch[1:]]  # the Clebsch graph without vertex 0
        target = verify.complement(minus)
        verify.need(len(rest) == 1 and verify.isomorphic(rest[0], verify.colouring(rest[0]), target, verify.colouring(target)),
                    "the graphs without a matrix are not exactly the complement of the Clebsch graph minus a vertex")
    except verify.Reject as error:
        print(f"REJECTED: {error}")
        return 1
    print(f"checked: {NUMBER} graphs on 15 vertices with alpha = 2 and every edge needed (generated here); {with_matrix} have an exact "
          "Hermitian weight matrix with 2 eigenvalues >= 0; the one without is the complement of the Clebsch graph minus a vertex")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["search"]:
        sys.exit(run_search())
    if sys.argv[1:] == ["check"]:
        sys.exit(run_check())
    print(__doc__)
    sys.exit(2)
