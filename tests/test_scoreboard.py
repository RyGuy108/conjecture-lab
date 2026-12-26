"""The scoreboard, the one-line results, docs/results.md, and the links of the repository's own pages."""

from __future__ import annotations

import dataclasses
import json
import re
from pathlib import Path
from urllib.parse import unquote

import pytest

from conjecture_lab import claims, manifest, records, scoreboard
from conjecture_lab.manifest import Problem
from conjecture_lab.scoreboard import IN_CI, LEAN, NO_CLAIM, PARTLY, REVIEWED, WAITING

REPO = Path(__file__).resolve().parents[1]


def problem(root: Path, slug: str = "demo", checks: tuple[str, ...] = (), proof: bool = False, **fields) -> Problem:
    path = root / "problems" / slug
    path.mkdir(parents=True, exist_ok=True)
    if proof:
        (path / "PROOF.md").write_text("x\n")
    if checks:
        (path / claims.CLAIMS).write_text("\n".join(
            f'[[claim]]\nid = "c{i}"\nkind = "range"\nstatement = "S to {i}"\nvalue = "{i}"\nmethod = "exhaustive"\ncheck = "{check}"\n'
            'record = "r.json"\nverify = "verify.py"\nnovelty = "none"\nprevious_best = ""\nprevious_best_source = ""\n'
            for i, check in enumerate(checks)
        ))
    return Problem(**{"slug": slug, "path": path, "title": "Demo", "status": "partial"} | fields)


@pytest.mark.parametrize(
    ("made", "badge"),
    [
        ({"lean_theorems": ("T",), "proof": True}, LEAN),
        ({"proof": True, "reviewed_commit": "a" * 40, "checks": ("off-ci",)}, REVIEWED),
        ({"proof": True, "checks": ("ci",)}, WAITING),
        ({"checks": ("ci", "ci-scheduled", "ci-own-checker")}, IN_CI),
        ({"checks": ("ci", "off-ci")}, PARTLY),
        ({"claims": "pending"}, PARTLY),
        ({"checks": ("ci",), "status": "open"}, NO_CLAIM),
        ({"checks": ("ci",), "status": "withdrawn"}, NO_CLAIM),
    ],
)
def test_each_problem_has_one_tier(tmp_path: Path, made: dict, badge: str) -> None:
    assert scoreboard.tier(problem(tmp_path, **made)) == badge


def test_the_scoreboard_counts_problems_claims_and_stored_proofs(tmp_path: Path) -> None:
    problems = [
        problem(tmp_path, "a", ("ci", "off-ci")),
        problem(tmp_path, "b", ("ci",)),
        problem(tmp_path, "c", status="open"),
        problem(tmp_path, "d", ("unchecked",)),
    ]
    (tmp_path / "proofs").mkdir()
    (tmp_path / "proofs/manifest.json").write_text(json.dumps({"proofs": [{}, {}]}))
    text = scoreboard.scoreboard(tmp_path, problems)
    assert "| **Problems** (3 partial · 1 open · 0 proved · 0 disproved · 0 withdrawn) | **4** |" in text
    rows = [int(n) for n in re.findall(r"^\| \S+ [^|]*\| (\d+) \|$", text, re.MULTILINE)]
    assert len(rows) == len(scoreboard.TIERS) and sum(rows) == 4
    assert "**4 single claims**. A script in CI checks 2 of them, 1 were checked by program outside CI, 0 rest on" in text
    assert "for 1 there is computational evidence only" in text and "verifies 2 stored SAT proofs" in text
    assert "No problem is marked" in text and "No claim is called new" in text


def test_summaries_are_short_present_and_never_say_new(tmp_path: Path) -> None:
    good = problem(tmp_path, summary="a(3) = 5.", area="numbers")
    assert scoreboard.check_summaries([good, problem(tmp_path, "o", status="open")]) == []

    def errors(**change: str) -> str:
        return "\n".join(scoreboard.check_summaries([dataclasses.replace(good, **change)]))

    assert "needs `summary`" in errors(summary="") and "needs `summary`" in errors(area="")
    assert "`area` must be one of" in errors(area="maths")
    assert "more than 240" in errors(summary="x" * 241)
    assert "says 'new'" in errors(summary="A new bound.")
    assert errors(summary="Not a new bound.") == ""


def test_a_featured_result_carries_the_badge_of_its_problem(tmp_path: Path) -> None:
    demo = problem(tmp_path, checks=("ci",))
    page = "## Featured results\n\n- {} **X.** It holds.\n  [Result](problems/{}/)\n\n## Results\n\n- not featured\n"
    assert scoreboard.check_featured(page.format(IN_CI, "demo"), [demo]) == []
    assert f"needs the badge {IN_CI}" in scoreboard.check_featured(page.format(REVIEWED, "demo"), [demo])[0]
    assert "links no problem folder" in scoreboard.check_featured(page.format(IN_CI, "gone"), [demo])[0]


def test_results_page_shows_the_claim_as_text(tmp_path: Path) -> None:
    page = scoreboard.results_page([problem(tmp_path, claim="n = m*P^e, `x`_1 | <b>")], lambda p: "")
    assert r"n = m\*P^e, \`x\`\_1 \| \<b\>" in page


def test_every_problem_is_in_one_table_of_the_readme() -> None:
    problems = manifest.load(REPO)
    tables = scoreboard.problem_tables(problems)
    slugs = re.findall(r"^\| \S+ \| \[.*?\]\(problems/(\w+)/\) \|", tables, re.MULTILINE)
    assert sorted(slugs) == [p.slug for p in problems]
    assert tables.count("](problems/") == len(problems)


def _anchors(page: str) -> set[str]:
    """GitHub's anchors of the headings, without the numbers it adds to repeated ones."""
    found = set()
    for heading in re.findall(r"^#{1,6} (.+)$", re.sub(r"```.*?```", "", page, flags=re.DOTALL), re.MULTILINE):
        found.add(re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-"))
    return found


@pytest.mark.parametrize("name", [records.README, scoreboard.RESULTS])
def test_relative_links_lead_somewhere(name: str) -> None:
    page = REPO / name
    text = re.sub(r"```.*?```", "", page.read_text(encoding="utf-8"), flags=re.DOTALL)
    links = [x for x in re.findall(r"\]\(([^)\s]+)\)", text) if not x.startswith(("http://", "https://"))]
    assert links
    broken = []
    for link in links:
        path, _, anchor = link.partition("#")
        target = (page.parent / unquote(path)).resolve() if path else page
        if not target.exists() or (anchor and anchor not in _anchors(target.read_text(encoding="utf-8"))):
            broken.append(link)
    assert broken == []
