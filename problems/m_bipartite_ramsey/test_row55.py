"""Tests for verify_row55.py: the record, every control, and the soundness of its CNF on small cases."""

from __future__ import annotations

import hashlib
import json
import random
from itertools import permutations
from pathlib import Path

import pytest
from pysat.solvers import Cadical153

from problems.m_bipartite_ramsey import search_row55, verify_row55

CONTROLS = Path(__file__).parent.joinpath("controls", "verify_row55")


def test_record_accepted():
    assert verify_row55.main([]) == 0


@pytest.mark.parametrize("path", sorted(CONTROLS.joinpath("good").iterdir()), ids=lambda p: p.name)
def test_good_controls_accepted(path):
    assert verify_row55.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted(CONTROLS.joinpath("bad").iterdir()), ids=lambda p: p.name)
def test_bad_controls_rejected(path):
    assert verify_row55.main([str(path)]) == 1


def clauses(m, n, t):
    text = verify_row55.dimacs(m, n, t)[2].decode().splitlines()[1:]
    return [[int(z) for z in line.split()[:-1]] for line in text]


@pytest.mark.parametrize(("m", "n", "t"), [(10, 21, 5), (11, 20, 5), (13, 17, 5), (4, 15, 3), (5, 6, 4)])
def test_two_builders_agree(m, n, t):
    top, cl = search_row55.build(m, n, t)
    text = f"p cnf {top} {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl)
    assert text.encode() == verify_row55.dimacs(m, n, t)[2]


@pytest.mark.parametrize(
    ("m", "n", "t", "good"),
    [(4, 14, 3, True), (4, 15, 3, False), (6, 11, 3, True), (5, 12, 3, False), (8, 8, 3, True), (7, 9, 3, False),
     (5, 25, 4, True), (5, 26, 4, False), (8, 15, 4, True), (8, 16, 4, False)],
)
def test_published_values(m, n, t, good):
    """BR_m(K22, K33) = 15, 12, 12, 9, 9 (m = 4..8); BR_5 = 26, BR_8 = 16 for (K22, K44)."""
    with Cadical153(bootstrap_with=clauses(m, n, t)) as solver:
        assert solver.solve() is good


def is_good(rows, t):
    w = {"id": "w", "m": len(rows), "n": len(rows[0]), "s": 2, "t": t, "red": ["".join(map(str, r)) for r in rows]}
    return verify_row55.check_witness(w) is None


def representative(rows):
    """The matrix M of the docstring, by trying every row order that starts with a row of largest degree."""
    d = max(map(sum, rows))
    best = None
    for p in permutations(rows):
        if sum(p[0]) == d:
            cand = [list(r) for r in zip(*sorted(zip(*p), reverse=True))]
            best = cand if best is None or cand > best else best
    return best


@pytest.mark.parametrize(("m", "n", "t"), [(3, 5, 3), (4, 6, 3), (5, 5, 3), (5, 7, 4), (6, 6, 4)])
def test_every_good_colouring_has_a_representative_that_satisfies_the_cnf(m, n, t):
    rng = random.Random(m * 100 + n)
    cl = clauses(m, n, t)
    seen = 0
    with Cadical153(bootstrap_with=cl) as solver:
        for _ in range(400):
            density = rng.choice((25, 40, 55))
            rows = [[int(rng.randrange(100) < density) for _ in range(n)] for _ in range(m)]
            if not is_good(rows, t):
                continue
            seen += 1
            rep = representative(rows)
            units = [(a * n + b + 1) * (1 if rep[a][b] else -1) for a in range(m) for b in range(n)]
            assert solver.solve(assumptions=units)
    assert seen >= 5


def test_a_wrong_hash_is_not_repaired(tmp_path):
    data = json.loads(verify_row55.RECORDED.read_text())
    data["unsat"][2]["cnf_sha256"] = hashlib.sha256(b"").hexdigest()
    path = tmp_path.joinpath("x.json")
    path.write_text(json.dumps(data))
    assert verify_row55.main([str(path)]) == 1
