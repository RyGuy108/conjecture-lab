"""Tests for problems/representation_number_cube5: the encoding reproduces published counts and verify.py can fail."""

from __future__ import annotations

import json
from itertools import combinations, pairwise
from pathlib import Path

import pytest

from problems.representation_number_cube5 import gen_cnf, search, verify

HERE = Path(__file__).parent
CONTROLS = HERE / "controls" / "verify"


@pytest.mark.parametrize("path", sorted((CONTROLS / "good").glob("*.json")), ids=lambda p: p.name)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((CONTROLS / "bad").glob("*.json")), ids=lambda p: p.name)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def count_models(n: int, k: int) -> int:
    """k-uniform words that begin with 0 and represent Q_n, counted as orders of the occurrences."""
    from pysat.solvers import Solver

    variables, clauses = gen_cnf.cnf(n, k, plain=True)
    orders = variables - (n << (n - 1))  # the last variables belong to the edges
    count = 0
    with Solver(name="minisat22", bootstrap_with=clauses) as solver:
        while solver.solve():
            count += 1
            solver.add_clause([-lit for lit in solver.get_model()[:orders]])
    return count


def test_encoding_reproduces_a_published_count() -> None:
    # Pyatkin and Safarova (2026), Statement 2: 36 words for Q_2 (and 82944 for Q_3; 20 s, run by hand)
    assert count_models(2, 3) == 36


def test_brute_force_agrees_for_q2() -> None:
    def words(rest: tuple[int, ...], prefix: list[int]) -> int:
        if not any(rest):
            return sum(1 for _ in [0] if represents(prefix, 2))
        return sum(
            words(tuple(c - (v == x) for v, c in enumerate(rest)), [*prefix, x]) for x in range(4) if rest[x]
        )

    assert words((1, 2, 2, 2), [0]) == count_models(2, 2)
    assert words((2, 3, 3, 3), [0]) == 36


def represents(word: list[int], n: int) -> bool:
    for x, y in combinations(range(1 << n), 2):
        run = [z for z in word if z in (x, y)]
        if all(a != b for a, b in pairwise(run)) != verify.adjacent(x, y):
            return False
    return True


def test_product_with_edge() -> None:
    word = [0, 2, 1, 0, 3, 1, 2, 3]
    assert represents(word, 2)
    assert represents(search.product_with_edge(word, 2, 2), 3)


def test_recorded_words_by_a_second_test() -> None:
    record = json.loads((HERE / "result.json").read_text())
    for entry in record["words"]:
        if entry["n"] <= 6:
            assert represents(entry["word"], entry["n"])


def test_symmetric_search_finds_the_five_cube() -> None:
    found = search.symmetric_word(5, 4, (-4, 1))
    assert found is not None
    assert represents(found[1], 5)
    assert search.symmetric_word(5, 4, (-4, -1)) is None


def test_check_lemmas_from_the_definitions() -> None:
    """PROOF.md: the lemmas on small cases from the definitions, and 8 wrong statements that must be noticed."""
    from problems.representation_number_cube5 import check_lemmas

    assert check_lemmas.main(["check_lemmas.py"]) == 0
    assert check_lemmas.main(["check_lemmas.py", "--self-test"]) == 0
