"""Tests for codegree_cubes.py: the cases lose no good colouring, the clauses mean what they
should, and the recorded trees are complete."""

from __future__ import annotations

import itertools
import json
import random
import shutil
import subprocess
from pathlib import Path

import pytest

from problems.hypergraph_ramsey_k4e_k5 import codegree_cubes as cd
from problems.hypergraph_ramsey_k4e_k5 import search

HERE = Path(__file__).parent


def good(n: int, red: set) -> bool:
    return (all(sum(t in red for t in itertools.combinations(q, 3)) <= 2
                for q in itertools.combinations(range(n), 4))
            and all(any(t in red for t in itertools.combinations(f, 3))
                    for f in itertools.combinations(range(n), 5)))


def relabel(red: set, p) -> set:
    """The colouring with point x renamed p[x]."""
    return {tuple(sorted(p[x] for x in t)) for t in red}


def normal_form(n: int, red: set, rng: random.Random) -> tuple[str, set]:
    """Follow the docstring: a pair of largest codegree, with the fewest red triples inside its
    neighbourhood, goes to {0,1}, its points to N, the
    inner 3-graph to its representative; then apply symmetries while one lowers the vector."""
    deg = {ab: [x for x in range(n) if x not in ab and tuple(sorted((*ab, x))) in red]
           for ab in itertools.combinations(range(n), 2)}
    k = max(map(len, deg.values()))
    def inside(p):
        return sum(t in red for t in itertools.combinations(deg[p], 3))
    top = [p for p in deg if len(deg[p]) == k]
    ab = rng.choice([p for p in top if inside(p) == min(map(inside, top))])
    pts = deg[ab]
    inner = {t for t in itertools.combinations(range(k), 3)
             if tuple(sorted(pts[x] for x in t)) in red}
    name, (_, rep) = next((c, v) for c, v in cd.cases(n).items()
                          if v[0] == k and v[1] == cd.canonical(k, inner))
    place = next(p for p in itertools.permutations(range(k))
                 if tuple(sorted(tuple(sorted(p[x] for x in t)) for t in inner)) == rep)
    p = {ab[0]: 0, ab[1]: 1} | {pts[x]: 2 + place[x] for x in range(k)}
    for x in range(n):
        p.setdefault(x, len(p))
    red = relabel(red, p)
    order, moves = cd.triple_order(n, k), cd.symmetries(n, k, rep)
    while True:
        x = [t in red for t in order]
        for s in moves:
            other = relabel(red, s)
            if [t in other for t in order] < x:
                red = other
                break
        else:
            return name, red


def satisfies(n: int, name: str, red: set) -> bool:
    from pysat.solvers import Solver
    triples, var, clauses, fixed, _ = cd.formula(n, *cd.cases(n)[name])
    with Solver(name="cadical195", bootstrap_with=clauses + [[x] for x in fixed]) as s:
        return s.solve(assumptions=[var[t] if t in red else -var[t] for t in triples])


def sample(n: int, seed: int) -> set:
    """A good colouring from the plain clauses with random phases and a random relabelling."""
    from pysat.solvers import Solver
    rng = random.Random(seed)
    triples = list(itertools.combinations(range(n), 3))
    var = {t: i + 1 for i, t in enumerate(triples)}
    with Solver(name="minisat22", bootstrap_with=search.base_clauses(n, var)) as s:
        s.set_phases([v if rng.random() < 0.4 else -v for v in var.values()])
        assert s.solve()
        true = {x for x in s.get_model() if x > 0}
    p = list(range(n))
    rng.shuffle(p)
    return relabel({t for t in triples if var[t] in true}, p)


def test_inner_classes():
    """Against a direct enumeration on 4 and 5 points, and the end at 8 points."""
    for k in (4, 5):
        triples = list(itertools.combinations(range(k), 3))
        direct = set()
        for bits in itertools.product((0, 1), repeat=len(triples)):
            e = {t for t, b in zip(triples, bits) if b}
            if all(1 <= sum(t in e for t in itertools.combinations(q, 3)) <= 2
                   for q in itertools.combinations(range(k), 4)):
                direct.add(cd.canonical(k, e))
        assert cd.inner_classes(k) == sorted(direct)
    assert [len(cd.inner_classes(k)) for k in range(1, 9)] == [1, 1, 2, 2, 4, 7, 1, 0]


def test_at_most_exact():
    from pysat.solvers import Solver
    for m, k in ((4, 1), (5, 2), (6, 4), (6, 5)):
        xs = list(range(1, m + 1))
        clauses, _ = cd.at_most(xs, k, m + 1)
        with Solver(name="minisat22", bootstrap_with=clauses) as s:
            for bits in itertools.product((0, 1), repeat=m):
                lits = [x if b else -x for x, b in zip(xs, bits)]
                assert s.solve(assumptions=lits) == (sum(bits) <= k)


@pytest.mark.parametrize("n", [6, 8, 10, 12])
def test_no_good_colouring_lost(n):
    """Random good colourings: the normal form is good and satisfies the formula of its case."""
    rng = random.Random(n)
    seen = set()
    for seed in range(6):
        red = sample(n, seed)
        assert good(n, red)
        name, red = normal_form(n, red, rng)
        seen.add(name)
        assert good(n, red) and satisfies(n, name, red)
    assert seen


def test_known_13_point_colourings_kept():
    rng = random.Random(13)
    files = [HERE / "result.json", *sorted((HERE / "controls/verify/good").glob("n13*.json"))]
    count = 0
    for f in files:
        for c in json.loads(f.read_text())["colourings"]:
            if c["n"] != 13:
                continue
            p = list(range(13))
            rng.shuffle(p)
            name, red = normal_form(13, relabel({tuple(t) for t in c["red"]}, p), rng)
            assert good(13, red) and satisfies(13, name, red)
            count += 1
    assert count >= 3


def test_models_are_good_with_the_stated_codegree():
    """A model of a case at n = 10 is a good colouring whose largest codegree is k at {0,1}."""
    from pysat.solvers import Solver
    found = 0
    for k, inner in cd.cases(10).values():
        triples, _, clauses, fixed, _ = cd.formula(10, k, inner)
        with Solver(name="cadical195", bootstrap_with=clauses + [[x] for x in fixed]) as s:
            if not s.solve():
                continue
            true = {x for x in s.get_model() if x > 0}
        red = {t for i, t in enumerate(triples) if i + 1 in true}
        assert good(10, red)
        deg = [sum(set(ab) <= set(t) for t in red) for ab in itertools.combinations(range(10), 2)]
        assert deg[0] == max(deg) == k
        found += 1
    assert found


def test_neighbourhood_clauses_exact():
    """On 6 points, k = 3 and 4: satisfied exactly when every pair with k points x, {a,b,x}
    red, has at least r red triples among them (random colourings, good or not)."""
    rng = random.Random(6)
    triples = list(itertools.combinations(range(6), 3))
    var = {t: i + 1 for i, t in enumerate(triples)}
    outcomes = set()
    for k, r in ((3, 1), (4, 2), (4, 3)):
        clauses = cd.neighbourhoods(6, var, k, r)
        for _ in range(300):
            red = {t for t in triples if rng.random() < 0.6}
            want = all(sum(t in red for t in itertools.combinations(pts, 3)) >= r
                       for a, b in itertools.combinations(range(6), 2)
                       for pts in itertools.combinations([x for x in range(6) if x not in (a, b)], k)
                       if all(tuple(sorted((a, b, x))) in red for x in pts))
            true = {var[t] for t in red}
            assert want == all(any((x in true) if x > 0 else (-x not in true) for x in c)
                               for c in clauses)
            outcomes.add(want)
    assert outcomes == {True, False}


def test_symmetries_keep_the_case():
    for k, inner in cd.cases(14).values():
        fixed = relabel(set(inner), {x: x + 2 for x in range(k)}) | {(0, 1, x + 2) for x in range(k)}
        for s in cd.symmetries(14, k, inner):
            assert sorted(s) == list(range(14)) and all(s[s[x]] == x for x in range(14))
            assert relabel(fixed, s) == fixed
            assert {s[0], s[1]} == {0, 1} and {s[x + 2] for x in range(k)} == {x + 2 for x in range(k)}


@pytest.mark.parametrize("tree, ok", [
    ([["leaf"]], True), ([5, ["a"], 7, ["b"], ["c"]], True),
    ([5, ["a"]], False), ([["a"], ["b"]], False), ([], False),
    ([5, 5, ["a"], ["b"], ["c"]], False), ([0, ["a"], ["b"]], False), ([365, ["a"], ["b"]], False)])
def test_tree_format(tree, ok):
    if ok:
        list(cd.leaves(tree, 364))
    else:
        with pytest.raises(ValueError):
            list(cd.leaves(tree, 364))


@pytest.fixture(scope="module")
def tools(tmp_path_factory):
    if not shutil.which("gcc"):
        pytest.skip("needs gcc")
    d = tmp_path_factory.mktemp("tools")
    subprocess.run(["gcc", "-O2", "-o", d / "lrat_check", HERE / "lrat_check.c"], check=True)
    subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", d / "split.so",
                    HERE / "split_literal.c"], check=True)
    return d


def test_run_end_to_end(tools, tmp_path):
    """Codegree 7 at n = 14 with a tiny budget, so that it splits; then the manifest of a run
    with the other cases missing is complete in shape and reported as open."""
    args = [str(tmp_path / "w"), str(tools / "lrat_check"), str(tools / "split.so")]
    assert cd.main(["run", *args, "--only", "7.0", "--budget", "300", "--jobs", "2"]) == 0
    out = tmp_path / "m.json"
    assert cd.main(["manifest", args[0], str(out)]) == 0
    data = json.loads(out.read_text())
    tree = data["cases"]["7.0"]["tree"]
    assert data["totals"]["splits"] > 0 and "open" not in tree
    assert cd.main(["check-manifest", str(out)]) == 1  # the other 17 cases are open
    assert cd.main(["redo", str(out), "7.0", "0", args[1], str(tmp_path / "r")]) == 0
    tree.pop()
    out.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        cd.check_manifest(str(out))


def test_run_finds_a_colouring(tools, tmp_path):
    """The same pipeline at n = 10, where good colourings exist, ends with a checked one."""
    args = [str(tmp_path / "w"), str(tools / "lrat_check"), str(tools / "split.so")]
    assert cd.main(["run", *args, "--n", "10", "--only", "4.0", "--jobs", "2"]) == 2
    c = json.loads((tmp_path / "w/witness.json").read_text())["colourings"][0]
    assert good(10, {tuple(t) for t in c["red"]})
