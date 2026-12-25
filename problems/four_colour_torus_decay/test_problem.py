"""Tests for problems/four_colour_torus_decay: the counts, the record, and small checks of steps in PROOF.md."""

from __future__ import annotations

import itertools
import json
from fractions import Fraction
from pathlib import Path

import pytest

from problems.four_colour_torus_decay import check_lemmas, search, verify

HERE = Path(__file__).parent


def brute_torus(n: int, m: int) -> int:
    """Proper 4-colourings of Z_n x Z_m by backtracking over the sites."""
    sites = list(itertools.product(range(n), range(m)))
    near = {(i, j): {((i + 1) % n, j), ((i - 1) % n, j), (i, (j + 1) % m), (i, (j - 1) % m)} for i, j in sites}
    colour: dict[tuple[int, int], int] = {}

    def count(k: int) -> int:
        if k == len(sites):
            return 1
        used = {colour[x] for x in near[sites[k]] if x in colour}
        total = 0
        for c in range(4):
            if c not in used:
                colour[sites[k]] = c
                total += count(k + 1)
                del colour[sites[k]]
        return total

    return count(0)


def test_verify_accepts_recorded_result(capsys: pytest.CaptureFixture[str]) -> None:
    assert verify.main([]) == 0
    lines = [x for x in capsys.readouterr().out.splitlines() if x.startswith("CLAIM: ")]
    assert "CLAIM: sup over W >= 2 of |lambda_2(T_W)|/lambda_1(T_W) <= 24/25" in lines
    assert len(lines) == 6


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")), ids=lambda p: p.stem)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")), ids=lambda p: p.stem)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_counts_against_backtracking() -> None:
    for n, w in ((2, 2), (2, 3), (4, 2), (4, 3), (2, 4), (2, 5)):
        assert verify.traces(w, True, (n,))[n] == brute_torus(n, w)
    assert verify.traces(3, True, (4,))[4] == 16488


def test_torus_counts_are_symmetric() -> None:
    assert verify.traces(4, True, (6,))[6] == verify.traces(6, True, (4,))[4]


def test_strip_counts_both_ways() -> None:
    """Colourings of C_8 x P_h: from crosscheck.c (rows C_8) and as a trace along C_8."""
    counts = search.read_counts(HERE / "crosscheck_output.txt")
    for h in (2, 3, 4, 5):
        assert verify.traces(h, False, (8,))[8] == counts["N8", str(h)]


def test_record_is_built_from_the_cross_check() -> None:
    assert search.build(search.read_counts(HERE / "crosscheck_output.txt")) == json.loads(
        (HERE / "result.json").read_text()
    )


def test_squaring_lemma_is_sharp() -> None:
    """Lemma 2, with equality for two weights."""
    for k in range(1, 10):
        w = [Fraction(k, 20), Fraction(20 - k, 20)]
        u = 1 - sum(x**2 for x in w)
        assert 1 - sum(x**4 for x in w) / sum(x**2 for x in w) ** 2 == verify.f(u)


def test_even_cycles_are_two_choosable() -> None:
    """The step in PROOF.md 5.2, for the cycles of length 4 and 6 with lists of size 2 from 4 colours."""
    pairs = list(itertools.combinations(range(4), 2))
    for length in (4, 6):
        for lists in itertools.product(pairs, repeat=length):
            assert any(
                all(c[i] != c[i - 1] for i in range(length)) for c in itertools.product(*lists)
            ), lists


def test_reflected_strips_give_the_transpose() -> None:
    """PROOF.md 5.3 on the 4 x 4 torus with four 3 x 3 cells (N' = 2) and arbitrary integer cell weights: the
    reflected strip has the transposed matrix, and the row and column readings of the torus agree."""
    rows = verify.words(4, True)
    index = {s: i for i, s in enumerate(rows)}
    near = {s: [t for t in rows if all(a != b for a, b in zip(s, t, strict=True))] for s in rows}

    def weight(cell: tuple[tuple[int, ...], ...]) -> int:
        value = 7
        for x in itertools.chain(*cell):
            value = (value * 31 + x + 1) % 101
        return 1 + value

    def strip(columns: bool, reflected: bool) -> list[list[int]]:
        matrix = [[0] * len(rows) for _ in rows]
        for a in rows:
            for b in near[a]:
                for c in near[b]:
                    product = 1
                    for j in range(2):
                        part = [(s[2 * j], s[2 * j + 1], s[(2 * j + 2) % 4]) for s in (a, b, c)]
                        if reflected:
                            part.reverse()  # reflect along the reading direction
                        if j == 1:
                            part = [x[::-1] for x in part]  # reflect across it
                        cell = tuple(zip(*part, strict=True)) if columns else tuple(part)
                        product *= weight(cell)
                    matrix[index[a]][index[c]] += product
        return matrix

    size = range(len(rows))
    traces = []
    for columns in (False, True):
        plain, mirror = strip(columns, False), strip(columns, True)
        assert all(mirror[i][j] == plain[j][i] for i in size for j in size)
        traces.append(sum(plain[i][j] ** 2 for i in size for j in size))
    assert traces[0] == traces[1]


def test_lemmas_against_the_definitions(capsys: pytest.CaptureFixture[str]) -> None:
    """check_lemmas.py: both sides of the formulas of PROOF.md and PROOF_POTTS.md, computed from the definitions."""
    assert check_lemmas.main([]) == 0
    assert "0 failures" in capsys.readouterr().out


def test_lemma_check_notices_every_changed_formula() -> None:
    assert set(check_lemmas.CONTROLS) == set(check_lemmas.PRINTED)
    assert check_lemmas.undetected() == []
