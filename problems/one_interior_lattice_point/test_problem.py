"""Tests for problems/one_interior_lattice_point."""

from __future__ import annotations

import json
from pathlib import Path

import mpmath as mp
import pytest

from problems.one_interior_lattice_point import check_lemmas, search, verify

HERE = Path(__file__).parent


def controls(kind: str) -> list[Path]:
    return sorted((HERE / "controls" / "verify" / kind).glob("*.json"))


def test_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", controls("good"), ids=lambda p: p.stem)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", controls("bad"), ids=lambda p: p.stem)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_writes_the_record(tmp_path: Path) -> None:
    out = tmp_path / "result.json"
    assert search.main([str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())


def test_the_normals_are_enclosed_on_every_strip() -> None:
    """Against cos and sin with 40 digits, at 41 angles of each strip and at 30 degrees, where sin(v + 240 degrees) has its least value."""
    with mp.workdps(40):
        end, scale = mp.mpf(verify.T_END[0]) / verify.T_END[1], 2 * mp.mpf(verify.W) ** 2
        for parts in (verify.STRIPS, 4 * verify.STRIPS):
            for m in range(parts):
                angles = [2 * mp.atan(end * (m + mp.mpf(k) / 40) / parts) for k in range(41)]
                angles += [mp.pi / 6] if angles[0] <= mp.pi / 6 <= angles[-1] else []
                for i, (cosine, sine) in enumerate(verify.normals(m, parts)):
                    for v in angles:
                        assert cosine[0] <= mp.cos(v + 2 * mp.pi * i / 3) * scale <= cosine[1]
                        assert sine[0] <= mp.sin(v + 2 * mp.pi * i / 3) * scale <= sine[1]


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0
