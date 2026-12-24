"""The fast second checks of explicit constructions (docs/review-d) run in CI."""

from __future__ import annotations

import json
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
        ("literature_2026_12_23.py", 21),
    ],
)
def test_every_construction_passes_its_second_check(script: str, claims: int) -> None:
    done = subprocess.run([sys.executable, str(CHECKS / script)], capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr
    assert sum(line.startswith("ok  ") for line in done.stdout.splitlines()) >= claims


@pytest.mark.parametrize("name, lines", [("halving_lines_h34_82", 82), ("halving_lines_h36_90", 90)])
def test_the_larger_halving_line_sets_pass_both_checks(name: str, lines: int, tmp_path: Path) -> None:
    """These two sets are recorded outside the problem folder, where the record checks do not look."""

    def accepts(path: Path) -> bool:
        scripts = (CHECKS.parents[1] / "problems/halving_lines_lower/verify.py", CHECKS / "halving_lines_lower_check.py")
        codes = {subprocess.run([sys.executable, str(s), str(path)], capture_output=True).returncode == 0 for s in scripts}
        assert len(codes) == 1, "the two checks disagree"
        return codes.pop()

    record = json.loads((CHECKS / f"{name}.json").read_text())
    (witness,) = record["witnesses"]
    key = next(k for k, v in witness.items() if v == lines)
    assert accepts(CHECKS / f"{name}.json")
    witness[key] = lines + 1
    (tmp_path / "wrong.json").write_text(json.dumps(record))
    assert not accepts(tmp_path / "wrong.json")
