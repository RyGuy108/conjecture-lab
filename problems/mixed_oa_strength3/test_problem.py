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


# --- regular-block bound and DIMACS encoder (session regular-sat-a13) ---

def _load(name: str, rel: str):
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location(name, Path(search.__file__).parent / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_regular_bound_rules_out_13() -> None:
    rb = _load("regular_bound", "regular_bound.py")
    assert rb.main() == 0
    assert rb.max_P(4, 12) == 18 and rb.max_P(4, 13) == 12


@pytest.mark.parametrize("seed", range(20))
def test_regular_bound_lemma_on_random_solutions_of_small_cases(seed: int) -> None:
    """The lemma's parity statement holds on every array that meets the criterion: for each
    pair of columns, the third point is a column in an even number of blocks."""
    rng = random.Random(seed)
    g, m, a = 3, 3, 4
    while True:
        blocks = [[[v, rng.choice([1, -1])] for v in rng.sample(range(1, 2**m), a)] for _ in range(g)]
        if j_criterion(g, m, blocks):
            break
    for i, j in itertools.combinations(range(a), 2):
        cnt = sum(1 for bl in blocks if bl[i][0] ^ bl[j][0] in {v for v, _ in bl})
        assert cnt % 2 == 0


def _propagate_and_check(n: int, clauses: list[list[int]]) -> bool:
    """Unit propagation to a fixpoint; True iff it assigns every variable occurring in the
    clauses without conflict and all clauses are satisfied (all auxiliary variables of the
    encoding are functionally defined, so a full solution propagates completely)."""
    val: dict[int, bool] = {}
    changed = True
    while changed:
        changed = False
        for cl in clauses:
            unk, sat = [], False
            for l in cl:
                v = val.get(abs(l))
                if v is None:
                    unk.append(l)
                elif v == (l > 0):
                    sat = True
                    break
            if sat:
                continue
            if not unk:
                return False
            if len(unk) == 1:
                val[abs(unk[0])] = unk[0] > 0
                changed = True
    return all(any(val.get(abs(l)) == (l > 0) for l in cl) for cl in clauses)


def test_encoder_admits_the_recorded_12_column_solution() -> None:
    rs = _load("regular_sat", "sat/regular_sat.py")
    bl = json.loads(search.BLOCKS.read_text())["entries"][2]["blocks"]
    order = sorted(range(12), key=lambda c: bl[0][c][0])
    bl = [[b[c] for c in order] for b in bl]
    cb = rs.canon(4, bl)
    assert rs.j_ok(cb) and [v for v, _ in cb[0]] == list(range(4, 16))
    E, Z, S = rs.build(5, 4, 12, [1, 2, 3], units=cb, pairparity=True)
    assert _propagate_and_check(E.n, E.clauses)


def test_encoder_rejects_a_corrupted_solution() -> None:
    rs = _load("regular_sat", "sat/regular_sat.py")
    bl = json.loads(search.BLOCKS.read_text())["entries"][2]["blocks"]
    order = sorted(range(12), key=lambda c: bl[0][c][0])
    cb = rs.canon(4, [[b[c] for c in order] for b in bl])
    c = next(c for c in range(12) if cb[2][c][0] & (cb[2][c][0] - 1))  # a non-unit column
    cb[2][c][1] *= -1
    assert not rs.j_ok(cb)
    E, Z, S = rs.build(5, 4, 12, [1, 2, 3], units=cb)
    assert not _propagate_and_check(E.n, E.clauses)


def _cadical():
    import shutil

    exe = shutil.which("cadical")
    if exe is None:
        pytest.skip("cadical not installed")
    return exe


@pytest.mark.parametrize(
    "g,m,a,missing,expect",
    [(5, 3, 6, "1", 10), (5, 3, 7, "-", 20), (3, 3, 6, "1", 20), (3, 4, 12, "1,2,3", 20),
     (3, 4, 12, "1,2,4", 20), (3, 5, 16, "contains:1,2,4,8,16", 10)],
)
def test_small_cases_with_cadical(tmp_path, g, m, a, missing, expect) -> None:
    import subprocess

    exe = _cadical()
    rs = _load("regular_sat", "sat/regular_sat.py")
    cnf, out = tmp_path / "f.cnf", tmp_path / "f.out"
    assert rs.main(["encode", str(g), str(m), str(a), missing, str(cnf), "--pairparity"]) == 0
    with open(out, "w") as fh:
        rc = subprocess.run([exe, "-q", str(cnf)], stdout=fh, timeout=120).returncode
    assert rc == expect
    if rc == 10:
        contains = [int(x) for x in missing[9:].split(",")] if missing.startswith("contains:") else None
        miss = None if contains else ([] if missing == "-" else [int(x) for x in missing.split(",")])
        E, Z, S = rs.build(g, m, a, miss, None, contains, True)
        model = {int(x) for line in open(out) if line.startswith("v ") for x in line.split()[1:] if int(x) > 0}
        blocks = rs.decode(g, m, a, Z, S, model)
        entry = {"N": g << m, "levels": [g] + [2] * a, "best_known": 0, "array": search.expand(g, m, blocks)}
        assert verify.check_entry(entry) is None


def test_P_formula_on_all_small_subsets() -> None:
    rb = _load("regular_bound", "regular_bound.py")
    for m in (3, 4):
        pts = range(1, 1 << m)
        for k in range(0, 5):
            for M in itertools.combinations(pts, k):
                A = set(pts) - set(M)
                assert rb.P(A) == k * ((1 << (m - 1)) - k) + 3 * rb.lines_in(M)
                assert rb.P(A) <= rb.P_upper(m, len(A))
