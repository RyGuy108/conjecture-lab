"""Tests for problems/kwong_definite_solutions."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.kwong_definite_solutions import check_lemmas, search, verify, verify_chain

HERE = Path(__file__).parent
SCRIPTS = {"verify": verify, "verify_chain": verify_chain}


def controls(kind: str) -> list[Path]:
    return [path for stem in SCRIPTS for path in sorted((HERE / "controls" / stem / kind).glob("*.json"))]


def run(path: Path) -> int:
    return SCRIPTS[path.parents[1].name].main([str(path)])


@pytest.mark.parametrize("script", SCRIPTS.values(), ids=list(SCRIPTS))
def test_recorded_result(script: object) -> None:
    assert script.main([]) == 0


@pytest.mark.parametrize("path", controls("good"), ids=lambda p: f"{p.parents[1].name}-{p.stem}")
def test_good_controls(path: Path) -> None:
    assert run(path) == 0


@pytest.mark.parametrize("path", controls("bad"), ids=lambda p: f"{p.parents[1].name}-{p.stem}")
def test_bad_controls(path: Path) -> None:
    assert run(path) == 1


def test_the_two_certificates_cover_all_orders() -> None:
    last = json.loads((HERE / "result.json").read_text())["zeros"][-1][0]
    chain = json.loads((HERE / "chain.json").read_text())
    orders = [n for n, _ in chain["radii"]]
    assert orders == list(range(last + 1, chain["uniform"]["from"]))


def test_search_writes_the_records(tmp_path: Path) -> None:
    result, chain = tmp_path / "result.json", tmp_path / "chain.json"
    assert search.main([str(result), str(chain)]) == 0
    assert json.loads(result.read_text()) == json.loads((HERE / "result.json").read_text())
    assert json.loads(chain.read_text()) == json.loads((HERE / "chain.json").read_text())


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0
