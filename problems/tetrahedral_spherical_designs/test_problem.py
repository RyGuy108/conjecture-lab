"""Tests for problems/tetrahedral_spherical_designs: the certificates pass verify.py, the controls behave."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.tetrahedral_spherical_designs import search, verify

HERE = Path(__file__).parent
EXPECTED = {8: 36, 10: 60, 12: 84, 14: 108, 16: 144, 17: 156, 18: 180}


def test_certificates_present() -> None:
    found = {
        json.loads(p.read_text())["t"]: json.loads(p.read_text())["N"]
        for p in (HERE / "certificates").glob("*.json")
    }
    assert found == EXPECTED


@pytest.mark.parametrize("t", sorted(EXPECTED))
def test_certificate_verifies(t: int) -> None:
    assert verify.main([str(HERE / "certificates" / f"T{t:02d}.json")]) == 0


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


def test_equation_count_matches_orbits() -> None:
    # 2k equations for k orbits: N = 12k = 6 * (number of invariant products)
    for t, n in EXPECTED.items():
        assert 6 * len(search.exps(t)) == n
        assert len(verify.exponents(t)) == len(search.exps(t))


def test_sphere_means_agree() -> None:
    # search.py and verify.py compute the sphere averages by separate code
    for t in (8, 12):
        mus = search.means(t)
        ref = [
            verify.sphere_mean(verify.product_poly(0, b, c, e))
            for b, c, e in verify.exponents(t)
        ]
        assert sorted(mus) == sorted(ref)
