"""Tests for problems/symmetric_spherical_designs: the certificates pass verify.py, the controls behave."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.symmetric_spherical_designs import search, verify

HERE = Path(__file__).parent
# (group, t): N
EXPECTED = {
    ("O", 15): 120,
    ("T", 20): 216,
    ("O", 22): 264,
    ("O", 24): 312,
    ("O", 26): 360,
    ("T", 28): 420,
    ("O", 30): 480,
    ("T", 32): 540,
    ("T", 36): 684,
    ("T", 38): 756,
    ("T", 42): 924,
    ("T", 46): 1104,
    ("T", 48): 1200,
    ("T", 49): 1248,
    ("T", 50): 1296,
    ("T", 52): 1404,
    ("T", 53): 1452,
    ("T", 54): 1512,
    ("T", 56): 1620,
    ("T", 57): 1680,
    ("T", 58): 1740,
    ("T", 60): 1860,
    ("O", 40): 840,
    ("O", 44): 1008,
    ("I", 29): 432,
    ("I", 34): 612,
}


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


def test_groups_agree() -> None:
    # search.py lists the rotations as signed permutations; verify.py builds them by closure
    for g in ("T", "O"):
        mats = {
            tuple(tuple(int(v) for v in row) for row in m) for m in search.matrices(g)
        }
        assert mats == set(verify.build_group(g))


def test_equation_count_matches_orbits() -> None:
    for (g, t), n in EXPECTED.items():
        order = search.order(g)
        orbits = (n - search.extra_points(g)) // order
        assert orbits * order + search.extra_points(g) == n
        assert len(search.exps(g, t)) == 2 * orbits
        assert len(verify.exponents(g, t)) == len(search.exps(g, t))


def test_sphere_means_agree() -> None:
    # search.py and verify.py compute the sphere averages by separate code; verify.py's
    # secondary generator h is the negative of search.py's (product of linear forms)
    for g, t in (("O", 15), ("T", 20)):
        gens = [f for _, f in verify.GENERATORS[g]]
        ref = {}
        for e in verify.exponents(g, t):
            q = {(0, 0, 0): 1}
            for r in range(3):
                q = verify.pmul(q, verify.ppow(gens[r], e[r]))
            ref[e] = verify.sphere_mean(q) * (-1) ** e[2]
        assert dict(zip(search.exps(g, t), search.means(g, t))) == ref


def test_harmonic_residual_vanishes_on_a_certificate() -> None:
    # search_harmonic.py's Weyl sums: zero (to rounding) on the proved 20-design, not at t = 21
    from problems.symmetric_spherical_designs import search_harmonic as H

    c = json.loads((HERE / "certificates" / "T20.json").read_text())
    X = [n / 2 ** c["den_log2"] for n in c["uv_num"]]
    import numpy as np

    M = search.matrices("T")
    r20, J = H.residual(np.array(X), 20, M)
    assert float(np.abs(r20).max()) < 1e-9
    assert np.linalg.matrix_rank(J) == len(X)
    r21, _ = H.residual(np.array(X), 21, M)
    assert float(np.abs(r21).max()) > 1e-3
