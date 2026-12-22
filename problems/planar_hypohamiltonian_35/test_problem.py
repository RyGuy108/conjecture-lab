"""Tests for problems/planar_hypohamiltonian_35: verify.py accepts the recorded graphs and
rejects near misses; the generator reproduces Wiener's 31-vertex almost hypohamiltonian graph."""

from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

import pytest

from problems.planar_hypohamiltonian_35 import search, verify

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


def test_result_matches_search_witnesses() -> None:
    assert json.loads((HERE / "result.json").read_text()) == search.assemble()


def test_recorded_runs() -> None:
    runs = json.loads((HERE / "runs.json").read_text())
    assert runs["control_34"]["hypo"] == 4 and runs["control_31"]["almost"] == 1
    assert runs["hypo_35_f4_9"]["hypo"] == 0
    assert runs["almost_32_f4_3"]["almost"] == 0 and runs["almost_32_f4_9"]["almost"] == 0
    rest = runs["hypo_35_f4_9_rest"]
    assert rest["cores_searched"] + runs["hypo_35_f4_9"]["cores_searched"] == rest["patches"] == 23414
    assert rest["hypo"] == 0 and rest["almost"] == 0
    r32 = runs["almost_32_f4_9_rest"]
    assert r32["cores_searched"] + runs["almost_32_f4_9"]["cores_searched"] == r32["patches"] == 23414
    assert r32["hypo"] == 0 and r32["almost"] == 0


@pytest.mark.skipif(shutil.which("cc") is None, reason="needs a C compiler")
def test_generator_finds_wiener_31() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        exe = search.build(work)
        cores = search.patches(5, work)
        assert len(cores) == 31
        recs = [search.run_core(exe, c, 31, 16, work) for c in cores]
        assert sum(r["hypo"] for r in recs) == 0
        found = [w for r in recs for w in r["witnesses"] if len(w["bad"]) == 1]
        assert len(found) == 1
        g = {"name": "w", "n": 31, "faces": found[0]["faces"], "f4": 5, "f5": 16,
             "kind": "almost", "exceptional": found[0]["bad"][0]}
        assert verify.check_graph(g) is None
