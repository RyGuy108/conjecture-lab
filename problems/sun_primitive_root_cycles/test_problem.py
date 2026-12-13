"""Tests for problems/sun_primitive_root_cycles: the search finds what it reports and verify.py re-checks it."""

from __future__ import annotations

import pytest

from problems.sun_primitive_root_cycles import search, verify  # noqa: F401

# Remove this skip once search.py and verify.py are implemented.
pytestmark = pytest.mark.skip(reason="problem scripts not implemented yet")


def test_verify_accepts_recorded_result() -> None:
    assert verify.main() == 0
