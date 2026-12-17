"""Tests for cube_conquer.py: the symmetry breaking keeps a member of every isomorphism class
(small n), the lex-leader clauses mean what they should (n = 14), the unit-propagation LRAT
proofs are valid, and the recorded cube manifest covers every cube."""

from __future__ import annotations

import itertools
import json
import random
from pathlib import Path

import pytest

from problems.hypergraph_ramsey_k4e_k5 import cube_conquer as cc
from problems.hypergraph_ramsey_k4e_k5 import search

HERE = Path(__file__).parent


def group(n: int):
    """All permutations of Sym({0,1,2,3}) x Sym({4..n-1})."""
    for p in itertools.permutations(range(4)):
        for q in itertools.permutations(range(4, n)):
            yield list(p) + list(q)


def vec(red: set, n: int, perm=None) -> tuple:
    """0/1 vector, in triple_order(n), of the colouring relabelled by perm: triple t gets
    the colour of perm(t)."""
    out = []
    for t in cc.triple_order(n):
        u = t if perm is None else tuple(sorted(perm[x] for x in t))
        out.append(1 if u in red else 0)
    return tuple(out)


def satisfies_sb(n: int, red: set) -> bool:
    """Does the colouring (with its auxiliaries chosen by the solver) satisfy B + units?"""
    from pysat.solvers import Solver
    triples, var, nv, base, units, z = cc.formula(n)
    lits = [var[t] if t in red else -var[t] for t in triples]
    with Solver(name="cadical195", bootstrap_with=base + [[u] for u in units]) as s:
        return s.solve(assumptions=lits)


def test_orbits_n6() -> None:
    """n = 6: every orbit, under Sym({0..3}) x Sym({4,5}), of good colourings with {0,1,2,3}
    all blue contains a model of B + units, and every model is such a colouring."""
    from pysat.solvers import Solver
    n = 6
    triples, var, nv, base, units, z = cc.formula(n)
    good = search.base_clauses(n, var) + [[u] for u in units]
    with Solver(name="cadical195", bootstrap_with=good) as s:
        X = {frozenset(t for t in triples if m[var[t] - 1] > 0) for m in s.enum_models()}
    orbit_min = {}
    for red in X:
        key = min(vec(red, n, g) for g in group(n))
        orbit_min.setdefault(key, red)
    hit = set()
    with Solver(name="cadical195", bootstrap_with=base + [[u] for u in units]) as s:
        while s.solve():
            m = s.get_model()
            red = frozenset(t for t in triples if m[var[t] - 1] > 0)
            assert red in X
            hit.add(min(vec(red, n, g) for g in group(n)))
            s.add_clause([-m[var[t] - 1] for t in triples])
    assert len(X) == 6288 and hit == set(orbit_min) and len(hit) > 100


def random_good(n: int, rng: random.Random):
    """A good colouring of T(n) with {0,1,2,3} all blue, from CaDiCaL with random phases."""
    from pysat.solvers import Solver
    triples, var, nv, base, units, z = cc.formula(n)
    cls = search.base_clauses(n, var) + [[u] for u in units]
    with Solver(name="cadical195", bootstrap_with=cls) as s:
        s.set_phases([v if rng.random() < 0.3 else -v for v in range(1, len(triples) + 1)])
        assert s.solve()
        m = s.get_model()
    return {t for t in triples if m[var[t] - 1] > 0}


@pytest.mark.parametrize("n,samples", [(7, 25), (8, 12)])
def test_orbit_minimum_satisfies_sb(n: int, samples: int) -> None:
    """n = 7, 8: for sampled good colourings with {0..3} blue, the lexicographically least
    member of the Sym({0..3}) x Sym({4..n-1}) orbit (triple_order) satisfies B + units."""
    rng = random.Random(n)
    triples = list(itertools.combinations(range(n), 3))
    order = cc.triple_order(n)
    G = list(group(n))
    for _ in range(samples):
        red = random_good(n, rng)
        best = min(G, key=lambda g: vec(red, n, g))
        red_min = {t for t, b in zip(order, vec(red, n, best)) if b}
        assert len(red_min) == len(red) and set(triples) >= red_min
        assert satisfies_sb(n, red_min)


def test_lexleader_matches_definition_n14() -> None:
    """n = 14: with the triple variables fixed, the lex-leader clauses are satisfiable iff
    x <=_lex x o s (triple_order) for every transposition s in the group."""
    n = cc.N
    rng = random.Random(14)
    triples, var, nv, base, units, z = cc.formula(n)
    lex = base[len(search.base_clauses(n, var)):]
    perms = [search.transposition(n, i, j) for i in range(4) for j in range(i + 1, 4)]
    perms += [search.transposition(n, i, j) for i in range(4, n) for j in range(i + 1, n)]
    from pysat.solvers import Solver
    with Solver(name="cadical195", bootstrap_with=lex) as s:
        for trial in range(40):
            red = {t for t in triples if rng.random() < 0.3}
            if trial % 2 == 0:  # descend to a colouring below all its transposition images
                while True:
                    x = vec(red, n)
                    s_bad = next((p for p in perms if vec(red, n, p) < x), None)
                    if s_bad is None:
                        break
                    red = {t for t in triples if tuple(sorted(s_bad[v] for v in t)) in red}
            want = all(vec(red, n) <= vec(red, n, p) for p in perms)
            lits = [var[t] if t in red else -var[t] for t in triples]
            assert s.solve(assumptions=lits) is want
            if trial % 2 == 0:
                assert want


def rup_check(clauses: dict, proof: str) -> bool:
    """A tiny LRAT (RUP-only) check of a short proof against the given clause dict."""
    for line in proof.splitlines():
        t = [int(x) for x in line.split()]
        cid, z = t[0], t.index(0, 1)
        lemma, hints = t[1:z], t[z + 1:-1]
        val = {-l for l in lemma}
        done = False
        for h in hints:
            c = clauses[h]
            if any(l in val for l in c):
                return False
            free = [l for l in c if -l not in val]
            if not free:
                done = True
                break
            if len(free) > 1:
                return False
            val.add(free[0])
        if not done:
            return False
        clauses[cid] = lemma
        if not lemma:
            return True
    return False


def test_unit_propagation_proofs() -> None:
    """The LRAT refutations written for propagation-refuted cubes are valid RUP proofs of
    the cube CNF (the run also checks every one with lrat_check.c)."""
    triples, var, nv, base, units, z = cc.formula()
    up = cc.UnitProp(base)
    kids, triv = cc.children([], var, up, units)
    assert len(kids) == 6 and len(triv) == 58
    for child, chain in triv[:20]:
        cube = cc.cube_of(var, child)
        lines = list(cc.cube_cnf_lines(nv, base, units, z, cube))
        clauses = {i + 1: [int(x) for x in ln.split()[:-1]] for i, ln in enumerate(lines[1:])}
        assert rup_check(clauses, cc.up_lrat(len(base), units, cube, chain))
    for child in kids:  # survivors are not refuted by a wrong chain
        lines = list(cc.cube_cnf_lines(nv, base, units, z, cc.cube_of(var, child)))
        assert all(len(ln.split()) >= 3 for ln in lines[1:])  # no unit clauses


@pytest.mark.skipif(not cc.MANIFEST.exists(), reason="no manifest")
def test_manifest_covers_every_cube() -> None:
    assert cc.check_manifest(str(cc.MANIFEST)) == 0


@pytest.fixture(scope="module")
def checker(tmp_path_factory):
    import shutil
    import subprocess
    if shutil.which("gcc") is None:
        pytest.skip("gcc not available")
    exe = tmp_path_factory.mktemp("chk") / "lrat_check"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "lrat_check.c")], check=True)
    return str(exe)


def test_lemma_r_k4minus_k4_le_8(checker, tmp_path) -> None:
    """The fact behind fixing {0,1,2,3} all blue, with an LRAT proof checked by lrat_check."""
    assert cc.lemma(checker, str(tmp_path)) == 0


def test_one_cube_end_to_end(checker, tmp_path) -> None:
    """A recorded cube (path 30-1-1, refuted) is solved again, its proof checked by
    lrat_check, and the CaDiCaL proof is reproducible (same SHA-256 twice)."""
    triples, var, nv, base, units, z = cc.formula()
    (tmp_path / "tmp").mkdir()
    path = [30, 1, 1]
    job = (path, cc.cube_of(var, path), 300_000, 600, checker, str(tmp_path),
           (nv, base, units, z))
    r1, r2 = cc.run_cube(job), cc.run_cube(job)
    assert r1["result"] == "UNSAT" and r1["lrat_check"] is True
    assert r1["proof_sha256"] == r2["proof_sha256"]
    if cc.MANIFEST.exists():
        data = json.loads(cc.MANIFEST.read_text())
        row = next(x for x in data["refuted"] if x[0] == "30-1-1")
        assert row[4] == r1["proof_sha256"]
