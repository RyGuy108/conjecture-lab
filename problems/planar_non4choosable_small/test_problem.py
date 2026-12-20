"""Tests for problems/planar_non4choosable_small: verify.py accepts the 63-vertex graph and rejects near misses."""

from __future__ import annotations

import json
from pathlib import Path

from problems.planar_non4choosable_small import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    good = sorted((HERE / "controls/verify/good").glob("*.json"))
    bad = sorted((HERE / "controls/verify/bad").glob("*.json"))
    assert good and bad
    for f in good:
        assert verify.main([str(f)]) == 0, f
    for f in bad:
        assert verify.main([str(f)]) != 0, f


def test_search_rebuilds_recorded_graph() -> None:
    data = json.loads((HERE / "result.json").read_text())
    assert data["n"] == 63
    assert len(data["faces"]) == 2 * 63 - 4
    assert search.assemble() == data


def _build_tri_gadget(tmp_path: Path) -> Path | None:
    import shutil
    import subprocess

    cc = shutil.which("cc") or shutil.which("gcc")
    if cc is None:
        return None
    exe = tmp_path / "tri_gadget"
    subprocess.run([cc, "-O2", "-o", str(exe), str(HERE / "gadget_search/tri_gadget.c")], check=True)
    return exe


def test_tri_gadget_controls(tmp_path: Path) -> None:
    """tri_gadget finds Mirzakhani's block (apex of degree 12) and nothing in the octahedron."""
    import subprocess

    import pytest

    from problems.planar_non4choosable_small.gadget_search import faces2planarcode as f2p

    exe = _build_tri_gadget(tmp_path)
    if exe is None:
        pytest.skip("no C compiler")
    pos = subprocess.run(
        [str(exe)], input=f2p.planar_code([f2p.mirzakhani_block_with_apex()]), capture_output=True, check=True
    )
    lines = pos.stdout.decode().splitlines()
    assert len(lines) == 1 and lines[0].startswith("GADGET") and " z=17 m=12 " in lines[0]
    neg = subprocess.run([str(exe)], input=f2p.planar_code([f2p.octahedron()]), capture_output=True, check=True)
    assert neg.stdout == b""
    assert b"instances=6 gadgets=0" in neg.stderr
