"""Has this target been worked on, or closed, before? `conjecture-lab new` asks before it makes a
folder: it compares the source of the new target with the source of every folder, here and on the
other branches, and with excluded.toml, the list of targets that earlier work has closed.
"""

from __future__ import annotations

import datetime as dt
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from conjecture_lab import collab
from conjecture_lab.manifest import Problem

EXCLUDED = "excluded.toml"
FORMS = "arXiv:<id>, doi:<doi>, OEIS:A<number>, erdos:<number> or an https address"

# Each way a source is written, and its one normal form. Order matters: an arXiv or OEIS address
# is read as that, not as an address, and an arXiv or Zenodo DOI as that record.
_SITE = r"(?:https?://)?(?:www\.)?"
_NUMBER = r"\d{4}\.\d{4,5}|[a-z-]+(?:\.[A-Z]{2})?/\d{7}"
_FORMS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(rf"(?i:arxiv[:.]\s?|{_SITE}arxiv\.org/(?:abs|pdf|html)/)({_NUMBER})(?:v\d+)?(?!\d)"), "arXiv:{}"),
    (re.compile(rf"(?i:{_SITE}zenodo\.org/records?/)(\d+)"), "doi:10.5281/zenodo.{}"),
    (re.compile(rf"(?i:doi:\s?|{_SITE}doi\.org/)(10\.\d{{4,9}}/[^\s\"<>`,;]+)"), "doi:{}"),
    (re.compile(rf"(?i:OEIS[:\s]\s?|{_SITE}oeis\.org/|\b)(A\d{{6}})(?!\d)"), "OEIS:{}"),
    (re.compile(rf"(?i:erdos:\s?|{_SITE}erdosproblems\.com/)(\d+)"), "erdos:{}"),
    (re.compile(r"https?://(?:www\.)?([^\s\"<>`,;]+)"), "https://{}"),
)
_ABBREVIATED = {
    "conj": "conjecture", "thm": "theorem", "q": "question", "prob": "problem", "sec": "section",
    "prop": "proposition", "cor": "corollary", "tab": "table", "eq": "equation",
}  # fmt: skip


class TargetError(Exception):
    """excluded.toml cannot be read, or a source is not written in a form that can be compared."""


def source_ids(text: str) -> set[str]:
    """Every source that the text names, in normal form."""
    found: set[str] = set()
    for pattern, form in _FORMS:
        def take(match: re.Match[str], form: str = form) -> str:
            name = match.group(1).partition("#")[0].rstrip(".)/")  # a place on a page is that page
            if form == "https://{}":  # the name of a site is the same in capitals; a path is not
                host, slash, path = name.partition("/")
                name = host.lower() + slash + path
            found.add(form.format(name.lower() if form == "doi:{}" else name))
            return " "

        text = pattern.sub(take, text)
    return found


def source_id(text: str) -> str:
    """One source as given on the command line."""
    found = source_ids(text.strip())
    if len(found) != 1:
        raise TargetError(f"cannot compare the source {text!r}; write it as {FORMS}")
    return found.pop()


def same_statement(a: str, b: str) -> bool:
    """`Conj. 3.10` is `Conjecture 3.10`; `Conjecture 3.1` is neither."""
    def words(text: str) -> list[str]:
        found = re.findall(r"[a-z]+|\d+(?:\.\d+)*", text.lower())
        return [_ABBREVIATED.get(word, word) for word in found]

    return words(a) == words(b)


def named_source(statement_md: str) -> str:
    """The Source entry of a STATEMENT.md: where the statement comes from, not everything it cites."""
    match = re.search(r"^- \*\*Source\b.*?(?=^- \*\*|^#|\Z)", statement_md, re.DOTALL | re.MULTILINE)
    return match.group(0) if match else ""


# excluded.toml --------------------------------------------------------------------------

_KEYS = {"id": str, "source": str, "statement": str, "what": str, "closed_by": str, "added": dt.date, "record": str}


@dataclass(frozen=True)
class Closed:
    id: str
    source: str  # as given to `new`: where the statement was posed
    statement: str  # its number there
    what: str  # what exactly is closed
    closed_by: str  # the earlier source that closed it, and whether it was reviewed or opened
    added: dt.date
    record: str  # the problem folder that says so


def load_excluded(root: Path) -> list[Closed]:
    path = root / EXCLUDED
    if not path.is_file():
        return []
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
        raise TargetError(f"{EXCLUDED} is not valid TOML: {exc}") from exc
    rows = data.get("target", [])
    if set(data) - {"target"} or not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise TargetError(f"{EXCLUDED} must hold [[target]] tables and nothing else")
    errors, closed = [], []
    for number, row in enumerate(rows, 1):
        label = f"{EXCLUDED} {row.get('id', f'entry {number}')}"
        found = [f"{label}: unknown key `{k}`" for k in sorted(set(row) - set(_KEYS))]
        found += [
            f"{label}: `{k}` must be a non-empty {kind.__name__}"
            for k, kind in _KEYS.items()
            if not isinstance(row.get(k), kind) or not str(row[k]).strip()
        ]
        if not found:
            try:
                closed.append(Closed(**{**row, "source": source_id(row["source"])}))
            except TargetError as exc:
                found.append(f"{label}: {exc}")
        errors += found
    ids = [c.id for c in closed]
    errors += [f"{EXCLUDED}: id {i!r} is used twice" for i in sorted({i for i in ids if ids.count(i) > 1})]
    if errors:
        raise TargetError("\n".join(errors))
    return closed


def check(root: Path, problems: list[Problem]) -> list[str]:
    """excluded.toml can be read and names folders that exist, and so do the sources in status.toml."""
    errors = []
    for problem in problems:
        for source in problem.source:
            try:
                if source_id(source) != source:
                    errors.append(f"{problem.slug}: write the source {source!r} as {source_id(source)!r}")
            except TargetError as exc:
                errors.append(f"{problem.slug}: {exc}")
        if bool(problem.source) != bool(problem.statement):
            errors.append(f"{problem.slug}: `source` and `statement` go together")
    try:
        closed = load_excluded(root)
    except TargetError as exc:
        return [*errors, *str(exc).splitlines()]
    slugs = {p.slug for p in problems}
    return errors + [
        f"{EXCLUDED} {c.id}: `record` names {c.record!r}, which is no problem folder" for c in closed if c.record not in slugs
    ]


# Repeats --------------------------------------------------------------------------------


@dataclass(frozen=True)
class Earlier:
    """A folder with a source in common with the new target."""

    name: str  # the slug, with the branch when it is not in this checkout
    shared: tuple[str, ...]
    statement: str


def _earlier(name: str, sources: set[str], named: set[str], statement: str) -> list[Earlier]:
    shared = tuple(sorted(sources & named))
    return [Earlier(name, shared, statement)] if shared else []


def sources_of(problem: Problem) -> set[str]:
    """The sources of a folder: those in status.toml, and those that its Source entry names."""
    path = problem.path / "STATEMENT.md"
    return set(problem.source) | (source_ids(named_source(path.read_text(encoding="utf-8"))) if path.is_file() else set())


def folders(problems: list[Problem], sources: set[str]) -> list[Earlier]:
    """The folders of this checkout whose statement comes from one of these sources."""
    found = []
    for problem in problems:
        found += _earlier(problem.slug, sources, sources_of(problem), problem.statement)
    return found


def without_source(problems: list[Problem]) -> list[str]:
    """Folders whose Source entry names no arXiv id, DOI, OEIS number or address."""
    paths = {p.slug: p.path / "STATEMENT.md" for p in problems if not p.source}
    return [s for s, path in paths.items() if path.is_file() and not source_ids(named_source(path.read_text(encoding="utf-8")))]


def on_branches(root: Path, sources: set[str], here: set[str], remote: str = "origin", fetch: bool = True) -> list[Earlier] | None:
    """The same for folders that exist only on another branch, or None when they cannot be read."""
    if fetch and collab._git(root, "fetch", "--quiet", "--prune", remote).returncode != 0:
        return None
    base = f"{remote}/{collab.MAIN}"
    if collab._git(root, "rev-parse", "--verify", "--quiet", base).returncode != 0:
        return None
    found, seen = [], set(here)
    for ref in [base, *collab.remote_branches(root, remote)]:
        if ref != base and collab._git(root, "merge-base", "--is-ancestor", ref, base).returncode == 0:
            continue
        listed = collab._git(root, "ls-tree", "-r", "--name-only", ref, "problems/").stdout.splitlines()
        for path in listed:
            slug = path.split("/")[1]
            if slug in seen or not path.endswith(f"{slug}/STATEMENT.md"):
                continue
            seen.add(slug)
            text = collab._git(root, "show", f"{ref}:{path}").stdout
            found += _earlier(f"{slug} ({ref})", sources, source_ids(named_source(text)), "")
    return found


def objections(
    sources: set[str], statement: str, earlier: list[Earlier], closed: list[Closed], differs: dict[str, str], reproduces: str
) -> list[str]:
    """Why the target may not be started. A folder from the same source needs a reason why this
    target is another one; a closed target may only be reproduced, on purpose."""
    errors = []
    for old in earlier:
        slug = old.name.split(" ")[0]
        shared = ", ".join(old.shared)
        if old.statement and same_statement(old.statement, statement):
            errors.append(f"{old.name} is about {old.statement} of {shared} too; work in that folder")
        elif not differs.get(slug):
            errors.append(f"{old.name} is from {shared} too; if this target is another one, add --differs {slug}=\"why\"")
    for old in closed:
        if old.source not in sources:
            continue
        if same_statement(old.statement, statement):
            if reproduces != old.id:
                errors.append(
                    f"closed ({EXCLUDED}, {old.id}): {old.what} Closed by {old.closed_by} "
                    f"Only to reproduce that on purpose, add --reproduces {old.id}"
                )
        elif not differs.get(old.id):
            errors.append(
                f"{old.statement} of {old.source} is closed ({EXCLUDED}, {old.id}): {old.what} "
                f"If this target is another one, add --differs {old.id}=\"why\""
            )
    names = {old.name.split(" ")[0] for old in earlier} | {c.id for c in closed}
    errors += [f"--differs names {name!r}, which shares no source with this target" for name in sorted(set(differs) - names)]
    if reproduces and reproduces not in {c.id for c in closed}:
        errors.append(f"--reproduces names {reproduces!r}, which is not in {EXCLUDED}")
    return errors
