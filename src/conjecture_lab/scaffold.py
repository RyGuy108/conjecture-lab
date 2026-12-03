"""Create a problem folder (and optionally a Lean module) from templates/."""

from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

from conjecture_lab.records import LEAN_PROBLEM_PREFIX, SLUG_RE, lean_module_path

_PLACEHOLDER_RE = re.compile(r"\{\{(\w+)\}\}")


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
    """Render templates/problem/ into problems/<slug>/; with_lean also renders the Lean module."""
    if not SLUG_RE.match(slug):
        raise ScaffoldError(f"slug must match {SLUG_RE.pattern} (it is also a Python package name)")
    target = root / "problems" / slug
    if target.exists():
        raise ScaffoldError(f"{target.relative_to(root)} already exists")
    module = LEAN_PROBLEM_PREFIX + module_name(slug)
    lean_file = lean_module_path(root, module)
    if with_lean and lean_file.exists():
        raise ScaffoldError(f"{lean_file.relative_to(root)} already exists")

    values = {
        "slug": slug,
        "title": title,
        "field": field,
        "date": (today or dt.date.today()).isoformat(),
        "lean_module": module if with_lean else "",
        "lean_namespace": module,
    }
    rendered = {
        target / template.name.removesuffix(".tmpl"): _render(template, values)
        for template in sorted((root / "templates" / "problem").glob("*.tmpl"))
    }
    if with_lean:
        rendered[lean_file] = _render(root / "templates" / "Problem.lean.tmpl", values)

    for path, text in rendered.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return list(rendered)
