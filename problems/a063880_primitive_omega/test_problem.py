"""Tests for problems/a063880_primitive_omega: the search finds what it reports and verify.py re-checks it."""

from __future__ import annotations

import pytest

from problems.a063880_primitive_omega import search, verify  # noqa: F401

# Remove this skip once search.py and verify.py are implemented.
pytestmark = pytest.mark.skip(reason="problem scripts not implemented yet")


def test_verify_accepts_recorded_result() -> None:
    assert verify.main() == 0
