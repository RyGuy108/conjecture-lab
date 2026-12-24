"""Tests for problems/planar_non4choosable_small: verify.py accepts the 63-vertex graph and rejects near misses."""

from __future__ import annotations

import json
import subprocess
import sys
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


def _build(tmp_path: Path, name: str) -> Path | None:
    import shutil
    import subprocess

    cc = shutil.which("cc") or shutil.which("gcc")
    if cc is None:
        return None
    exe = tmp_path / name
    subprocess.run([cc, "-O2", "-o", str(exe), str(HERE / f"gadget_search/{name}.c")], check=True)
    return exe


def test_ns_disk_controls(tmp_path: Path) -> None:
    """No certificate for Mirzakhani's block at its apex (it is a real gadget); the octahedron is
    certified at every apex, as an exact polynomial expansion (ns_brute.py) also finds."""
    import subprocess

    import pytest

    from problems.planar_non4choosable_small.gadget_search import faces2planarcode as f2p
    from problems.planar_non4choosable_small.gadget_search import ns_brute

    exe = _build(tmp_path, "ns_disk")
    if exe is None:
        pytest.skip("no C compiler")
    pos = subprocess.run(
        [str(exe)], input=f2p.planar_code([f2p.mirzakhani_block_with_apex()]), capture_output=True, check=True
    )
    assert any(" z=17 m=12 " in line for line in pos.stdout.decode().splitlines())
    octa = f2p.planar_code([f2p.octahedron()])
    neg = subprocess.run([str(exe)], input=octa, capture_output=True, check=True)
    assert neg.stdout == b"" and b"uncertified=0" in neg.stderr
    assert ns_brute.uncertified(octa) == []


def test_tri_lemma() -> None:
    from problems.planar_non4choosable_small.gadget_search import tri_lemma

    assert tri_lemma.side_counterexamples() == 0
    assert tri_lemma.centre_counterexamples() == 0


def test_hubsat_controls(tmp_path: Path) -> None:
    """hubsat finds bad lists for Mirzakhani's block and none for the recorded open pieces."""
    import subprocess

    import pytest

    from problems.planar_non4choosable_small.gadget_search import faces2planarcode as f2p
    from problems.planar_non4choosable_small.gadget_search import hubsat

    exe = _build(tmp_path, "ns_disk")
    if exe is None:
        pytest.skip("no C compiler")
    out = subprocess.run(
        [str(exe)], input=f2p.planar_code([f2p.mirzakhani_block_with_apex()]), capture_output=True, check=True
    ).stdout.decode()
    block = next(line for line in out.splitlines() if " z=17 m=12 " in line)
    assert hubsat.decide(block)[0] is True
    recorded = (HERE / "gadget_search/ns_uncertified.txt").read_text().splitlines()
    assert len(recorded) == 19
    assert hubsat.decide(recorded[0])[0] is False


def test_page_4_figure_differs_from_the_record() -> None:
    """The graph of Mirzakhani's figure (a good control) has the same blocks as the record, glued differently."""
    script = HERE.parents[1] / "docs/review-d/planar_mirzakhani_page4.py"
    done = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr
