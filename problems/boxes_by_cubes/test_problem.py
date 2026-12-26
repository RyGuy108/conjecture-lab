"""Tests for problems/boxes_by_cubes."""

from __future__ import annotations

import itertools
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from problems.boxes_by_cubes import search, verify, verify_strips

HERE = Path(__file__).parent
needs_gxx = pytest.mark.skipif(shutil.which("g++") is None, reason="needs g++")


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls/verify/good").glob("*")), ids=lambda p: p.stem)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls/verify/bad").glob("*")), ids=lambda p: p.stem)
def test_bad_controls(path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert verify.main([str(path)]) == 1
    assert "CLAIM" not in capsys.readouterr().out


def test_the_record_names_all_80_cross_sections() -> None:
    """verify_strips.py proves the lists that the record names, however few; the claim `strips` is for these 80."""
    listed = [(s["h"], s["y"]) for s in json.loads((HERE / "result.json").read_text())["strips"]]
    assert len(listed) == len(set(listed)) == 80
    assert {(7, y) for y in range(7, 37)} <= set(listed)


def test_check_lemmas() -> None:
    subprocess.run([sys.executable, HERE / "check_lemmas.py"], check=True)


def test_search_finds_a_recorded_strip() -> None:
    assert search.strip(7, 13) == {"h": 7, "y": 13, "states": 73, "generators": [30, 42], "ci": True}


@needs_gxx
@pytest.mark.parametrize("path", sorted((HERE / "controls/verify_strips/good").glob("*")), ids=lambda p: p.stem)
def test_strips_good_controls(path: Path) -> None:
    assert verify_strips.main([str(path)]) == 0


@needs_gxx
@pytest.mark.parametrize("path", sorted((HERE / "controls/verify_strips/bad").glob("*")), ids=lambda p: p.stem)
def test_strips_bad_controls(path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert verify_strips.main([str(path)]) == 1
    assert "CLAIM" not in capsys.readouterr().out


@needs_gxx
def test_symmetry_does_not_change_the_lists(tmp_path: Path) -> None:
    """strip_check.cpp with and without the symmetries of the cross-section, on every list with at most 40,000 states."""
    program = tmp_path / "strip_check"
    subprocess.run(["g++", "-O2", "-std=c++20", "-o", program, HERE / "strip_check.cpp"], check=True)
    for s in json.loads((HERE / "result.json").read_text())["strips"]:
        if s["states"] <= 40_000:
            run = subprocess.run([program, "--plain", *map(str, [s["h"], s["y"], *s["generators"]])], capture_output=True, text=True, check=True)
            nodes = int(run.stdout.split()[3])
            assert s["states"] <= nodes <= (8 if s["h"] == s["y"] else 4) * s["states"]


def test_boxes_with_smallest_side_37() -> None:
    """RESULT.md, Dead ends: ten boxes are not built with the recorded pinwheels, nine with one more."""
    recorded = [p for p in json.loads((HERE / "result.json").read_text())["pinwheels"] if max(p[:3]) <= 73]

    def missing(pinwheels: list[list[int]]) -> set[tuple[int, int, int]]:
        built = verify.build(73, 73, pinwheels)
        sides = itertools.combinations_with_replacement(range(37, 74), 2)
        return {(37, y, z) for y, z in sides if not built.has(37, y, z)}

    nine = {(37, y, z) for y, z in [(37, 39), (37, 41), (38, 39), (38, 43), (39, 40), (39, 41), (39, 43), (41, 43), (43, 47)]}
    assert missing(recorded) == nine | {(37, 37, 48)}
    assert missing([*recorded, [34, 37, 37, 7, 26, 11, 26]]) == nine
