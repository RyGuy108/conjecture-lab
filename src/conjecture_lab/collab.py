"""COLLAB.md: the claims board shared by every account, and the overlap check across branches.

Two accounts (or more) cannot see each other's chats, so the repo coordinates them. Each
problem has one row on the board. An account claims a problem on its own branch before
working on it, and frees it in the PR that finishes the work. `overlaps` reads every remote
branch and reports a problem that two branches claim or that a branch changes without a
claim, which is how two accounts find out they are about to duplicate work.
"""

from __future__ import annotations

import datetime as dt
import re
import subprocess
from dataclasses import dataclass, replace
from pathlib import Path

from conjecture_lab.manifest import Problem

COLLAB = "COLLAB.md"
BOARD_HEADING = "## Claims board"
FREE = "free"
COLUMNS = ("Problem", "Status", "Claimed by", "Branch", "Since")
MAIN = "main"
_ROW_RE = re.compile(r"^\|(.*)\|\s*$")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class CollabError(Exception):
    """COLLAB.md has no readable claims board."""


@dataclass(frozen=True)
class Row:
    problem: str
    status: str
    claimed_by: str = FREE
    branch: str = ""
    since: str = ""

    @property
    def free(self) -> bool:
        return self.claimed_by == FREE

    def cells(self) -> tuple[str, ...]:
        return (self.problem, self.status, self.claimed_by, self.branch, self.since)


def _board_span(lines: list[str]) -> tuple[int, int]:
    """Line indexes [start, end) of the board's table, header and separator included."""
    try:
        heading = next(i for i, line in enumerate(lines) if line.strip() == BOARD_HEADING)
    except StopIteration:
        raise CollabError(f"{COLLAB} has no '{BOARD_HEADING}' section") from None
    start = next((i for i in range(heading + 1, len(lines)) if lines[i].startswith("|")), None)
    if start is None:
        raise CollabError(f"{COLLAB}: the claims board has no table")
    end = start
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    return start, end


def parse_board(text: str) -> list[Row]:
    lines = text.splitlines()
    start, end = _board_span(lines)
    header = [c.strip() for c in _ROW_RE.match(lines[start]).group(1).split("|")]
    if tuple(header) != COLUMNS:
        raise CollabError(f"{COLLAB}: claims board columns must be {' | '.join(COLUMNS)}")
    rows = []
    for line in lines[start + 2 : end]:
        cells = [c.strip() for c in _ROW_RE.match(line).group(1).split("|")]
        if len(cells) != len(COLUMNS):
            raise CollabError(f"{COLLAB}: board row has {len(cells)} cells: {line.strip()}")
        rows.append(Row(*cells))
    return rows


def render_board(text: str, rows: list[Row]) -> str:
    lines = text.splitlines()
    start, end = _board_span(lines)
    def line(cells) -> str:
        return "|" + "|".join(f" {c} " if c else " " for c in cells) + "|"

    table = [line(COLUMNS), line("---" for _ in COLUMNS)] + [line(r.cells()) for r in rows]
    out = lines[:start] + table + lines[end:]
    return "\n".join(out) + ("\n" if text.endswith("\n") else "")


def load(root: Path) -> list[Row] | None:
    path = root / COLLAB
    if not path.is_file():
        return None
    return parse_board(path.read_text(encoding="utf-8"))


def check_board(root: Path, problems: list[Problem]) -> list[str]:
    """The board lists every problem once, with its current status and a complete claim."""
    try:
        rows = load(root)
    except CollabError as exc:
        return [str(exc)]
    if rows is None:
        return []
    errors: list[str] = []
    by_slug: dict[str, Row] = {}
    for row in rows:
        if row.problem in by_slug:
            errors.append(f"{COLLAB}: {row.problem} has more than one row on the claims board")
        by_slug[row.problem] = row
    sync = "run `conjecture-lab status --write`"
    for problem in problems:
        row = by_slug.get(problem.slug)
        if row is None:
            errors.append(f"{COLLAB}: {problem.slug} is missing from the claims board; {sync}")
        elif row.status != problem.status:
            errors.append(
                f"{COLLAB}: {problem.slug} shows status {row.status!r} on the claims board "
                f"but {problem.status!r} in status.toml; {sync}"
            )
    listed = {p.slug for p in problems}
    for slug in sorted(set(by_slug) - listed):
        errors.append(f"{COLLAB}: claims board lists {slug}, which is not in status.toml")
    for row in rows:
        if row.free and (row.branch or row.since):
            errors.append(f"{COLLAB}: {row.problem} is free but still names a branch or date")
        if not row.free and not (row.branch and _DATE_RE.match(row.since)):
            errors.append(
                f"{COLLAB}: {row.problem} is claimed by {row.claimed_by} without a branch "
                "and a YYYY-MM-DD date"
            )
    return errors


def sync_board(root: Path, problems: list[Problem]) -> bool:
    """Bring the board's Status column and rows in line with status.toml. New problems are
    added free; rows for removed problems are dropped. Returns whether COLLAB.md changed."""
    path = root / COLLAB
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    old = {row.problem: row for row in parse_board(text)}
    rows = [replace(old.get(p.slug, Row(p.slug, p.status)), status=p.status) for p in problems]
    updated = render_board(text, rows)
    if updated != text:
        path.write_text(updated, encoding="utf-8")
        return True
    return False


def set_claim(root: Path, slug: str, account: str, branch: str, today: dt.date) -> None:
    _update_row(root, slug, lambda row: _claimed(row, account, branch, today))


def release(root: Path, slug: str) -> None:
    _update_row(root, slug, lambda row: replace(row, claimed_by=FREE, branch="", since=""))


def _claimed(row: Row, account: str, branch: str, today: dt.date) -> Row:
    account = account.strip()
    if not account or account == FREE or "|" in account or "|" in branch:
        raise CollabError("give an account name (not 'free', no '|') and a branch")
    if not row.free and row.claimed_by != account:
        raise CollabError(
            f"{row.problem} is already claimed by {row.claimed_by} on {row.branch} since {row.since}"
        )
    return replace(row, claimed_by=account, branch=branch, since=today.isoformat())


def _update_row(root: Path, slug: str, change) -> None:
    path = root / COLLAB
    if not path.is_file():
        raise CollabError(f"no {COLLAB} in {root}")
    text = path.read_text(encoding="utf-8")
    rows = parse_board(text)
    if slug not in {r.problem for r in rows}:
        raise CollabError(f"{slug} is not on the claims board; run `conjecture-lab status --write`")
    rows = [change(r) if r.problem == slug else r for r in rows]
    path.write_text(render_board(text, rows), encoding="utf-8")


# Overlap check across branches -------------------------------------------------------------


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def current_branch(root: Path) -> str:
    out = _git(root, "rev-parse", "--abbrev-ref", "HEAD")
    return out.stdout.strip() if out.returncode == 0 else ""


def remote_branches(root: Path, remote: str = "origin") -> list[str]:
    out = _git(root, "for-each-ref", "--format=%(refname:short)", f"refs/remotes/{remote}/")
    names = [line.strip() for line in out.stdout.splitlines() if line.strip()]
    return sorted(n for n in names if n not in (f"{remote}/HEAD", f"{remote}/{MAIN}", remote))


def touched_problems(root: Path, base: str, branch: str) -> set[str]:
    """Problem folders a branch changes relative to its merge base with `base`."""
    out = _git(root, "diff", "--name-only", f"{base}...{branch}", "--", "problems/")
    return {line.split("/")[1] for line in out.stdout.splitlines() if line.count("/") >= 2}


def board_at(root: Path, ref: str) -> list[Row]:
    out = _git(root, "show", f"{ref}:{COLLAB}")
    if out.returncode != 0:
        return []
    try:
        return parse_board(out.stdout)
    except CollabError:
        return []


def overlaps(root: Path, remote: str = "origin", fetch: bool = True) -> list[str]:
    """Warnings for work two accounts might duplicate: a problem claimed on two branches,
    or changed on a branch that holds no claim for it (and is not claimed there on main)."""
    if fetch:
        _git(root, "fetch", "--quiet", "--prune", remote)
    base = f"{remote}/{MAIN}"
    if _git(root, "rev-parse", "--verify", "--quiet", base).returncode != 0:
        return [f"no {base}; fetch the remote first"]
    main_claims = {r.problem: r for r in board_at(root, base) if not r.free}
    claims: dict[str, set[str]] = {slug: {row.branch} for slug, row in main_claims.items()}
    touched: dict[str, set[str]] = {}
    for ref in remote_branches(root, remote):
        branch = ref.split("/", 1)[1]
        merged = _git(root, "merge-base", "--is-ancestor", ref, base).returncode == 0
        if merged:
            continue
        for row in board_at(root, ref):
            if not row.free and main_claims.get(row.problem) != row:
                claims.setdefault(row.problem, set()).add(row.branch or branch)
        for slug in touched_problems(root, base, ref):
            touched.setdefault(slug, set()).add(branch)
    warnings = []
    for slug in sorted(claims):
        if len(claims[slug]) > 1:
            warnings.append(f"{slug}: claimed on more than one branch: {', '.join(sorted(claims[slug]))}")
    for slug in sorted(touched):
        unclaimed = sorted(touched[slug] - claims.get(slug, set()))
        if unclaimed:
            warnings.append(f"{slug}: changed on {', '.join(unclaimed)} without a claim")
        if len(touched[slug]) > 1:
            warnings.append(f"{slug}: changed on more than one branch: {', '.join(sorted(touched[slug]))}")
    return warnings
