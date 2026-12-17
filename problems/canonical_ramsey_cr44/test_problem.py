"""Tests for problems/canonical_ramsey_cr44: search rebuilds result.json and verify.py re-checks it."""

from __future__ import annotations

import itertools
import json
import random
from pathlib import Path

import pytest

from problems.canonical_ramsey_cr44 import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_sizes() -> None:
    data = json.loads((HERE / "result.json").read_text())
    assert [c["n"] for c in data["colourings"]] == [6, 36]


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_rebuilds_result(tmp_path: Path) -> None:
    out = tmp_path / "built.json"
    assert search.main(["--out", str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())


def test_star_test_matches_definition_on_random_k4s() -> None:
    rng = random.Random(4)
    for _ in range(3000):
        k = rng.randint(1, 6)
        c = [[0] * 4 for _ in range(4)]
        for a, b in itertools.combinations(range(4), 2):
            c[a][b] = c[b][a] = rng.randint(1, k)
        q = (0, 1, 2, 3)
        by_definition = verify.rainbow(c, q) or verify.orderable(c, q)
        assert bool(search.bad_4sets(c)) == by_definition


def test_one_vertex_extension_of_blowup_is_unsat() -> None:
    g = search.gk6()
    assert search.extend_sat(search.blowup(g, [g] * 6), 1) is None


def test_extension_sat_output_is_valid() -> None:
    g = search.gk6()
    b = search.blowup(g, [g] * 6)
    keep = list(range(1, 36))
    r = search.extend_sat([[b[i][j] for j in keep] for i in keep], 1)
    assert r is not None and len(r) == 36 and not search.bad_4sets(r)
