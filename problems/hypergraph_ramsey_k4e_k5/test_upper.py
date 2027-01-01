"""Tests for verify_upper.py (the exact check of R <= 15), upper_search.py and link_cases.py."""

from __future__ import annotations

import itertools
import json
import math
import random
from pathlib import Path

import pytest

from problems.hypergraph_ramsey_k4e_k5 import link_cases, upper_search
from problems.hypergraph_ramsey_k4e_k5 import verify_upper as vu

HERE = Path(__file__).parent


def thirteen() -> list[frozenset]:
    """The recorded good colourings of the triples of 13 points."""
    out = []
    for name in ("result.json", "controls/verify/good/n13_cyclic_and_z12.json",
                 "controls/verify/good/n13_unrestricted_sat.json"):
        for c in json.loads((HERE / name).read_text())["colourings"]:
            if c["n"] == 13:
                out.append(frozenset(tuple(t) for t in c["red"]))
    return out


def certificate() -> dict:
    return json.loads((HERE / "upper15_certificate.json").read_text())


def test_types_of_few_points_by_brute_force():
    """Up to 5 points: every one of the 2^C(k,3) colourings, classes by all k! renamings."""
    for k in (3, 4, 5):
        triples, classes = vu.triples_of(k), set()
        for bits in itertools.product((0, 1), repeat=len(triples)):
            red = frozenset(t for t, b in zip(triples, bits) if b)
            if vu.is_good(red, k):
                classes.add(min(vu.rename(red, p) for p in itertools.permutations(range(k))))
        assert len(classes) == len(vu.good_colourings(k)) == {3: 2, 4: 3, 5: 10}[k]


def test_type_counts_agree_with_lidicky_and_pfender():
    """arXiv:1704.03592 uses 5,802 flags of order 7 for this number. Its flags are blow-ups: some
    points may be copies of one another, and a triple with two copies has no colour. So a flag is
    a good colouring of k points with sizes that sum to 7, up to isomorphism; for k < 3 there is
    no coloured triple and nothing to tell the flags apart."""
    total = 1
    for k in range(3, 7):
        sizes = [q for q in itertools.product(range(1, 8), repeat=k) if sum(q) == 7]
        for red in vu.good_colourings(k):
            autos = [p for p in itertools.permutations(range(k)) if vu.rename(red, p) == red]
            total += len({min(tuple(q[i] for i in p) for p in autos) for q in sizes})
    assert total + len(vu.good_colourings(7)) == 5802


def test_canonical_is_an_isomorphism_invariant():
    rng = random.Random(1)
    for red in thirteen():
        for _ in range(40):
            points = rng.sample(range(13), 7)
            a = vu.canonical(vu.induced(red, tuple(points)), 7)
            rng.shuffle(points)
            assert vu.canonical(vu.induced(red, tuple(points)), 7) == a


@pytest.mark.parametrize("which", range(13))
def test_identity_on_real_colourings(which):
    """With n = 13 in place of 15 a block of the certificate still gives valid inequalities. On a
    good colouring of T(13), the sum of F over the 7-sets must be equal to the sum of v'Yv over
    theta, computed here from the definition, and must not be negative."""
    n, b = 13, certificate()["blocks"][which]
    s, k = b["s"], b["m"]
    block = vu.Block(b, n)
    multiple = math.lcm(*(math.comb(n - t, 7 - t) for t in range(1, 8)))
    weight = [0] + [multiple // math.comb(n - t, 7 - t) for t in range(1, 8)]
    T = math.comb(n - s, k - s)
    for red in thirteen()[which % 2::2]:
        memo: dict = {}
        left = 0
        for S in itertools.combinations(range(n), 7):
            h = vu.induced(red, S)
            if h not in memo:
                memo[h] = block.value(frozenset(h), weight)
            left += memo[h]
        right = 0
        for base in itertools.combinations(range(n), s):
            for theta in itertools.permutations(base):
                if vu.induced(red, theta) != block.sigma:
                    continue
                v = [0] * len(b["flags"])
                rest = [y for y in range(n) if y not in base]
                for extra in itertools.combinations(rest, k - s):
                    v[block.index[vu.flag_name(vu.induced(red, theta + extra), s, k)]] += 1
                assert sum(v) == T
                right += sum(sum(r * x for r, x in zip(row, v)) ** 2 for row in b["R"])
                for m, q, a in b["cuts"]:
                    av = sum(r * x for r, x in zip(a, v))
                    right += 2 * m * T * T * (av - q) * (av - q - 1)
        assert left == multiple * right >= 0


def test_default_certificate_has_n_15():
    assert certificate()["n"] == 15


def test_wrong_n_is_rejected(tmp_path):
    """The same matrices say nothing about 14 points."""
    c = certificate()
    c["n"] = 14
    path = tmp_path / "c.json"
    path.write_text(json.dumps(c))
    with pytest.raises(vu.Rejected, match="F >= 0"):
        vu.check(path)


def test_a_missing_flag_is_noticed():
    """Dropping any one flag of a block on one point is rejected, whatever the matrix says."""
    b = next(b for b in certificate()["blocks"] if b["s"] == 1)
    for gone in range(len(b["flags"])):
        flags = b["flags"][:gone] + b["flags"][gone + 1:]
        block = vu.Block(b | {"flags": flags, "R": [], "cuts": []}, 15)
        with pytest.raises(vu.Rejected, match="a flag is missing"):
            for red in vu.good_colourings(5):
                rest = ((0, 5, 6), (1, 5, 6)) + red  # any colouring of 7 points will do
                block.value(frozenset(rest), [1] * 8)


def test_search_matrices_match_the_checker():
    """upper_search.entries and verify_upper.Block give the same F for a random matrix."""
    rng, n = random.Random(2), 15
    b = next(b for b in certificate()["blocks"] if b["s"] == 3)
    names = {vu.flag_name(tuple(map(tuple, f)), 3, 5): i for i, f in enumerate(b["flags"])}
    b = b | {"R": [[rng.randrange(-3, 4) for _ in b["flags"]] for _ in range(3)], "cuts": []}
    block = vu.Block(b, n)
    multiple = math.lcm(*(math.comb(n - t, 7 - t) for t in range(1, 8)))
    weight = [0] + [multiple // math.comb(n - t, 7 - t) for t in range(1, 8)]
    Y = [[sum(r[i] * r[j] for r in b["R"]) for j in names.values()] for i in names.values()]
    for S in list(itertools.combinations(range(13), 7))[::300]:
        red = vu.induced(thirteen()[0], S)
        total = 0.0
        for (key, f, g), w in upper_search.entries((red, n, [(3, 5)])):
            if key[2] == block.sigma:
                total += (1 if f == g else 2) * w * Y[names[f]][names[g]]
        assert total * multiple == pytest.approx(block.value(frozenset(red), weight), abs=1e-3)


def test_link_graphs_by_brute_force():
    """Triangle-free graphs of maximum degree at most 3 on 6 points, from all 2^15 graphs."""
    pairs, n = list(itertools.combinations(range(6), 2)), 6
    perms, found = list(itertools.permutations(range(n))), set()
    seen: set = set()
    for bits in range(1 << 15):
        edges = frozenset(p for i, p in enumerate(pairs) if bits >> i & 1)
        if len(edges) < 6 or edges in seen:
            continue
        if max(sum(x in e for e in edges) for x in range(n)) > 3 or any(
                {(a, b), (a, c), (b, c)} <= edges for a, b, c in itertools.combinations(range(n), 3)):
            continue
        seen |= {frozenset(tuple(sorted((p[a], p[b]))) for a, b in edges) for p in perms}
        found.add(edges)
    graphs = link_cases.link_graphs(6, 3, 6)
    assert len(graphs) == len(found)
    for g in graphs:
        edges = frozenset((i, j) for i, j in pairs if g[i] >> j & 1)
        assert edges in seen


def test_link_graph_count():
    """The 1,606 graphs: 1,443 with 18 edges and 163 with 19, each as required."""
    graphs = link_cases.link_graphs()
    sizes = [sum(x.bit_count() for x in g) // 2 for g in graphs]
    assert (sizes.count(18), sizes.count(19), len(sizes)) == (1443, 163, 1606)
    for g in graphs:
        assert max(x.bit_count() for x in g) <= 3
        assert not any(g[i] >> j & 1 and g[i] & g[j] for i in range(13) for j in range(i))


def test_link_formula_means_a_good_colouring_with_that_link():
    """The link literals fix the 78 triples at point 0 to the graph."""
    var, _, _ = link_cases.base_formula()
    g = link_cases.link_graphs()[7]
    lits = link_cases.link_literals(var, g)
    assert len(lits) == 78 and len({abs(x) for x in lits}) == 78
    red = {t for t, v in var.items() if v in set(lits)}
    assert red == {(0, i + 1, j + 1) for i in range(13) for j in range(i + 1, 13) if g[i] >> j & 1}


def test_link_manifest():
    """The record lists distinct graphs of the list, and says how many there are."""
    record = json.loads((HERE / "link_manifest.json").read_text())
    indices = [row[0] for row in record["refuted"]]
    assert record["graphs"] == 1606 and len(set(indices)) == len(indices) == 515
    assert all(0 <= i < 1606 and len(row[3]) == 64 for i, row in zip(indices, record["refuted"]))
