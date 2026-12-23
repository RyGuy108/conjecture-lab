"""The cases of negative_tests.py (repo root), one pytest test each."""

from __future__ import annotations

from pathlib import Path

import pytest

import negative_tests


@pytest.mark.parametrize("case", negative_tests.CASES, ids=lambda case: case.name)
def test_negative_case(case: negative_tests.Case, tmp_path: Path) -> None:
    reason = negative_tests.skip_reason(case)  # raises when the checker is missing by accident
    if reason:
        pytest.skip(reason)
    assert case.run(tmp_path)
