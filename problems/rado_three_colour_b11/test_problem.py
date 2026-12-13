"""Tests for problems/rado_three_colour_b11: the recorded colourings are the Theorem 1.3
construction, verify.py's solution finder agrees with brute force, and the SAT encoding
and LRAT checker behind sat_upper.json are sound on small cases."""

from __future__ import annotations

import json
import random
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from problems.rado_three_colour_b11 import sat_upper, search, subset_sat, verify, verify_subset


def test_domain_starts_at_17() -> None:
    assert [a for a in range(12, 40) if search.in_domain(a)][:3] == [17, 18, 19]
    assert not search.in_domain(22)  # not coprime to 11


@pytest.mark.parametrize("seed", range(40))
def test_solution_finder_matches_brute_force(seed: int) -> None:
    rng = random.Random(seed)
    n, a = rng.randint(1, 90), rng.choice([12, 13, 17, 18, 23])
    colours = [rng.randrange(3) for _ in range(n)]
    brute = any(
        colours[x - 1] == colours[y - 1] == colours[z - 1]
        for x in range(1, n + 1)
        for y in range(1, n + 1)
        for z in range(1, n + 1)
        if a * x + 11 * y == 11 * z
    )
    assert (verify.monochromatic_solution(a, colours) is not None) == brute


def test_recorded_colourings_are_the_construction() -> None:
    assert json.loads(verify.RECORDED.read_text()) == search.record()


@pytest.mark.parametrize("a", [17, 18])
def test_construction_cannot_be_extended(a: int) -> None:
    """Consistent with the conjecture: N(a) gets a solution in every colour."""
    base = [int(c) for c in search.colouring(a)]
    for k in range(3):
        assert verify.monochromatic_solution(a, [*base, k]) is not None


def test_construction_needs_the_hypotheses() -> None:
    """a = 16 fails a^2 + a + 11 > 121 + 11a, and the colouring then has a solution."""
    assert verify.monochromatic_solution(16, [int(c) for c in search.colouring(16)]) is not None


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_verify_rejects_a_monochromatic_record(tmp_path: Path) -> None:
    text = list(search.colouring(17))
    text[10] = text[17] = text[0]  # 17*11 + 11*1 = 11*18
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"b": 11, "colors": 3, "colourings": [
        {"a": 17, "n": 5593, "colouring": "".join(text)}]}))
    assert verify.main([str(bad)]) == 1


# sat_upper.py and check_lrat.py (the solver itself is not run in CI)

CHECKER = Path(__file__).with_name("check_lrat.py")


@pytest.mark.parametrize("a, n", [(12, 60), (17, 200), (23, 300)])
def test_sat_solutions_match_brute_force(a: int, n: int) -> None:
    brute = {(x, y, z) for x in range(1, n + 1) for y in range(1, n + 1)
             for z in range(1, n + 1) if a * x + 11 * y == 11 * z}
    assert set(sat_upper.solutions(a, n)) == brute
    assert sat_upper.clause_count(a, n) == len(list(sat_upper.clauses(a, n)))


def _check(tmp_path: Path, proof: str) -> int:
    (tmp_path / "f.cnf").write_text("p cnf 2 4\n1 2 0\n1 -2 0\n-1 2 0\n-1 -2 0\n")
    (tmp_path / "f.lrat").write_text(proof)
    return subprocess.run([sys.executable, str(CHECKER), str(tmp_path / "f.cnf"),
                           str(tmp_path / "f.lrat")], capture_output=True).returncode


def test_lrat_checker_accepts_a_refutation(tmp_path: Path) -> None:
    assert _check(tmp_path, "5 1 0 1 2 0\n6 0 5 3 4 0\n") == 0


@pytest.mark.parametrize("proof", [
    "5 1 0 1 0\n6 0 5 3 4 0\n",        # hint 1 is not unit: 2 is still open
    "5 1 0 1 2 0\n6 0 5 3 0\n",        # last hint is unit, not falsified
    "5 1 0 1 2 0\n",                   # no empty clause
    "5 1 0 1 2 0\n5 d 5 0\n6 0 5 3 4 0\n",  # uses a deleted clause
])
def test_lrat_checker_rejects_bad_proofs(tmp_path: Path, proof: str) -> None:
    assert _check(tmp_path, proof) != 0


# subset_sat.py and verify_subset.py (CNF(S) for a structured subset S; solver runs only at
# tiny sizes here)


@pytest.mark.parametrize("a, n, r", [(17, 400, 1), (18, 500, 3), (23, 700, 1)])
def test_subset_cnf_is_the_full_cnf_restricted_to_s(a: int, n: int, r: int) -> None:
    s = [x for x in range(1, n + 1) if x == 1 or x % a == r or x % 11 == 0]
    full = list(sat_upper.clauses(a, n))
    var_int = lambda v: (abs(v) - 1) // 3 + 1  # noqa: E731
    inside = {cl for cl in full if all(var_int(v) in set(s) for v in cl)}
    sub = list(subset_sat.subset_clauses(a, s))
    assert len(sub) == len(set(sub)) == len(inside)
    assert set(sub) == inside


def test_structured_subset_matches_verify_subset() -> None:
    """The generator and verify_subset's own rebuild give the same CNF bytes."""
    for a in (17, 19):
        n = subset_sat.conjectured_value(a)
        s = subset_sat.structured_subset(a)
        cls = list(subset_sat.subset_clauses(a, s))
        sha = subset_sat.write_cnf(cls, 3 * s[-1], Path("/dev/null"))
        assert verify_subset.rebuild(a, n, 1) == (sha, len(cls), len(s))


def test_n_is_in_the_residue_class_one() -> None:
    for a in (17, 34, 35, 36, 50):
        assert subset_sat.conjectured_value(a) % a == 1


def test_solver_lrat_proof_is_checked(tmp_path: Path) -> None:
    """CaDiCaL's LRAT output through python-sat is accepted by check_lrat.py, and a
    corrupted copy is rejected."""
    v = lambda p, h: 3 * p + h + 1  # noqa: E731  (4 pigeons, 3 holes)
    cls = [tuple(v(p, h) for h in range(3)) for p in range(4)]
    cls += [(-v(p, h), -v(q, h)) for h in range(3) for p in range(4) for q in range(p)]
    cnf, proof = tmp_path / "php.cnf", tmp_path / "php.lrat"
    subset_sat.write_cnf(cls, 12, cnf)
    assert subset_sat.solve_with_lrat(cls, 12, cnf, proof) is False
    run = lambda p: subprocess.run([sys.executable, str(CHECKER), str(cnf), str(p)],  # noqa: E731
                                   capture_output=True).returncode
    assert run(proof) == 0
    lines = proof.read_text().splitlines()
    adds = [i for i, line in enumerate(lines) if line.split()[1] != "d"]
    broken = lines[:]
    t = broken[adds[0]].split()
    z = t.index("0", 1)
    broken[adds[0]] = " ".join(t[:z + 1] + t[z + 2:])  # drop the first hint
    (tmp_path / "bad.lrat").write_text("\n".join(broken) + "\n")
    assert run(tmp_path / "bad.lrat") != 0


def test_verify_subset_accepts_recorded_small_runs(tmp_path: Path) -> None:
    """The full record (about 3 to 4 minutes) is checked by `conjecture-lab check`; here the
    runs with a <= 20 only."""
    record = json.loads(verify_subset.RECORDED.read_text())
    record["runs"] = [r for r in record["runs"] if r["a"] <= 20]
    assert record["runs"]
    small = tmp_path / "small.json"
    small.write_text(json.dumps(record))
    assert verify_subset.main([str(small)]) == 0
    record["runs"][0]["clauses"] += 3
    small.write_text(json.dumps(record))
    assert verify_subset.main([str(small)]) == 1


# lrat_check.c (second LRAT checker) and gen_subset.c (C generator for CNF(S)); compiled here
# with gcc, skipped where no C compiler is available

GCC = shutil.which("gcc") or shutil.which("cc")
needs_cc = pytest.mark.skipif(GCC is None, reason="no C compiler")


def _build(tmp_path: Path, stem: str) -> Path:
    exe = tmp_path / stem
    subprocess.run([GCC, "-O2", "-o", str(exe), str(Path(__file__).with_name(f"{stem}.c"))],
                   check=True)
    return exe


def _check_c(tmp_path: Path, cnf: str, proof: str) -> int:
    exe = tmp_path / "lrat_check"
    if not exe.exists():
        _build(tmp_path, "lrat_check")
    (tmp_path / "g.cnf").write_text(cnf)
    (tmp_path / "g.lrat").write_text(proof)
    return subprocess.run([str(exe), str(tmp_path / "g.cnf"), str(tmp_path / "g.lrat")],
                          capture_output=True).returncode


SQUARE = "p cnf 2 4\n1 2 0\n1 -2 0\n-1 2 0\n-1 -2 0\n"
CHAIN = "p cnf 3 4\n-1 2 0\n2 3 0\n2 -3 0\n-2 0\n"   # (1) follows by RAT on pivot 1


@needs_cc
@pytest.mark.parametrize("cnf, proof", [
    (SQUARE, "5 1 0 1 2 0\n6 0 5 3 4 0\n"),
    (SQUARE, "5 1 0 1 2 0\n5 d 1 2 0\n6 0 5 3 4 0\n"),
    (CHAIN, "5 1 0 -1 2 3 0\n6 0 4 2 3 0\n"),                       # one RAT group
    (SQUARE, "5 5 -1 -2 0 0\n6 -5 1 0 -5 0\n7 1 0 1 2 0\n8 0 7 3 4 0\n"),  # fresh pivot, tautology
])
def test_c_checker_accepts_good_proofs(tmp_path: Path, cnf: str, proof: str) -> None:
    assert _check_c(tmp_path, cnf, proof) == 0


@needs_cc
@pytest.mark.parametrize("cnf, proof", [
    (SQUARE, "5 1 0 1 0\n6 0 5 3 4 0\n"),             # no conflict for clause 5
    (SQUARE, "5 1 0 1 2 0\n6 0 5 3 0\n"),             # last hint unit, not falsified
    (SQUARE, "5 1 0 1 2 0\n"),                        # no empty clause
    (SQUARE, "5 1 0 1 2 0\n5 d 5 0\n6 0 5 3 4 0\n"),  # uses a deleted clause
    (SQUARE, "5 1 0 1 2 0\n5 0 5 3 4 0\n"),           # id not increasing
    (SQUARE, "5 1 -1 0 1 0\n6 0 1 2 3 0\n"),          # complementary literals
    (SQUARE, "5 1 0 1 2 0 7\n6 0 5 3 4 0\n"),         # trailing text
    (SQUARE, "5 1 0 1 2 0\n6 0 5 9 4 0\n"),           # hint to a clause that does not exist
    (SQUARE, "5 1 0 1 2 0\n6 0 4 5 3 0\n"),           # hints out of order: 4 not unit yet
    (SQUARE.replace("4\n", "5\n", 1), "5 1 0 1 2 0\n6 0 5 3 4 0\n"),  # header count wrong
    (CHAIN, "5 1 0 0\n6 0 4 2 3 0\n"),                # RAT group missing
    (CHAIN, "5 1 0 -1 2 0\n6 0 4 2 3 0\n"),           # RAT group without conflict
    (CHAIN, "5 1 0 -2 2 3 0\n6 0 4 2 3 0\n"),         # RAT group for a clause without -1
    (CHAIN, "5 1 0 -1 2 3 -1 2 3 0\n6 0 4 2 3 0\n"),  # repeated RAT group
])
def test_c_checker_rejects_bad_proofs(tmp_path: Path, cnf: str, proof: str) -> None:
    assert _check_c(tmp_path, cnf, proof) != 0


@needs_cc
def test_c_checker_on_solver_proof(tmp_path: Path) -> None:
    """CaDiCaL's LRAT through python-sat passes lrat_check.c; corrupted copies do not."""
    v = lambda p, h: 3 * p + h + 1  # noqa: E731  (4 pigeons, 3 holes)
    cls = [tuple(v(p, h) for h in range(3)) for p in range(4)]
    cls += [(-v(p, h), -v(q, h)) for h in range(3) for p in range(4) for q in range(p)]
    cnf, proof = tmp_path / "php.cnf", tmp_path / "php.lrat"
    subset_sat.write_cnf(cls, 12, cnf)
    assert subset_sat.solve_with_lrat(cls, 12, cnf, proof) is False
    exe = _build(tmp_path, "lrat_check")
    run = lambda p: subprocess.run([str(exe), str(cnf), str(p)],  # noqa: E731
                                   capture_output=True).returncode
    assert run(proof) == 0
    lines = proof.read_text().splitlines()
    adds = [i for i, line in enumerate(lines) if line.split()[1] != "d"]
    t = lines[adds[0]].split()
    z = t.index("0", 1)
    for broken_line in (" ".join(t[:z + 1] + t[z + 2:]),     # first hint dropped
                        " ".join([t[0]] + t[2:]),             # first literal dropped
                        " ".join([t[0], "0"] + t[z + 1:])):   # empty clause claimed early
        broken = lines[:]
        broken[adds[0]] = broken_line
        (tmp_path / "bad.lrat").write_text("\n".join(broken) + "\n")
        assert run(tmp_path / "bad.lrat") != 0


@needs_cc
@pytest.mark.parametrize("a, r", [(17, 1), (19, 1), (18, 3)])
def test_c_generator_matches_python(tmp_path: Path, a: int, r: int) -> None:
    exe = _build(tmp_path, "gen_subset")
    out = subprocess.run([str(exe), str(a), str(tmp_path / "c.cnf"), str(r)],
                         capture_output=True, text=True, check=True).stdout.split()
    s = subset_sat.structured_subset(a, r)
    cls = list(subset_sat.subset_clauses(a, s))
    subset_sat.write_cnf(cls, 3 * s[-1], tmp_path / "py.cnf")
    assert (tmp_path / "c.cnf").read_bytes() == (tmp_path / "py.cnf").read_bytes()
    assert list(map(int, out)) == [len(s), len(cls)]
