"""The fast second checks of explicit constructions (docs/review-d) run in CI."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

CHECKS = Path(__file__).resolve().parents[1] / "docs/review-d"


@pytest.mark.parametrize(
    "script, claims",
    [
        ("second_checks.py", 46),
        ("second_checks_held.py", 13),
        ("percolation_threshold_bounds_check.py", 1),
        ("quadratic_vdw_upper_check.py", 42),
    ],
)
def test_every_construction_passes_its_second_check(script: str, claims: int) -> None:
    done = subprocess.run([sys.executable, str(CHECKS / script)], capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr
    assert sum(line.startswith("ok  ") for line in done.stdout.splitlines()) >= claims
