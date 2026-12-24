"""Tests for problems/quadratic_vdw_four_colour: the recorded values are what the SAT search
finds, and verify.py's distance set and exhaustive colouring search agree with brute force and
with the SAT solver on small cases."""

from __future__ import annotations

import itertools
import json
import math
import random
from pathlib import Path

import pytest

from conjecture_lab import claims
from problems.quadratic_vdw_four_colour import make_claims, search, verify


def recorded(name: str) -> dict[tuple[int, int], int]:
    entries = json.loads(verify.RECORDED.with_name(name).read_text())["entries"]
    return {(x["e"], x["f"]): x["W"] for x in entries}


def test_verify_accepts_recorded_result(capsys: pytest.CaptureFixture[str]) -> None:
    """It also prints the statement of each claim on this record, and no other claim."""
    assert verify.main([]) == 0
    printed = {x for x in capsys.readouterr().out.splitlines() if x.startswith("CLAIM: ")}
    listed = claims.parse(verify.RECORDED.with_name("claims.toml"))
    assert printed == {f"CLAIM: {c.in_words()}" for c in listed if c.record == "result.json"}


def test_claims_file_is_what_make_claims_writes() -> None:
    assert verify.RECORDED.with_name("claims.toml").read_text() == make_claims.claims_toml()
    assert not set(recorded("result.json")) & set(recorded("result_slow.json"))


@pytest.mark.parametrize("step", [1, -1])
def test_a_wrong_value_is_refused_before_any_search(
    step: int, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The colouring no longer has length W - 1, so no search may start."""
    monkeypatch.setattr(verify, "colourable", lambda *_: pytest.fail("searched"))
    record = json.loads(verify.RECORDED.read_text())
    record["entries"][-1]["W"] += step
    (tmp_path / "wrong.json").write_text(json.dumps(record))
    assert verify.main([str(tmp_path / "wrong.json")]) == 1


def test_proposition_2_9() -> None:
    """W(x^2 + fx; 4) = 2 W(2x^2 + fx; 4) - 1 for odd f (arXiv:2611.14913), wherever both stand."""
    w = recorded("result.json")
    pairs = [f for e, f in w if e == 1 and f % 2 and (2, f) in w]
    assert pairs == [1, 7, 9, 3, 5, 11]
    assert all(w[1, f] == 2 * w[2, f] - 1 for f in pairs)


def test_values_respect_the_published_general_bound() -> None:
    w = recorded("result.json") | recorded("result_slow.json")
    assert all(v <= make_claims.general_bound(e, f)[0] for (e, f), v in w.items() if f)


def test_recorded_result_is_what_the_search_finds() -> None:
    assert json.loads(verify.RECORDED.read_text()) == search.record()


def test_definition_reproduces_table_1() -> None:
    table_1 = {(1, 1): 97, (2, 1): 49, (3, 1): 33, (2, 7): 25, (1, 7): 49, (2, 9): 29,
               (1, 9): 57, (3, 7): 41, (3, 11): 17}
    assert all(recorded("result.json")[k] == v for k, v in table_1.items())


@pytest.mark.parametrize("seed", range(30))
def test_distance_sets_agree(seed: int) -> None:
    rng = random.Random(seed)
    e, f, n = rng.randint(1, 5), rng.randint(-12, 12), rng.randint(1, 150)
    assert verify.distance_set(e, f, n) == search.differences(e, f, n)


def test_negative_d_contributes() -> None:
    """d = -1 gives |1 - 2| = 1 for x^2 + 2x; d >= 1 alone would miss it."""
    assert verify.in_d(1, 2, 1) and not verify.in_d(1, 2, 2) and verify.in_d(1, 2, 3)


def brute_colourable(n: int, dists: list[int], k: int) -> bool:
    return any(
        all(c[u] != c[u + g] for u in range(n) for g in dists if u + g < n)
        for c in itertools.product(range(k), repeat=n)
    )


@pytest.mark.parametrize("seed", range(60))
def test_backtracking_matches_brute_force(seed: int) -> None:
    rng = random.Random(seed)
    k = rng.choice([2, 3])
    n = rng.randint(1, 10 if k == 2 else 8)
    dists = sorted(rng.sample(range(1, 10), rng.randint(1, 4)))
    assert verify.colourable(n, dists, k)[0] == brute_colourable(n, dists, k)


@pytest.mark.parametrize("seed", range(40))
def test_backtracking_matches_sat(seed: int) -> None:
    rng = random.Random(1000 + seed)
    e, f = rng.randint(1, 3), rng.randint(1, 12)
    n = rng.randint(10, 60)
    dists = search.differences(e, f, n)
    assert verify.colourable(n, dists)[0] == (search.sat_colouring(n, dists) is not None)


@pytest.mark.parametrize("seed", range(20))
def test_sign_of_f_does_not_matter(seed: int) -> None:
    """D(e x^2 - f x) = D(e x^2 + f x) (replace d by -d), so the sweep takes f >= 0."""
    rng = random.Random(2000 + seed)
    e, f, n = rng.randint(1, 9), rng.randint(0, 14), rng.randint(1, 300)
    assert verify.distance_set(e, -f, n) == verify.distance_set(e, f, n)


@pytest.mark.parametrize("e,f,k", [(1, 2, 2), (2, 3, 2), (1, 0, 3), (2, 1, 3)])
def test_scaling(e: int, f: int, k: int) -> None:
    """W(k P; 4) = k (W(P; 4) - 1) + 1, so coprime (e, f) suffice; checked by SAT on small k."""
    base, _ = search.find_w(e, f)
    assert search.find_w(k * e, k * f)[0] == k * (base - 1) + 1


def test_sweep_pairs_are_coprime_and_not_in_table_1() -> None:
    table_1 = {(e, f) for e, f, src in search.POLYNOMIALS if src == search.TABLE_1}
    sweep = {(e, f) for e, f, src in search.POLYNOMIALS if src in (search.SWEEP, search.HALF)}
    assert len(sweep) == 26 and len(table_1) == 9 and not sweep & table_1
    assert all(math.gcd(e, f) == 1 and f >= 1 and e + f <= 14 for e, f in sweep)
