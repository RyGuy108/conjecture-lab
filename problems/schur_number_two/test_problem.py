"""Tests for problems/schur_number_two: the SAT search and the brute-force check agree."""

from __future__ import annotations

import itertools
import json
from pathlib import Path

import pytest

from problems.schur_number_two import search, verify

# Schur numbers S(1..3) from OEIS A045652 (largest-n convention).
KNOWN = {1: 1, 2: 4, 3: 13}


@pytest.mark.parametrize(("colors", "expected"), KNOWN.items())
def test_search_reproduces_known_schur_numbers(colors: int, expected: int) -> None:
    n, witness = search.schur_number(colors)
    assert n == expected
    assert len(witness) == expected
    assert verify.is_schur_free(witness)


@pytest.mark.parametrize("n", range(1, 8))
def test_search_matches_brute_force(n: int) -> None:
    brute = any(verify.is_schur_free(c) for c in itertools.product(range(2), repeat=n))
    assert (search.find_coloring(n, 2) is not None) == brute


def test_recorded_witness_is_what_search_finds() -> None:
    n, witness = search.schur_number(2)
    assert json.loads(verify.WITNESS.read_text()) == {"colors": 2, "n": n, "coloring": witness}


def test_is_schur_free_catches_monochromatic_triples() -> None:
    assert not verify.is_schur_free([0, 0])  # 1 + 1 = 2
    assert not verify.is_schur_free([0, 1, 0, 0])  # 1 + 3 = 4
    assert verify.is_schur_free([0, 1, 1, 0])


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_verify_takes_a_record_path(tmp_path: Path) -> None:
    other = tmp_path / "swapped.json"
    other.write_text(json.dumps({"colors": 2, "n": 4, "coloring": [1, 0, 0, 1]}))
    assert verify.main([str(other)]) == 0


@pytest.mark.parametrize(
    "record",
    [
        {"colors": 2, "n": 4, "coloring": [0, 0, 1, 1]},  # 1 + 1 = 2 in color 0
        {"colors": 2, "n": 3, "coloring": [0, 1, 1]},  # wrong claim
        {"colors": 2, "n": 4, "coloring": [0, 1, 2, 0]},  # not a 2-coloring
    ],
)
def test_verify_rejects_bad_records(
    record: dict, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bad = tmp_path / "witness.json"
    bad.write_text(json.dumps(record))
    monkeypatch.setattr(verify, "WITNESS", bad)
    assert verify.main([]) == 1
    assert verify.main([str(bad)]) == 1
