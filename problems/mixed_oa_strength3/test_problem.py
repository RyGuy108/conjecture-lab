"""Tests for problems/mixed_oa_strength3: result.json is the expansion of blocks.json, verify.py
accepts it, and verify.py's brute-force count agrees with the J-characteristic criterion the
search relies on."""

from __future__ import annotations

import itertools
import json
import random

import pytest

from problems.mixed_oa_strength3 import search, verify


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_recorded_result_is_the_expansion_of_the_blocks() -> None:
    assert json.loads(verify.RECORDED.read_text()) == search.record()


def j_criterion(g: int, m: int, blocks: list) -> bool:
    """The search's criterion: per block, distinct nonzero vectors; per triple, signed
    line occurrences cancel over the blocks."""
    a = len(blocks[0])
    for bl in blocks:
        vs = [v for v, _ in bl]
        if 0 in vs or len(set(vs)) != a:
            return False
    for i, j, k in itertools.combinations(range(a), 3):
        tot = 0
        for bl in blocks:
            if bl[i][0] ^ bl[j][0] ^ bl[k][0] == 0:
                tot += bl[i][1] * bl[j][1] * bl[k][1]
        if tot:
            return False
    return True


@pytest.mark.parametrize("seed", range(60))
def test_criterion_matches_brute_force(seed: int) -> None:
    rng = random.Random(seed)
    g, m = rng.choice([(2, 3), (3, 3), (3, 4), (5, 3)])
    a = rng.randint(3, 2**m - 1)
    blocks = [[[v, rng.choice([1, -1])] for v in rng.sample(range(1, 2**m), a)] for _ in range(g)]
    entry = {"N": g << m, "levels": [g] + [2] * a, "best_known": 0,
             "array": search.expand(g, m, blocks)}
    assert (verify.check_entry(entry) is None) == j_criterion(g, m, blocks)


def test_recorded_blocks_meet_the_criterion() -> None:
    raw = json.loads(search.BLOCKS.read_text())
    bases = raw.get("bases", {})
    for e in raw["entries"]:
        if e.get("kind") == "double_merge":
            base_rows = [[int(ch) for ch in line] for line in bases[e["base"]]]
            base_entry = {"N": len(base_rows), "levels": e["base_levels"], "best_known": 0, "array": base_rows}
            assert verify.check_entry(base_entry) is None
        else:
            assert j_criterion(e["g"], e["m"], e["blocks"])


def test_doubling_preserves_strength3() -> None:
    # OA(24; 3 * 2^4; 3) -> doubled OA(48; 3 * 2^8; 3)
    oa24 = [[b] + [bin(u & v).count("1") & 1 for v in (1, 2, 4, 7)] for b in range(3) for u in range(8)]
    oa48 = search.double_oa(oa24, n_nonbin=1)
    assert verify.check_entry({"N": 48, "levels": [3] + [2] * 8, "best_known": 0, "array": oa48}) is None


def test_sat_reproduces_small_case() -> None:
    pytest.importorskip("pysat")
    blocks = search.sat(5, 4, 8)
    assert blocks is not None and j_criterion(5, 4, blocks)


def test_sat_with_fixed_block0() -> None:
    pytest.importorskip("pysat")
    # block 0 = the affine 8-cap {8..15} (no lines), a = 9 adds one more point to it
    blocks = search.sat(5, 4, 9, fix=[7, 8, 9, 10, 11, 12, 13, 14, 15])
    assert blocks is not None and j_criterion(5, 4, blocks)
    assert [v for v, _ in blocks[0]] == [7, 8, 9, 10, 11, 12, 13, 14, 15]


def test_new_entry_beats_best_known() -> None:
    arrays = json.loads(search.RESULT.read_text())["arrays"]
    new = [e for e in arrays if not e.get("reproduction")]
    summary = [
        (e["N"], [s for s in e["levels"] if s != 2], sum(1 for s in e["levels"] if s == 2), e["best_known"])
        for e in new
    ]
    assert summary == [
        (80, [5], 11, 10),
        (80, [5], 12, 10),
        (96, [3], 18, 16),
        (96, [4, 3], 11, 9),
        (96, [6, 4], 10, 8),
        (96, [4, 4, 3], 8, 7),
    ]
    assert all(verify.check_entry(e) is None for e in new)


def test_a12_is_an_exhaustive_one_column_extension_of_a11() -> None:
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location("extend", Path(search.__file__).with_name("tabu") / "extend.py")
    ext = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ext)
    entries = json.loads(search.BLOCKS.read_text())["entries"]
    found = ext.extensions(5, 4, entries[1]["blocks"])
    assert len(found) == 2 and entries[2]["blocks"] in found
    assert all(j_criterion(5, 4, f) for f in found)
    # neither 12-column extension extends to 13 columns
    assert all(not ext.extensions(5, 4, f) for f in found)
