"""Tests for problems/hex_strip_locating: the explicit sets, the search automaton, and verify.py."""

from __future__ import annotations

import json
from fractions import Fraction
from itertools import product
from pathlib import Path

import pytest

from problems.hex_strip_locating import (
    search,
    second_checker,
    verify,
    verify_all_k,
)

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_record_is_what_search_writes() -> None:
    cases = json.loads((HERE / "result.json").read_text())["cases"]
    assert [c["k"] for c in cases] == list(search.RECORDED_K)
    for c in cases:
        assert c["rows"] == search.rows(c["k"])
        assert Fraction(*c["density"]) == search.conjectured(c["k"])


def labels_and_defects(k: int, rows: list[str]) -> dict[tuple[int, int], int | None]:
    """Defects of every vertex, from the edge labels of PROOF.md, section 3."""
    length = len(rows[0])

    def inside(v: tuple[int, int]) -> bool:
        return rows[v[0]][v[1] % length] == "O"

    def count(v: tuple[int, int]) -> int:
        return sum(inside(w) for w in verify.neighbours(k, *v))

    def label(v: tuple[int, int], w: tuple[int, int]) -> int:
        if inside(v):
            return 0 if inside(w) else (2 if count(w) == 1 else 3)
        return 1 if not inside(w) else (4 if count(v) == 1 else 5)

    return {
        (i, x): verify.defects(
            tuple(label((i, x), w) for w in verify.neighbours(k, i, x))
        )
        for i in range(k)
        for x in range(length)
    }


@pytest.mark.parametrize("k", [k for k in range(1, 61) if k % 3])
def test_construction(k: int) -> None:
    """Theorem B and the places of the defects in Lemma 10."""
    rows = search.rows(k)
    s = search.half_period(k)
    assert len(rows[0]) == 2 * s
    assert verify.density_of(k, rows) == search.conjectured(k)
    found = {v: d for v, d in labels_and_defects(k, rows).items() if d}
    if k % 3 == 2:
        assert found == {(0, 0): 2, (k - 1, s): 2}
    else:  # verify.py's column is the column of PROOF.md plus 1
        assert found == {
            (0, 0): 1,
            (0, 2): 1,
            (k - 1, s): 1,
            (k - 1, (s + 2) % (2 * s)): 1,
        }


@pytest.mark.parametrize("k", [k for k in range(1, 41) if k % 3])
def test_lemma_8(k: int) -> None:
    """Around every vertex, S agrees with O or O' or a translate of one of them by 2s."""
    s = search.half_period(k)
    first, e = (1, 1) if k % 3 == 1 else (0, -1)
    strip = range(first, first + k)

    def in_s(v: tuple[int, int]) -> bool:
        j, x = v
        t = min(x % (2 * s), -x % (2 * s))
        return search.perfect(j, t) if t <= j else search.perfect(j + e, t + e)

    def step(v: tuple[int, int]) -> list[tuple[int, int]]:  # in the whole grid
        j, x = v
        return [(j, x - 1), (j, x + 1), (j + 1 if (j + x) % 2 else j - 1, x)]

    models = [(d, m) for d in (0, e) for m in (0, 2 * s)]
    for v in ((j, x) for j in strip for x in range(2 * s)):
        near = set(step(v))
        if in_s(v):
            near |= {w for u in near for w in step(u)}
        near = {w for w in near if w[0] in strip}
        assert any(
            all(in_s((j, x)) == search.perfect(j + d, x - m + d) for j, x in near)
            for d, m in models
        ), (k, v)


@pytest.mark.parametrize(("k", "length"), [(1, 10), (2, 6), (3, 4)])
def test_automaton_against_all_periodic_sets(k: int, length: int) -> None:
    """The label rules accept exactly the locating-dominating sets, and the defect identity holds."""
    accepted = 0
    for bits in product(".O", repeat=k * length):
        rows = ["".join(bits[i * length : (i + 1) * length]) for i in range(k)]
        try:
            density = verify.density_of(k, rows)
        except verify.Reject:
            density = None
        defects = labels_and_defects(k, rows).values()
        assert (None in defects) == (density is None)
        if density is not None:
            accepted += 1
            assert sum(defects) == 2 * k * length * (3 * density - 1)
    assert accepted > 0


def test_lower_bound_is_not_confirmed_above_the_optimum() -> None:
    for k in (1, 2, 4):
        rate = 2 * k * (3 * search.conjectured(k) - 1)
        assert verify.lower_bound_holds(k, rate) is not None
        assert verify.lower_bound_holds(k, rate * Fraction(101, 100)) is None


def test_no_defects_needed_for_three_rows() -> None:
    """For k = 3 the density 1/3 is attained, so no positive rate can be confirmed."""
    assert verify.lower_bound_holds(3, Fraction(1, 6)) is None


def test_long_run_without_defects() -> None:
    """RESULT.md, dead ends: 15 columns without defects for k = 10, where s = 14."""
    run = json.loads((HERE / "data" / "run15_k10.json").read_text())
    k, rows = run["k"], run["rows"]
    verify.density_of(k, rows)  # raises Reject if the set is not locating-dominating
    defects = labels_and_defects(k, rows)
    free = range(run["first_free"], run["first_free"] + run["columns"])
    assert not any(defects[i, x] for i in range(k) for x in free)
    assert run["columns"] == 15 > search.half_period(k) == 14


def test_weaker_count_is_too_weak() -> None:
    """RESULT.md, dead ends: for k = 4, 2 defects at elements of the set in 10 columns, below 2/s."""
    rows = [".O" * 5, "." * 10, "O." * 5, "O..O." * 2]
    verify.density_of(4, rows)
    defects = labels_and_defects(4, rows)
    inside = sum(d for (i, x), d in defects.items() if rows[i][x] == "O")
    assert Fraction(inside, 10) == Fraction(1, 5) < Fraction(2, search.half_period(4))


def test_recorded_runs_agree() -> None:
    runs = json.loads((HERE / "data" / "lower_runs.json").read_text())
    ks = [k for k in range(7, runs["both_programs_up_to"] + 1) if k % 3]
    for name in ("lower_a", "lower_b"):
        assert [
            r["k"] for r in runs[name] if 7 <= r["k"] <= runs["both_programs_up_to"]
        ] == ks
        assert all(
            r["s"] == search.half_period(r["k"]) and r["finished"] for r in runs[name]
        )
    least = {r["k"]: r["least_value"] for r in runs["lower_a"]}
    assert all(
        least[r["k"]] == r["least_value"] for r in runs["lower_b"] if r["k"] in least
    )


# The lower bound for all k (PROOF.md, section 5) --------------------------------------------


def test_certificate() -> None:
    assert verify_all_k.main([]) == 0


def test_second_checker() -> None:
    """Lemma 12 by the other program, and Lemma 13 without the certificate."""
    assert second_checker.main(["--exact", "14"]) == 0
    automata = json.loads((HERE / "certificate.json").read_text())["automata"]
    refused = 0
    for name in ("one_output_raised", "one_transition_changed", "all_outputs_two"):
        path = HERE / "controls" / "verify_all_k" / "bad" / f"{name}.json"
        bad = json.loads(path.read_text())["automata"]
        assert bad != automata
        refused += min(second_checker.lemma_12(bad).values()) < 0
    assert refused == 3


def test_the_scripts_have_the_same_label_rules() -> None:
    for size, table in ((2, second_checker.TWO), (3, second_checker.THREE)):
        for seen in product(range(6), repeat=size):
            assert verify.defects(seen) == verify_all_k.defects(seen) == table.get(seen)


def trapezoid_size(k: int) -> int:
    return k + 1 if k % 3 == 2 else k + 2


def cheap_words(k: int, size: int) -> bool:
    """Whether some labelling of the trapezoid with `size` A's in row 0 has at most one defect,
    found by listing all words below each row, without the certificate."""
    words = {(None,) * (size + 1): 0}  # upper edges of the first row do not exist
    for i in range(k):
        tops, new = size - i, {}
        for upper, before in words.items():
            row = {(label, ()): before for label in range(6)}
            for place in range(2 * tops + 1):
                grown = {}
                for (left, lower), cost in row.items():
                    if place % 2 == 0:
                        up = upper[place // 2]
                        options = (
                            verify.TWO[left]
                            if up is None
                            else verify.THREE[left, verify.FLIP[up]]
                        )
                        choices = [
                            (lower, c if 0 < place < 2 * tops else 0, b)
                            for c, b in options
                        ]
                    elif i == k - 1:
                        choices = [(lower, c, b) for c, b in verify.TWO[left]]
                    else:
                        choices = [
                            ((*lower, d), c, b)
                            for d in range(6)
                            for c, b in verify.THREE[left, d]
                        ]
                    for word, c, right in choices:
                        if cost + c <= 1 and grown.get((right, word), 2) > cost + c:
                            grown[right, word] = cost + c
                row = grown
            for (_, lower), cost in row.items():
                new[lower] = min(cost, new.get(lower, 2))
        words = new
    return bool(words)


@pytest.mark.parametrize("k", [1, 2, 4, 5, 7, 8])
def test_trapezoid_lemma_without_the_certificate(k: int) -> None:
    size = trapezoid_size(k)
    assert not cheap_words(k, size)
    assert cheap_words(
        k, size - 1
    )  # a narrower trapezoid can have fewer than 2 defects


@pytest.mark.parametrize("k", [k for k in range(1, 30) if k % 3])
def test_trapezoids_in_the_explicit_sets(k: int) -> None:
    """Every T(a) has at least 2 defects, and T(a), T'(a) cover each vertex s times (Lemma 11)."""
    s, size = search.half_period(k), trapezoid_size(k)
    period = 2 * s
    defects = labels_and_defects(k, search.rows(k))
    covered = dict.fromkeys(defects, 0)
    for a in range(1, period, 2):
        sites = [(i, x) for i in range(k) for x in range(a + i, a + 2 * size - 1 - i)]
        assert sum(defects[i, x % period] for i, x in sites) >= 2
        for i, x in sites:
            covered[i, x % period] += 1
            covered[k - 1 - i, (x - k) % period] += 1
    assert set(covered.values()) == {s}


@pytest.mark.parametrize("k", [3, 6, 9, 12])
def test_multiples_of_three(k: int) -> None:
    """The set of density 1/3 at the end of PROOF.md, section 5."""
    rows = [
        "." * 6 if i % 3 == 1 else (".O" if (i % 3 == 0) == (i % 2 == 0) else "O.") * 3
        for i in range(k)
    ]
    assert verify.density_of(k, rows) == Fraction(1, 3)


def test_check_lemmas_from_the_definitions() -> None:
    """PROOF.md: the lemmas on small cases from the definitions, and 9 wrong versions that must be noticed."""
    from problems.hex_strip_locating import check_lemmas

    assert check_lemmas.main([]) == 0
    assert check_lemmas.main(["--self-test"]) == 0
