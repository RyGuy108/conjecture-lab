"""Tests for problems/uniform_spherical_designs_high: cheap checks of the record and of verify.py's building blocks."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from problems.uniform_spherical_designs_high import search, verify  # noqa: F401

HERE = Path(__file__).parent
RECORD = json.loads((HERE / "result.json").read_text())


def test_rows_are_complete_and_within_the_bound() -> None:
    rows = verify.read_rows(RECORD)
    assert [t for t, _, _ in rows] == list(range(101, 125 + 1))
    assert all(2 * n <= (t + 1) ** 2 + 72 for t, _, n in rows)


def test_every_certificate_is_used() -> None:
    used = {r["design"] for r in RECORD["designs"]}
    for extra in HERE.glob("result_*.json"):
        used |= {r["design"] for r in json.loads(extra.read_text())["designs"]}
    assert {p.name for p in (HERE / "certificates").glob("*.json")} <= used


@pytest.mark.parametrize("change", ["drop", "size", "order"])
def test_bad_rows_are_refused(change: str) -> None:
    data = copy.deepcopy(RECORD)
    if change == "drop":
        del data["designs"][7]
    elif change == "size":
        data["designs"][7]["N"] += 10_000
    else:
        data["designs"][7], data["designs"][8] = data["designs"][8], data["designs"][7]
    with pytest.raises(ValueError):
        verify.read_rows(data)


@pytest.mark.parametrize("name", ["T", "O", "I"])
def test_group_and_sphere_means(name: str) -> None:
    group = verify.Group(name)  # raises if a hypothesis on the group or the invariants fails
    assert len(group.elems) == verify.ORDER[name]
    p = verify.pmul(verify.ppow(group.inv[0], 2), group.inv[1])
    assert group.mean(2, 1) == verify.monomial_mean(p)


def test_ball_product_contains_the_product() -> None:
    a, b = (-3 * verify.ONE // 7, 5), (verify.ONE // 3, 9)
    m, r = verify.bmul(a, b)
    for x in (a[0] - a[1], a[0] + a[1]):
        for y in (b[0] - b[1], b[0] + b[1]):
            assert (m - r) * verify.ONE <= x * y <= (m + r) * verify.ONE


HALF = {r["t"]: r for r in json.loads((HERE / "result_half.json").read_text())["designs"]}
TETRAHEDRAL = {101, 104, 106, 110}  # 144 to 286 s each, so off CI


def test_half_bound_rows() -> None:
    assert sorted(HALF) == list(range(101, 126))
    assert all(2 * r["N"] <= (t + 1) ** 2 for t, r in HALF.items())
    in_record = {t for t, r in HALF.items() if r in RECORD["designs"]}
    assert set(HALF) - in_record - TETRAHEDRAL == {102, 105, 109, 111, 112}


@pytest.mark.parametrize("t", [102, 105, 109, 111, 112])
def test_half_bound_certificate(t: int) -> None:
    row = HALF[t]
    cert = json.loads((HERE / "certificates" / row["design"]).read_text())
    assert cert["t"] >= t and cert["N"] == row["N"]
    assert verify.check_certificate(cert) is None
