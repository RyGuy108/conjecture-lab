"""Tests for problems/inertia_bound_order11: verify.py accepts the record, rejects near misses for the
right reason, and its parts agree with slower or separate computations."""

from __future__ import annotations

import copy
import itertools
import json
import random
import shutil
import subprocess
from pathlib import Path

import networkx as nx
import pytest
import sympy

from problems.inertia_bound_order11 import search, verify

HERE = Path(__file__).resolve().parent
RECORD = json.loads((HERE / "result.json").read_text())
needs_nauty = pytest.mark.skipif(
    shutil.which("nauty-geng") is None or shutil.which("gcc") is None, reason="nauty or gcc not installed"
)


def rows_of(G: nx.Graph) -> list[int]:
    return [sum(1 << j for j in G[i]) for i in range(len(G))]


def relabel(rows: list[int], order: list[int]) -> list[int]:
    n = len(rows)
    return [sum(1 << j for j in range(n) if rows[order[i]] >> order[j] & 1) for i in range(n)]


def test_verify_accepts_recorded_result(capsys: pytest.CaptureFixture[str]) -> None:
    assert verify.main([]) == 0
    out = capsys.readouterr().out
    assert "[1, 1, 1, 1, 2, 2, 5, 10, 31, 113]" in out
    assert "order 11: 573 listed" in out


def entry(data: dict, key: str, g6: str) -> dict:
    return next(e for e in data[key] if e["g6"] == g6)


def drop_order_9(d: dict) -> None:
    d["critical"].remove(next(e for e in d["critical"] if e["g6"][0] == "H"))


def drop_one_of_order_11(d: dict) -> None:
    d["critical"].remove(next(e for e in d["critical"] if e["g6"][0] == "J" and e["w"]))


def drop_order_11(d: dict) -> None:
    """All graphs of order 11 but the two exceptions."""
    d["critical"] = [e for e in d["critical"] if e["g6"][0] != "J" or e["w"] is None]


def swap_order_9_for_a_copy(d: dict) -> None:
    """Right count, one graph listed under another labelling in place of a missing one."""
    nine = [e for e in d["critical"] if e["g6"][0] == "H" and len(set(verify.decode(e["g6"]))) == 9]
    G = nx.from_graph6_bytes(nine[1]["g6"].encode())
    P = nx.empty_graph(9)
    P.add_edges_from((8 - i, 8 - j) for i, j in G.edges())
    w = {frozenset(e): x for e, x in zip(search.pairs(G), nine[1]["w"])}
    nine[0].update(
        g6=search.g6(P), alpha=nine[1]["alpha"], w=[w[frozenset((8 - i, 8 - j))] for i, j in search.pairs(P)]
    )


def claim_c5(d: dict) -> None:
    """The 5-cycle does attain the bound; its one minor, taken twice, is no contradiction."""
    d["not_attained"].append({"g6": "DUW", "sets": [[0, 1, 2, 3, 4], [0, 1, 2, 3, 4]]})
    d["least_order"], d["order_11_exceptions"] = 5, 4


def mislabel(d: dict) -> None:
    """The right sets under the other graph's name."""
    d["not_attained"][1]["sets"] = d["not_attained"][0]["sets"]



def set_value(key: str, value: object):
    return lambda d: d.__setitem__(key, value)


BAD = {
    "is not the least order": set_value("least_order", 10),
    "is not the least order ": set_value("least_order", 12),
    "values must be integers": set_value("least_order", True),
    "is not the length of not_attained": set_value("order_11_exceptions", 2),
    "not_attained must be a non-empty list": set_value("not_attained", []),
    "critical must be a non-empty list": set_value("critical", []),
    "no matrix for a graph of not_attained plus the edge": lambda d: d["one_edge_more"].pop(),
    "for the graphs under not_attained": lambda d: d["hermitian"].pop(),
    "hermitian_up_to_order is not": set_value("hermitian_up_to_order", 12),
    "expected the keys": lambda d: d.pop("hermitian"),
    "order 9: the list differs": drop_order_9,
    "order 11: 572 critical graphs listed, 573 expected": drop_one_of_order_11,
    "order 11: 2 critical graphs listed, 573 expected": drop_order_11,
    "is listed twice under critical": swap_order_9_for_a_copy,
    "do not conflict": claim_c5,
    "is not a single monomial": mislabel,
    "the product of the minors is not a square": lambda d: d["not_attained"][0]["sets"].pop(),
    "alpha of the set": lambda d: d["not_attained"][0]["sets"].__setitem__(0, [0, 2, 10]),
    "the matrix does not attain the bound": lambda d: d["one_edge_more"][0].update(
        w=[1] * len(d["one_edge_more"][0]["w"])
    ),
    "weights for": lambda d: d["critical"][200]["w"].pop(),
    "weights must be a list of integers": lambda d: d["critical"][200]["w"].__setitem__(0, True),
    "has no weight matrix and is not under": lambda d: d["critical"][200].update(w=None),
    "wrong alpha": lambda d: d["critical"][200].update(alpha=d["critical"][200]["alpha"] + 1),
    "the Hermitian matrix fails": lambda d: d["hermitian"][0].update(im=[0] * len(d["hermitian"][0]["im"])),
}


@pytest.mark.parametrize("message", BAD)
def test_near_misses_are_rejected_for_the_right_reason(message: str) -> None:
    data = copy.deepcopy(RECORD)
    BAD[message](data)
    with pytest.raises(verify.Reject, match=message.strip()):
        verify.check(data)


def test_a_graph_that_is_not_critical_is_rejected_in_the_critical_list() -> None:
    data = copy.deepcopy(RECORD)
    data["critical"][3] = {"g6": "Cr", "alpha": 2, "w": [1, 1, 1, 1]}  # the 4-cycle
    with pytest.raises(verify.Reject, match="not a connected alpha-critical graph"):
        verify.check(data)


def test_edge_that_is_not_critical_cannot_be_used() -> None:
    third = RECORD["not_attained"][2]
    rows = verify.decode(third["g6"])
    loose = [e for e in verify.edges(rows) if not verify.is_critical_edge(rows, *e)]
    assert loose == [(3, 4), (3, 7), (3, 8)]
    a = verify.alpha_of(rows)
    for S in itertools.combinations(range(11), 7):
        if verify.alpha_of(rows, sum(1 << v for v in S)) != a:
            continue
        polynomial = verify.minor(rows, list(S))
        if len(polynomial) == 1 and set(next(iter(polynomial))) & set(loose):
            with pytest.raises(verify.Reject, match="is not critical, its weight may be 0"):
                verify.show_not_attained("C", rows, [list(S)])
            return
    pytest.fail("no single-monomial minor uses a loose edge")


def test_critical_graphs_agree_with_the_definition_on_the_graph_atlas() -> None:
    """All graphs of order 2..7, by networkx: connected and alpha(G - e) > alpha(G) for all e."""

    def independence(G: nx.Graph) -> int:
        return max(len(c) for c in nx.find_cliques(nx.complement(G)))

    wanted: dict[int, set] = {n: set() for n in range(2, 8)}
    for G in nx.graph_atlas_g()[2:]:
        if nx.is_connected(G):
            a = independence(G)
            if all(independence(nx.restricted_view(G, [], [e])) > a for e in G.edges()):
                wanted[len(G)].add(verify.canonical(rows_of(G)))
    for n, codes in wanted.items():
        assert set(verify.critical_graphs(n)) == codes
    assert [len(wanted[n]) for n in range(2, 8)] == [1, 1, 1, 2, 2, 5]


def test_canonical_code_separates_and_identifies() -> None:
    rng = random.Random(1)
    atlas = [rows_of(G) for G in nx.graph_atlas_g()[1:]]
    assert len({verify.canonical(rows) for rows in atlas}) == len(atlas)
    for rows in rng.sample(atlas, 150) + [verify.decode(e["g6"]) for e in RECORD["not_attained"]]:
        order = list(range(len(rows)))
        rng.shuffle(order)
        assert verify.canonical(relabel(rows, order)) == verify.canonical(rows)


def test_eigenvalue_count_and_minors_agree_with_sympy() -> None:
    rng = random.Random(2)
    x = sympy.Symbol("x")
    for _ in range(25):
        n = rng.randint(1, 6)
        M = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i):
                M[i][j] = M[j][i] = rng.randint(-2, 2)
        roots = sympy.Poly(sympy.Matrix(M).charpoly(x).as_expr(), x)
        zero = next(k for k, c in enumerate(reversed(roots.all_coeffs())) if c)
        positive = 0 if zero == n else sum(
            m * sympy.Poly(f, x).count_roots(0, None) for f, m in sympy.factor_list(roots.as_expr())[1] if f != x
        )
        assert verify.nonnegative_eigenvalues(M) == positive + zero
        assert verify.nonnegative_eigenvalues(M) == search.exact_nonnegative(M)
    for item in RECORD["not_attained"][:2]:
        rows, S = verify.decode(item["g6"]), item["sets"][0]
        names = {e: sympy.Symbol(f"w{e[0]}_{e[1]}") for e in verify.edges(rows)}
        W = sympy.Matrix(len(S), len(S), lambda r, c: names.get((min(S[r], S[c]), max(S[r], S[c])), 0))
        mine = sum(c * sympy.prod([names[e] for e in key]) for key, c in verify.minor(rows, S).items())
        assert sympy.expand(W.det(method="berkowitz") - mine) == 0


@pytest.mark.parametrize("n", [12, 13])
def test_connected_exceptions_of_larger_order(n: int) -> None:
    """Corollary 4.3 of PROOF.md: more copies of the apex of the Groetzsch graph."""
    first = verify.decode(RECORD["not_attained"][0]["g6"])
    H = nx.empty_graph(n)
    H.add_edges_from((i, j) for i, j in itertools.combinations(range(11), 2) if not first[i] >> j & 1)
    H.add_edges_from((i, k) for i in range(5, 10) for k in range(11, n))
    rows = rows_of(nx.complement(H))
    assert verify.connected(rows) and verify.is_critical(rows) and verify.alpha_of(rows) == 2
    verify.show_not_attained("larger", rows, RECORD["not_attained"][0]["sets"])


def test_no_exception_is_an_induced_subgraph_of_paley_17() -> None:
    squares = {x * x % 17 for x in range(1, 17)}
    P = nx.empty_graph(17)
    P.add_edges_from((i, j) for i, j in itertools.combinations(range(17), 2) if (j - i) % 17 in squares)
    for item in RECORD["not_attained"]:
        G = nx.from_graph6_bytes(item["g6"].encode())
        assert not nx.algorithms.isomorphism.GraphMatcher(P, G).subgraph_is_isomorphic()


@needs_nauty
def test_c_programs_agree_with_verify(tmp_path: Path) -> None:
    for name in ("critical_cover", "critical_extend"):
        subprocess.run(["gcc", "-O2", "-o", str(tmp_path / name), str(HERE / f"{name}.c")], check=True)
    for n in (6, 7, 8):
        mine = set(verify.critical_graphs(n))
        for name, args in (("critical_cover", ["-cq", str(n)]), ("critical_extend", ["-q", str(n - 1)])):
            graphs = subprocess.run(["nauty-geng", *args], capture_output=True, check=True).stdout
            out = subprocess.run([str(tmp_path / name)], input=graphs, capture_output=True, check=True).stdout
            found = [verify.decode(line.split()[0]) for line in out.decode().splitlines()]
            assert {verify.canonical(rows) for rows in found if verify.connected(rows)} == mine


def test_check_lemmas_from_the_definitions():
    """PROOF.md's statements on small cases (METHOD.md section 7), and that the check can fail."""
    from problems.inertia_bound_order11 import check_lemmas

    assert check_lemmas.main([]) == 0
    assert check_lemmas.main(["--self-test"]) == 0
