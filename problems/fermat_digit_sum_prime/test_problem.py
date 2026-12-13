"""Tests for problems/fermat_digit_sum_prime: search values match OEIS A108301 and verify.py
accepts the recorded result and its good controls and rejects the bad ones."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.fermat_digit_sum_prime import search, verify

HERE = Path(__file__).parent

# OEIS A108301, n = 0..20 (b-file values).
OEIS = [3, 5, 8, 14, 26, 59, 89, 167, 377, 734, 1376, 2741, 5624, 11120, 22166, 44222,
        88262, 176180, 353042, 707648, 1419974]


def test_python_engine_matches_oeis() -> None:
    assert [search.digit_sum_fermat(n)[1] for n in range(len(OEIS))] == OEIS


def test_gmp_engine_matches_python_engine() -> None:
    exe = search.build_helper()
    if exe is None:
        return
    for n in range(0, 21):
        assert search.digit_sum_gmp(exe, n) == search.digit_sum_fermat(n)


def test_smallest_factor() -> None:
    assert search.smallest_factor(2741) == 2741
    assert search.smallest_factor(377) == 13
    assert search.smallest_factor(363621635) == 5


def test_controls() -> None:
    for f in sorted((HERE / "controls/verify/good").glob("*.json")):
        assert verify.main([str(f)]) == 0, f
    for f in sorted((HERE / "controls/verify/bad").glob("*.json")):
        assert verify.main([str(f)]) != 0, f


def test_chunked_methods_match_recorded_values() -> None:
    """chunked.py (methods A and B, used for a(33)) reproduces result.json for n <= 22 and
    passes its own exact invariants. Needs gmpy2 (tools venv); skipped where it is missing."""
    pytest.importorskip("gmpy2")
    pytest.importorskip("numpy")
    from problems.fermat_digit_sum_prime import chunked

    rec = {t["n"]: t for t in json.loads((HERE / "result.json").read_text())["terms"]}
    for n in range(0, 23):
        for method in (chunked.method_a, chunked.method_b):
            r = method(n)
            assert (r["digits"], r["a"]) == (rec[n]["digits"], rec[n]["a"]), (n, method)
            assert all(chunked.invariants(n, r).values()), (n, method)


def test_chunked_split_mode_matches_recorded_values(tmp_path: Path) -> None:
    """chunked.py's split mode (used for a(34): F_n is never built; the high part comes from a
    long division of 2^(2^n - k) by 5^k, the low part from its remainder) reproduces
    result.json for n = 23..25 with both methods and passes the exact invariants."""
    pytest.importorskip("gmpy2")
    pytest.importorskip("numpy")
    from problems.fermat_digit_sum_prime import chunked

    rec = {t["n"]: t for t in json.loads((HERE / "result.json").read_text())["terms"]}
    for n in range(23, 26):
        for meth in ("A", "B"):
            r = chunked.method_split(n, meth, tmp_path)
            assert (r["digits"], r["a"]) == (rec[n]["digits"], rec[n]["a"]), (n, meth)
            assert all(chunked.invariants(n, r).values()), (n, meth)
            assert 0 < r["split"]["split_k"] < r["digits"]


def test_chunked_split3_mode_matches_recorded_values(tmp_path: Path) -> None:
    """chunked.py's three-part split (built for a(35): two long divisions, the second one
    streamed from the spool file of the first) reproduces result.json for n = 21..24 with both
    methods and passes the exact invariants; both cut points lie inside F_n from n = 24 on."""
    pytest.importorskip("gmpy2")
    pytest.importorskip("numpy")
    from problems.fermat_digit_sum_prime import chunked

    rec = {t["n"]: t for t in json.loads((HERE / "result.json").read_text())["terms"]}
    for n in range(21, 25):
        for meth in ("A", "B"):
            r = chunked.method_split3(n, meth, tmp_path / f"{n}{meth}")
            assert (r["digits"], r["a"]) == (rec[n]["digits"], rec[n]["a"]), (n, meth)
            assert all(chunked.invariants(n, r).values()), (n, meth)
            if n == 24:
                assert 0 < r["split3"]["k1"] < r["split3"]["k2"] < r["digits"]
            assert not list((tmp_path / f"{n}{meth}").glob("*.bin"))


def test_chunked_split3_resumes_after_interruption(tmp_path: Path, monkeypatch) -> None:
    """An interrupted three-part run (here: a failure in the second division, then a failure
    while loading the top part) resumes from its checkpoints and gives the recorded a(24)."""
    pytest.importorskip("gmpy2")
    pytest.importorskip("numpy")
    from problems.fermat_digit_sum_prime import chunked

    rec = {t["n"]: t for t in json.loads((HERE / "result.json").read_text())["terms"]}
    n = 24
    for meth in ("A", "B"):
        work = tmp_path / meth

        def boom(*args, **kwargs):
            raise RuntimeError("interrupted")

        for name in ("stream_split_spool", "load_spool"):
            with monkeypatch.context() as mp:
                mp.setattr(chunked, name, boom)
                with pytest.raises(RuntimeError):
                    chunked.method_split3(n, meth, work)
        done = chunked._load(work / "state.pkl")["done"]
        assert done == ["div1", "low", "div2", "mid"]
        r = chunked.method_split3(n, meth, work)
        assert (r["digits"], r["a"]) == (rec[n]["digits"], rec[n]["a"]), meth
        assert all(chunked.invariants(n, r).values()), meth


def test_terms_33_record_is_consistent() -> None:
    """terms_33.json (a(33) from chunked.py, methods A and B): exact stdlib re-check of what
    can be re-checked cheaply. The two methods agree on every statistic; the position-class
    digit sums reproduce F_33 mod 10^12 - 1 (hence a(33) mod 9); the last 40 digits equal
    F_33 mod 10^40; the digit histogram gives the digit count and the digit sum; the factor
    shows a(33) composite. The digit sum itself is not recomputed here (see RESULT.md)."""
    data = json.loads((HERE / "terms_33.json").read_text())
    (t,) = data["terms"]
    n = t["n"]
    assert n == 33
    N = 1 << n
    runs = data["runs"]
    assert {r["method"] for r in runs} == {"A", "B"}
    keys = ("digits", "a", "hist", "class12", "head", "tail")
    for r in runs:
        assert r["n"] == n
        assert all(r[k] == runs[0][k] for k in keys)
        assert all(r["invariants"].values())
    r = runs[0]
    assert (t["digits"], t["a"]) == (r["digits"], r["a"])
    assert sum(r["hist"]) == r["digits"]
    assert sum(d * c for d, c in enumerate(r["hist"])) == r["a"] == sum(r["class12"])
    m = 10**12 - 1
    assert sum(c * 10**k for k, c in enumerate(r["class12"])) % m == (pow(2, N, m) + 1) % m
    assert r["a"] % 9 == (pow(2, N, 9) + 1) % 9
    assert r["tail"] == str(pow(2, N, 10**40) + 1).zfill(40)
    assert r["head"][0] != "0" and len(r["head"]) == 40
    a, f = t["a"], t["factor"]
    assert t["prime"] is False and 1 < f < a and a % f == 0


def test_terms_34_record_is_consistent() -> None:
    """terms_34.json (a(34) from chunked.py's split mode, methods A and B, which never build
    F_34): the same exact stdlib re-check as for a(33). Both runs agree on every statistic;
    the position-class digit sums reproduce F_34 mod 10^12 - 1 (hence a(34) mod 9); the last
    40 digits equal F_34 mod 10^40; the histogram gives the digit count and the digit sum;
    the split point k and both parts are consistent; the factor decides primality."""
    path = HERE / "terms_34.json"
    if not path.exists():
        pytest.skip("terms_34.json not recorded")
    data = json.loads(path.read_text())
    (t,) = data["terms"]
    n = t["n"]
    assert n == 34
    N = 1 << n
    runs = data["runs"]
    assert {r["method"] for r in runs} == {"A-split", "B-split"}
    keys = ("digits", "a", "hist", "class12", "head", "tail")
    for r in runs:
        assert r["n"] == n
        assert all(r[k] == runs[0][k] for k in keys)
        assert all(r["invariants"].values())
        assert 0 < r["split"]["split_k"] < r["digits"]
    assert runs[0]["split"]["split_k"] != runs[1]["split"]["split_k"]
    r = runs[0]
    assert (t["digits"], t["a"]) == (r["digits"], r["a"])
    assert sum(r["hist"]) == r["digits"]
    assert sum(d * c for d, c in enumerate(r["hist"])) == r["a"] == sum(r["class12"])
    m = 10**12 - 1
    assert sum(c * 10**k for k, c in enumerate(r["class12"])) % m == (pow(2, N, m) + 1) % m
    assert r["a"] % 9 == (pow(2, N, 9) + 1) % 9
    assert r["tail"] == str(pow(2, N, 10**40) + 1).zfill(40)
    assert r["head"][0] != "0" and len(r["head"]) == 40
    # digit count: 10^(D-1) <= 2^N < 10^D, i.e. D - 1 = floor(N log10 2), checked exactly
    # with integer bounds on log10 2 to 30 digits (N * error < 1e-19, far from an integer)
    lo, hi = 301029995663981195213738894724, 301029995663981195213738894725  # 10^30 log10 2
    assert N * lo // 10**30 == N * hi // 10**30 == r["digits"] - 1
    a, f = t["a"], t["factor"]
    if t["prime"]:
        assert f == a and all(a % p for p in range(2, 10**6) if p * p <= a)
    else:
        assert 1 < f < a and a % f == 0


def test_terms_35_record_is_consistent() -> None:
    """terms_35.json (a(35) from chunked.py's three-part split): the same exact stdlib
    re-check as for a(34), for every recorded run (methods that agree on every statistic,
    class sums vs F_35 mod 10^12 - 1, a(35) mod 9, last 40 digits vs F_35 mod 10^40, digit
    count from integer bounds on log10 2, cut points inside F_35, the factor)."""
    path = HERE / "terms_35.json"
    if not path.exists():
        pytest.skip("terms_35.json not recorded")
    data = json.loads(path.read_text())
    (t,) = data["terms"]
    n = t["n"]
    assert n == 35
    N = 1 << n
    runs = data["runs"]
    assert runs and {r["method"] for r in runs} <= {"A-split3", "B-split3"}
    assert len({r["method"] for r in runs}) == len(runs)
    keys = ("digits", "a", "hist", "class12", "head", "tail")
    for r in runs:
        assert r["n"] == n
        assert all(r[k] == runs[0][k] for k in keys)
        assert all(r["invariants"].values())
        assert 0 < r["split3"]["k1"] < r["split3"]["k2"] < r["digits"]
    r = runs[0]
    assert (t["digits"], t["a"]) == (r["digits"], r["a"])
    assert sum(r["hist"]) == r["digits"]
    assert sum(d * c for d, c in enumerate(r["hist"])) == r["a"] == sum(r["class12"])
    m = 10**12 - 1
    assert sum(c * 10**k for k, c in enumerate(r["class12"])) % m == (pow(2, N, m) + 1) % m
    assert r["a"] % 9 == (pow(2, N, 9) + 1) % 9
    assert r["tail"] == str(pow(2, N, 10**40) + 1).zfill(40)
    assert r["head"][0] != "0" and len(r["head"]) == 40
    lo, hi = 301029995663981195213738894724, 301029995663981195213738894725  # 10^30 log10 2
    assert N * lo // 10**30 == N * hi // 10**30 == r["digits"] - 1
    a, f = t["a"], t["factor"]
    if t["prime"]:
        assert f == a and all(a % p for p in range(2, 10**6) if p * p <= a)
    else:
        assert 1 < f < a and a % f == 0
