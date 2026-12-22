"""Tests for problems/tetrahedral_spherical_designs_46_50: the certificates pass verify.py, the controls behave."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.tetrahedral_spherical_designs_46_50 import search, verify  # noqa: F401

HERE = Path(__file__).parent
EXPECTED = {("T", 46): 1104, ("T", 48): 1200, ("T", 49): 1248, ("T", 50): 1296}


def test_certificates_present() -> None:
    found = {}
    for p in (HERE / "certificates").glob("*.json"):
        c = json.loads(p.read_text())
        found[(c["group"], c["t"])] = c["N"]
    assert found == EXPECTED


@pytest.mark.parametrize("key", sorted(EXPECTED))
def test_certificate_verifies(key: tuple[str, int]) -> None:
    g, t = key
    assert verify.main([str(HERE / "certificates" / f"{g}{t:02d}.json")]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_square_system_sizes() -> None:
    # N = 12k where 2k is the number of T-invariant products of degree 1..t
    for (g, t), n in EXPECTED.items():
        assert 2 * (n // 12) == len(verify.exponents(g, t))
