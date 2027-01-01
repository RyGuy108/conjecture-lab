"""Tests for problems/rado_numbers_dwivedi_tripathi."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.rado_numbers_dwivedi_tripathi import check_lemmas, search, verify

HERE = Path(__file__).parent


def controls(kind: str) -> list[Path]:
    return sorted(HERE.joinpath("controls", "verify", kind).glob("*.json"))


def test_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", controls("good"), ids=lambda p: p.stem)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", controls("bad"), ids=lambda p: p.stem)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_writes_the_record(tmp_path: Path) -> None:
    out = tmp_path.joinpath("result.json")
    assert search.main([str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads(HERE.joinpath("result.json").read_text())
    small = tmp_path.joinpath("small.json")
    assert search.main([str(small), "--small"]) == 0
    assert json.loads(small.read_text()) == json.loads(HERE.joinpath("controls", "verify", "good", "small_boxes.json").read_text())


def test_lower_colouring_cannot_be_extended() -> None:
    """both extensions of the colouring of [1, N-1] to [1, N] have a monochromatic solution (verify's own check)"""
    for k, a, d in [(1, 1, 0), (1, 2, 2), (1, 3, 1), (1, 4, 4), (2, 1, 0), (2, 3, 2), (3, 2, 2)]:
        chi = verify.lower_colouring(k, a, d)
        assert verify.monochromatic(k, a, d, chi) is None
        for last in (0, 1):
            assert verify.monochromatic(k, a, d, chi + [last]) == len(chi)


def test_three_computations_agree() -> None:
    """verify.py's sequential search, check_lemmas.py's propagation search (shifted form) and the SAT solver of
    search.py agree at N and N - 1 on small three-variable cases, and the first and last on four-variable ones"""
    for a in range(1, 5):
        for d in range(0, 5):
            n = (a + 3) * (a + d) + 1
            exists = verify.nu2(a) <= verify.nu2(d)
            assert verify.none_avoids(1, a, d, n)[0] == exists
            assert not verify.none_avoids(1, a, d, n - 1)[0]
            # shifted: [1, n] is [0, n-1] = [0, (a+3)T], T = a + d
            assert (not check_lemmas.colourings(a, a + d, n - 1, 1, seed=a + d)) == exists
            assert check_lemmas.colourings(a, a + d, n - 2, 1, seed=a + d)
            if exists:
                assert search.confirmed(1, a, d, n)
    for bb in range(1, 5):
        for d in range(0, 4):
            n = (bb + 4) * (bb + 1 + d) + 1
            exists = not (bb % 2 == 1 and d % 2 == 1)
            assert verify.none_avoids(2, bb, d, n)[0] == exists
            assert not verify.none_avoids(2, bb, d, n - 1)[0]
            if exists:
                assert search.confirmed(2, bb, d, n)


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0


def test_positive_c_searches_agree() -> None:
    """c > 0, a < m: verify.py's search (x_m anywhere) and check_lemmas.py's propagation search over the listed
    solutions of the original equation agree at N and N - 1, with N from the record"""
    record = json.loads(HERE.joinpath("result.json").read_text())
    values = {(case["a"], case["m"], case["c"]): case["N"] for case in record["positive_c"]["cases"]}
    for a, m, c in [(2, 4, 1), (3, 4, 2), (2, 4, 4), (1, 5, 1), (1, 5, 4), (2, 5, 2), (2, 5, 6)]:
        n = values[(a, m, c)]
        coef = (1,) * (m - 2) + (a,)
        assert verify.none_avoids_any(m - 2, a, c, n)
        assert not verify.none_avoids_any(m - 2, a, c, n - 1)
        assert check_lemmas.avoider(check_lemmas.sols_minus(coef, c, n), n) is None
        assert check_lemmas.avoider(check_lemmas.sols_minus(coef, c, n - 1), n - 1) is not None
    # no such number when c(a+m) is odd: the parity colouring, and a colouring of [1, 30] found by search
    for a, m, c in [(1, 4, 1), (3, 4, 3), (2, 5, 1)]:
        assert not verify.none_avoids_any(m - 2, a, c, 30)
