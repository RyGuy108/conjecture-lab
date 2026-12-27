"""The generated parts of README.md, and docs/results.md: how strongly each result is checked, the counts,
a table with one line per problem, and the page with each full claim. All of it comes from status.toml, the claim
files and proofs/manifest.json, so `conjecture-lab check` fails when a count or a line is out of date."""

from __future__ import annotations

import json
import re
from collections import Counter
from collections.abc import Callable
from pathlib import Path

from conjecture_lab import claims, proofs, review
from conjecture_lab.manifest import MANIFEST, STATUSES, Problem

RESULTS = "docs/results.md"
SUMMARY_LIMIT = 240  # characters; the exact claim stands in RESULTS
# `area` in status.toml, in the order of the README.
AREAS = {
    "graphs": "Graphs",
    "ramsey": "Ramsey and Schur-type numbers",
    "designs": "Codes, designs and set systems",
    "geometry": "Discrete geometry and lattices",
    "spherical": "Spherical designs",
    "numbers": "Number theory and integer sequences",
    "matrices": "Matrices and linear algebra",
    "physics": "Mathematical physics and dynamics",
    "computation": "Algorithms and small machines",
}
_NO_AREA = "Not sorted yet"

# How a problem's result is checked, strongest first. Each problem is counted once, in the first tier that fits.
LEAN, REVIEWED, WAITING, IN_CI, PARTLY, NO_CLAIM = "✅", "🟢", "🟡", "🔵", "⚪", "⬜"
TIERS = {
    LEAN: "Lean 4 proof of the frozen statement, replayed by the kernel",
    REVIEWED: "Written proof, reviewed for correctness by a different model or a person",
    WAITING: "Written proof, waiting for a review of its current text",
    IN_CI: "Computation or explicit construction, every recorded claim checked by a script in CI",
    PARTLY: "Computation or explicit construction, some claims not checked in CI",
    NO_CLAIM: "Open or withdrawn",
}
_CI = ("ci", "ci-scheduled", "ci-own-checker")
_FEATURED = re.compile(r"^## Featured results[ \t]*$(.*?)(?=^## |\Z)", re.DOTALL | re.MULTILINE)


def _claims(problem: Problem) -> list[claims.Claim]:
    try:
        return claims.load(problem) or []
    except claims.ClaimsError:
        return []  # reported by claims.check_problem


def tier(problem: Problem) -> str:
    if problem.status in ("open", "withdrawn"):
        return NO_CLAIM
    if problem.lean_theorems:
        return LEAN
    if (problem.path / review.PROOF).is_file():
        return REVIEWED if problem.reviewed_commit or problem.review else WAITING
    recorded = _claims(problem)
    return IN_CI if recorded and all(c.check in _CI for c in recorded) else PARTLY


def _count(number: int, noun: str) -> str:
    return f"{number} {noun}s are" if number > 1 else f"{'One' if number else 'No'} {noun} is"


def scoreboard(root: Path, problems: list[Problem]) -> str:
    by_status = Counter(p.status for p in problems)
    statuses = " · ".join(f"{by_status[s]} {s}" for s in sorted(STATUSES, key=lambda s: -by_status[s]))
    by_tier = Counter(tier(p) for p in problems)
    recorded = [c for p in problems for c in _claims(p)]
    in_ci = sum(c.check in _CI for c in recorded)
    written = sum(c.check not in _CI and c.method == "written-proof" for c in recorded)
    off_ci = sum(c.check == "off-ci" and c.method != "written-proof" for c in recorded)
    evidence = len(recorded) - in_ci - off_ci - written
    new = sum(c.novelty == "new-reviewed" for c in recorded)
    path = root / proofs.MANIFEST
    try:
        stored = json.loads(path.read_text(encoding="utf-8"))["proofs"] if path.is_file() else []
    except (ValueError, KeyError, TypeError):
        stored = []  # reported by proofs.check_manifest
    lines = [
        "| Metric | Count |",
        "| --- | ---: |",
        f"| **Problems** ({statuses}) | **{len(problems)}** |",
        *(f"| {badge} {label} | {by_tier[badge]} |" for badge, label in TIERS.items()),
        "",
        f"The claim files record **{len(recorded)} single claims**. A script in CI checks {in_ci} of them, "
        f"{off_ci} were checked by program outside CI, {written} rest on a written proof, and for {evidence} there is "
        "computational evidence only. CI also verifies "
        f"{len(stored)} stored SAT proofs with cake_lpr, the large ones weekly and when they change.",
        "",
        f"{_count(sum(p.settled for p in problems), 'problem')} "
        "marked `proved` or `disproved`: that takes a signed [review receipt](#review-receipts). "
        f"{_count(new, 'claim')} called new: that takes a separate "
        "[novelty review](#claim-files-and-novelty).",
    ]
    return "\n".join(lines)


def cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def problem_tables(problems: list[Problem]) -> str:
    """One table per area, the most strongly checked results first."""
    order = list(TIERS)
    parts = []
    for area, heading in [*AREAS.items(), ("", _NO_AREA)]:
        rows = sorted((order.index(tier(p)), p.slug, p) for p in problems if (p.area if p.area in AREAS else "") == area)
        if not rows:
            continue
        lines = [f"### {heading}", "", "| | Problem | Result |", "| --- | --- | --- |"]
        for rank, slug, p in rows:
            word = f"*{p.status.capitalize()}.* " if p.status != "partial" else ""
            full = f" [Details]({RESULTS}#{slug})" if p.claim else ""
            lines.append(f"| {order[rank]} | [{cell(p.title)}](problems/{slug}/) | {word}{cell(p.summary) or 'No result yet.'}{full} |")
        parts.append("\n".join(lines))
    return "\n\n".join(parts)


def _plain(text: str) -> str:
    """The text with every character that Markdown would read as markup escaped."""
    return re.sub(r"([\\`*_\[\]<>|~$#])", r"\\\1", text)


def results_page(problems: list[Problem], checks: Callable[[Problem], str]) -> str:
    """docs/results.md: each problem's claim, word for word from status.toml."""
    lines = [
        "# Every result in full",
        "",
        f"Generated from [`{MANIFEST}`](../{MANIFEST}) and the claim files by `uv run conjecture-lab status --write`; "
        "do not edit it by hand. The README has [one line per problem](../README.md#results).",
    ]
    for p in problems:
        badge = tier(p)
        reviewed = f"[receipt](../{p.review})" if p.review else f"at commit `{p.reviewed_commit[:12]}`" if p.reviewed_commit else "no reviewed commit on record; RESULT.md has any earlier notes"
        lines += [
            "", f"### {p.slug}", "",
            f"**[{_plain(p.title)}](../problems/{p.slug}/)**", "",
            f"- **Status:** {p.status}",
            f"- **Strength:** {badge} {TIERS[badge]}",
            f"- **Checks:** {checks(p) or 'none'}",
            f"- **Novelty:** {claims.novelty_label(p)}",
            f"- **Review:** {reviewed}",
            "", _plain(p.claim) or "No claim yet.",
        ]
    return "\n".join(lines) + "\n"


def check_summaries(problems: list[Problem]) -> list[str]:
    errors = []
    for p in problems:
        if p.area not in ("", *AREAS):
            errors.append(f"{p.slug}: `area` must be one of {', '.join(AREAS)}")
        if p.status != "open" and not (p.summary and p.area):
            errors.append(f"{p.slug}: status {p.status} needs `summary`, one short line for the README, and `area`")
        if len(p.summary) > SUMMARY_LIMIT:
            errors.append(f"{p.slug}: `summary` has {len(p.summary)} characters, more than {SUMMARY_LIMIT}; the full text is `claim`")
        word = claims.says_new(p.summary)
        if word and not any(c.novelty == "new-reviewed" for c in _claims(p)):
            errors.append(f"{p.slug}: `summary` says {word!r}, but no claim is new-reviewed (METHOD.md section 10)")
    return errors


def check_featured(readme: str, problems: list[Problem]) -> list[str]:
    """Each featured result carries the badge of its problem."""
    by_slug = {p.slug: p for p in problems}
    match = _FEATURED.search(readme)
    errors = []
    for line in re.findall(r"^- .*(?:\n  .*)*", match.group(1) if match else "", re.MULTILINE):
        slug = re.search(r"\(problems/(\w+)/", line)
        if not slug or slug.group(1) not in by_slug:
            errors.append(f"README.md: a featured result links no problem folder: {line[:60]!r}")
        elif (badge := tier(by_slug[slug.group(1)])) not in line:
            errors.append(f"README.md: the featured result {slug.group(1)} needs the badge {badge} ({TIERS[badge]})")
    return errors
