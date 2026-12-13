"""Tests for problems/a113257_no_square: the search's arithmetic matches OEIS A113257 and the
exact terms, and verify.py accepts the recorded result and good controls and rejects the bad ones."""

from __future__ import annotations

from pathlib import Path

from problems.a113257_no_square import search, verify

HERE = Path(__file__).parent

# OEIS A113257 data, n = 1..9.
OEIS = [1, 5, 266, 268722, 4682453347, 2978988815561863, 722638800922610642480852,
        22529984108212742763058965679103268, 57286470055793196612331429228839529219232484069]


def test_exact_terms_match_oeis() -> None:
    assert [search.a_exact(n) for n in range(1, 10)] == OEIS


def test_modular_routes_agree_with_exact() -> None:
    for n in range(1, 40):
        x = search.a_exact(n)
        for m in (4, 3, 5, 7, 11, 13, 43, 67):
            assert search.a_mod(n, m) == x % m == verify.a_mod_grouped(n, m)


def test_c_helper_matches_python() -> None:
    if search.build_helper() is None:
        return
    for n, m, r in search.certs(2, 400):
        assert m != 0 and search.a_mod(n, m) == r


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    for f in sorted((HERE / "controls/verify/good").glob("*.json")):
        assert verify.main([str(f)]) == 0, f
    for f in sorted((HERE / "controls/verify/bad").glob("*.json")):
        assert verify.main([str(f)]) != 0, f


M67 = [64, 729, 25, 49, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67]


def test_kill_tables_match_plain_sum() -> None:
    for m in (8, 64, 9, 729, 25, 49, 11, 13):
        pt = verify.prime_power(m)
        assert pt is not None
        nb, T, kill = verify.kill_table(m, *pt)
        squares = {y * y % m for y in range(m)}
        for n in range(max(nb, 2), 400):
            assert kill[n % T] == (search.a_mod(n, m) not in squares), (m, n)


def test_c_sieve_first_survivor_matches_verify() -> None:
    import subprocess
    if search.build_helper() is None:
        return
    subprocess.run(["gcc", "-O2", "-o", str(search.SIEVE_EXE), str(search.SIEVE_SRC)], check=True)
    out = subprocess.run([str(search.SIEVE_EXE), "2", "2000000", *map(str, M67)], capture_output=True, text=True).stdout
    surv = [int(ln.split()[1]) for ln in out.splitlines() if ln.startswith("survivor ")]
    assert surv[0] == 1391135
    tables = []
    for m in M67:
        pt = verify.prime_power(m)
        assert pt is not None
        got = verify.kill_table(m, *pt)
        assert not isinstance(got, str)
        tables.append(got[1:])
    assert verify.sieve_check(2, 1391134, tables) is None
    assert verify.sieve_check(2, 2000000, tables) == "n = 1391135 is not ruled out by any sieve modulus"
