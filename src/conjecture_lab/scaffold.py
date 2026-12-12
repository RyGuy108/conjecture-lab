"""Create a problem (folder, status.toml entry, optional Lean files) and freeze its statement."""

from __future__ import annotations

import dataclasses
import datetime as dt
import re
from pathlib import Path

from conjecture_lab import manifest
from conjecture_lab.manifest import LEAN_CHALLENGE_PREFIX, LEAN_PROBLEM_PREFIX, module_path
from conjecture_lab.records import SLUG_RE

_PLACEHOLDER_RE = re.compile(r"\{\{(\w+)\}\}")
# Block comments (doc comments included) and line comments; nesting is rare in challenges.
_LEAN_COMMENT_RE = re.compile(r"/-.*?-/|--[^\n]*", re.DOTALL)


class ScaffoldError(Exception):
    pass


def module_name(slug: str) -> str:
    """`schur_number_two` -> `SchurNumberTwo`."""
    return "".join(part.capitalize() for part in slug.split("_") if part)


def _render(template: Path, values: dict[str, str]) -> str:
    def substitute(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in values:
            raise ScaffoldError(f"{template.name}: unknown placeholder {{{{{key}}}}}")
        return values[key]

    return _PLACEHOLDER_RE.sub(substitute, template.read_text(encoding="utf-8"))


def new_problem(
    root: Path,
    slug: str,
    title: str,
    field: str = "math",
    with_lean: bool = False,
    today: dt.date | None = None,
) -> list[Path]:
    """Render templates/problem/ into problems/<slug>/ and add an open entry to status.toml.

    with_lean also renders the challenge (the statement to freeze) and the proof module.
    """
    if not SLUG_RE.match(slug):
        raise ScaffoldError(f"slug must match {SLUG_RE.pattern} (it is also a Python package name)")
    try:
        problems = manifest.load(root)
    except manifest.ManifestError as exc:
        raise ScaffoldError(str(exc)) from exc
    target = root / "problems" / slug
    if target.exists() or any(p.slug == slug for p in problems):
        raise ScaffoldError(f"problems/{slug} already exists")
    module = LEAN_PROBLEM_PREFIX + module_name(slug)
    challenge = LEAN_CHALLENGE_PREFIX + module_name(slug)
    lean_file, challenge_file = module_path(root, module), module_path(root, challenge)
    if with_lean:
        for path in (lean_file, challenge_file):
            if path.exists():
                raise ScaffoldError(f"{path.relative_to(root)} already exists")

    values = {
        "slug": slug,
        "title": title,
        "field": field,
        "date": (today or dt.date.today()).isoformat(),
        "lean_module": module,
        "challenge_module": challenge,
    }
    rendered = {
        target / template.name.removesuffix(".tmpl"): _render(template, values)
        for template in sorted((root / "templates" / "problem").glob("*.tmpl"))
    }
    if with_lean:
        rendered[challenge_file] = _render(root / "templates" / "Challenge.lean.tmpl", values)
        rendered[lean_file] = _render(root / "templates" / "Problem.lean.tmpl", values)

    for path, text in rendered.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    entry = manifest.Problem(
        slug=slug,
        path=target,
        title=title,
        status="open",
        lean_module=module if with_lean else "",
        challenge=challenge_file.relative_to(root).as_posix() if with_lean else "",
    )
    manifest.write(root, [*problems, entry])
    return [*rendered, root / manifest.MANIFEST]


def freeze(root: Path, slug: str) -> str:
    """Pin the problem's challenge file by SHA-256 in status.toml; returns the hash.

    Freezing is a one-way step: once the hash is set, `conjecture-lab check` rejects any
    change to the file, and this command refuses to re-pin it.
    """
    problems = manifest.load(root)
    problem = next((p for p in problems if p.slug == slug), None)
    if problem is None:
        raise ScaffoldError(f"{slug} is not in {manifest.MANIFEST}")
    if not problem.challenge:
        raise ScaffoldError(f"{slug} has no challenge to freeze")
    path = root / problem.challenge
    if not path.is_file():
        raise ScaffoldError(f"{problem.challenge} does not exist")
    if problem.challenge_sha256:
        raise ScaffoldError(
            f"{problem.challenge} is already frozen; a frozen statement does not change"
        )
    code = _LEAN_COMMENT_RE.sub(" ", path.read_text(encoding="utf-8"))
    if re.search(r"\bsorry\b", code):
        raise ScaffoldError(f"{problem.challenge} still has `sorry`; state the claim first")
    digest = manifest.sha256_file(path)
    updated = [dataclasses.replace(p, challenge_sha256=digest) if p.slug == slug else p for p in problems]
    manifest.write(root, updated)
    return digest
