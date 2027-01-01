"""Tests for problems/hexagonal_mosaic_three_crossing_tiles."""

from __future__ import annotations

import json
import random
from pathlib import Path

import pytest

from problems.hexagonal_mosaic_three_crossing_tiles import check_lemmas, search, verify

HERE = Path(__file__).parent


def controls(kind: str) -> list[Path]:
    return sorted((HERE / "controls" / "verify" / kind).glob("*.json"))


def test_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", controls("good"), ids=lambda p: p.stem)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", controls("bad"), ids=lambda p: p.stem)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_writes_the_record(tmp_path: Path) -> None:
    out = tmp_path / "result.json"
    assert search.main([str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())


def test_two_drawings_agree() -> None:
    """search.py's turtle and verify.py's corner points give the same closed curve."""
    for _, k, word in search.KNOTS:
        a, _ = search.draw(k, word)
        b, _ = verify.drawn_curve(k, word)
        i = b.index(a[0])
        assert a == b[i:] + b[:i]


def test_two_burau_computations_agree() -> None:
    for _, k, word in search.KNOTS:
        assert search.burau_alexander(k, word) == verify.burau(k, word) == check_lemmas.burau(k, word)


def test_minima_agree() -> None:
    for r in (2, 3, 4):
        got = verify.least_components(r)
        row = search.theorem_a(r)
        assert [got[k] for k in ("standard", "semi_enhanced", "any_boundary")] == [
            row["standard"], row["semi_enhanced"], row["any_boundary"]]


def test_random_crossings_change_the_knot() -> None:
    """The invariants read the crossings: other crossing choices on the recorded curve of 4_1 give other polynomials."""
    rec = json.loads((HERE / "result.json").read_text())["knots"][1]
    xs, sign_of, _, _ = verify.check_drawing(rec["strands"], rec["word"])
    seen = set()
    rng = random.Random(3)
    for _ in range(8):
        changed = dict(rec)
        changed["crossings"] = [[q, s, rng.randrange(2), rng.choice([0, 1]), rng.choice([0, 2]), rng.choice([1, 2])]
                                for q, s, *_ in rec["crossings"]]
        sign = {h: 1 for h in sign_of}  # the construction check is not what this test is about

        def loose(ok: bool, message: str, strict=verify.need) -> None:
            if not ok and ("braid letter" in message or "filler" in message):
                return
            strict(ok, message)

        verify.need, saved = loose, verify.need
        try:
            seen.add(tuple(verify.check_mosaic(changed, xs, sign)[0]))
        finally:
            verify.need = saved
    assert len(seen) >= 2


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0
