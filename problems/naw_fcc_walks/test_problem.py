"""Tests for problems/naw_fcc_walks: both programs agree on small n and verify.py re-checks the record."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from problems.naw_fcc_walks import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_new_terms_recorded() -> None:
    terms = json.loads((HERE / "result.json").read_text())["terms"]
    assert len(terms) == 18


def test_programs_c_and_d_repeat_the_older_terms() -> None:
    """Programs C and D were also run on terms that programs A and B had counted."""
    terms = {t["n"]: t["values"][0] for t in json.loads((HERE / "result.json").read_text())["terms"]}
    c = search.halves_runs()
    assert all(c[n] == terms[n] for n in c if n in terms) and 16 in c
    d = {int(n): int(v) for _, n, v in (line.split() for line in (HERE / "data" / "program_d.txt").read_text().splitlines())}
    assert 16 in d and all(d[n] == terms[n] for n in d)


@pytest.mark.parametrize(
    "path", sorted((HERE / "controls" / "verify" / "good").glob("*.json"))
)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize(
    "path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json"))
)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_programs_agree_small() -> None:
    assert search.main(["--run", "11"]) == 0


def test_python_recount_matches_oeis_start() -> None:
    assert verify.count_walks(6) == verify.OEIS[:7]


def test_matches_ishinabe_1990_table_i() -> None:
    """Ishinabe, Phys. Rev. A 41 (1990) 2919, Table I prints C_N/12 for N = 1..14.

    N = 2 is left out: the table prints 11 (all 132 two-step SAWs), while the
    neighbour-avoiding count is 84 = 12 * 7 (see STATEMENT.md).
    """
    ishinabe = {1: 1, 3: 47, 4: 317, 5: 2109, 6: 13983, 7: 92371, 8: 608761, 9: 4003587,
                10: 26288907, 11: 172383669, 12: 1129095937, 13: 7388225207,
                14: 48304147983}
    terms = {t["n"]: t["values"][0] for t in json.loads((HERE / "result.json").read_text())["terms"]}
    for n, c in ishinabe.items():
        assert terms[n] == 12 * c, n
