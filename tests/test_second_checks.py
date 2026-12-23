"""The fast second checks of explicit constructions (docs/review-d/second_checks.py) run in CI."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def test_every_construction_passes_its_second_check() -> None:
    script = Path(__file__).resolve().parents[1] / "docs/review-d/second_checks.py"
    done = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.count("ok  ") >= 46
