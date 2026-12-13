"""Tests for problems/hankel_square_cube_det: the C helper's two methods, the pure-Python
Berlekamp-Massey criterion in verify.py and direct elimination agree (including small primes,
where singular minors are frequent), the zero sets match OEIS A228624, and verify.py accepts the
recorded result and good controls and rejects the bad ones."""

from __future__ import annotations

from pathlib import Path

import pytest

from problems.hankel_square_cube_det import search, verify

HERE = Path(__file__).parent
SUN_ZEROS = [1, 2, 4, 6, 7, 11, 14, 15, 21]  # OEIS A228624 b-file (n <= 400)


@pytest.mark.parametrize("p", [2, 3, 5, 7, 2147483647])
@pytest.mark.parametrize("k", [2, 3])
def test_bm_lemma_matches_elimination(k: int, p: int) -> None:
    sing = verify.bm_singular(k, 90, p)
    assert sing == {n for n in range(1, 91) if verify.det_zero_mod_p(n, k, p)}


@pytest.mark.parametrize("p", [2, 3, 2147483647])
@pytest.mark.parametrize("k", [2, 3])
def test_c_helper_methods_agree_with_python(k: int, p: int) -> None:
    if search.build_helper(p) is None:
        pytest.skip("gcc unavailable")
    N = 400
    bm = search.singular_mod_p("bm", k, N, p)
    assert bm == search.singular_mod_p("inv", k, N, p) == verify.bm_singular(k, N, p)


def test_zero_sets() -> None:
    assert sorted(verify.bm_singular(2, 400, 2147483647)) == SUN_ZEROS
    cube = sorted(verify.bm_singular(3, 400, 2147483647))
    assert max(cube) == 176 and len(cube) == 126


def test_kernel_of_s21() -> None:
    x = search.rational_kernel(search.matrix(21, 2))
    assert x is not None and verify.kernel_ok(21, x, 2)
    assert search.rational_kernel(search.matrix(22, 2)) is None


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    for f in sorted((HERE / "controls/verify/good").glob("*.json")):
        assert verify.main([str(f)]) == 0, f
    bad = sorted((HERE / "controls/verify/bad").glob("*.json"))
    assert bad
    for f in bad:
        assert verify.main([str(f)]) != 0, f
