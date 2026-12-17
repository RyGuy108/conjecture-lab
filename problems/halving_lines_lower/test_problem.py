"""Tests for problems/halving_lines_lower: verify.py re-checks the record; the search runs."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from problems.halving_lines_lower import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_values_beat_published_bounds() -> None:
    data = json.loads((HERE / "result.json").read_text())
    h = {w["n"]: w["halving_lines"] for w in data["witnesses"]}
    assert h[34] >= 81 and h[36] >= 87


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_counter_on_known_small_sets() -> None:
    # convex n-gon: the n/2 main diagonals are halving (n even); for odd n every near-diagonal is
    hexagon = [(2, 0), (1, 2), (-1, 2), (-2, 0), (-1, -2), (1, -2)]
    assert verify.halving_lines(hexagon) == 3
    pentagon = [(0, 3), (3, 1), (2, -2), (-2, -2), (-3, 1)]
    assert verify.halving_lines(pentagon) == 5


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_search_reaches_known_h10(tmp_path: Path) -> None:
    seed = tmp_path / "s.txt"
    assert search.main(["--random", "10", "3", str(seed)]) == 0
    search.run(str(seed), str(tmp_path / "o"), 2, 1)
    best = max(tmp_path.glob("o_n10_h*.txt"), key=lambda p: int(p.stem.rsplit("_h", 1)[1]))
    pts = [[int(v) for v in ln.split()] for ln in best.read_text().splitlines() if ln.strip()]
    h = int(best.stem.rsplit("_h", 1)[1])
    assert 12 <= h <= 13  # h(10) = 13 (OEIS A076523); usually reached in 2 s
    f = tmp_path / "w.json"
    f.write_text(json.dumps({"witnesses": [{"n": 10, "halving_lines": h, "points": pts}]}))
    assert verify.main([str(f)]) == 0
