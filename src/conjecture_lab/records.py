"""Problem records: the `problems/<slug>/` folders and the metadata block in RESULT.md."""

from __future__ import annotations

import ast
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

from conjecture_lab import lean

STATUSES = ("open", "partial", "proved", "disproved")
SETTLED = frozenset({"proved", "disproved"})
SLUG_RE = re.compile(r"^[a-z][a-z0-9_]*$")
LEAN_PROBLEM_PREFIX = "ConjectureLab.Problems."

# RESULT.md holds exactly one visible ```toml fenced block: the machine-readable record.
_METADATA_RE = re.compile(r"^```toml[ \t]*\n(.*?)^```", re.DOTALL | re.MULTILINE)
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
# Ways to load code without a plain import statement; a verify script has no need for them.
_DYNAMIC_IMPORT_MODULES = frozenset({"importlib", "runpy"})
_FIELDS: dict[str, type] = {
    "status": str,
    "verify": list,
    "lean_module": str,
    "lean_theorems": list,
    "reviewed_by": str,
}


class RecordError(Exception):
    """A problem folder whose RESULT.md cannot be read as a record."""


@dataclass(frozen=True)
class Problem:
    slug: str
    path: Path
    status: str
    verify: tuple[str, ...] = ()
    lean_module: str = ""
    lean_theorems: tuple[str, ...] = ()
    reviewed_by: str = ""

    @property
    def settled(self) -> bool:
        return self.status in SETTLED


def find_root(start: Path) -> Path:
    """The repository root: the nearest ancestor holding both lakefile.toml and problems/."""
    for directory in (start, *start.parents):
        if (directory / "lakefile.toml").is_file() and (directory / "problems").is_dir():
            return directory
    raise RecordError(f"no conjecture-lab root (lakefile.toml + problems/) above {start}")


def problem_dirs(root: Path) -> list[Path]:
    return sorted(
        p
        for p in (root / "problems").iterdir()
        if p.is_dir() and not p.name.startswith((".", "_"))
    )


def load_problem(path: Path) -> Problem:
    result = path / "RESULT.md"
    if not result.is_file():
        raise RecordError(f"{path.name}: missing RESULT.md")
    visible = _HTML_COMMENT_RE.sub("", result.read_text(encoding="utf-8"))
    blocks = _METADATA_RE.findall(visible)
    if len(blocks) != 1:
        raise RecordError(
            f"{path.name}: RESULT.md needs exactly one visible ```toml metadata block, "
            f"found {len(blocks)}"
        )
    try:
        data = tomllib.loads(blocks[0])
    except tomllib.TOMLDecodeError as exc:
        raise RecordError(f"{path.name}: RESULT.md metadata is not valid TOML: {exc}") from exc

    unknown = sorted(set(data) - set(_FIELDS))
    if unknown:
        raise RecordError(f"{path.name}: unknown RESULT.md metadata keys: {', '.join(unknown)}")
    for key, kind in _FIELDS.items():
        value = data.get(key)
        if value is None:
            continue
        if not isinstance(value, kind) or (
            kind is list and not all(isinstance(item, str) for item in value)
        ):
            expected = "a list of strings" if kind is list else "a string"
            raise RecordError(f"{path.name}: RESULT.md `{key}` must be {expected}")
    status = data.get("status")
    if status not in STATUSES:
        raise RecordError(
            f"{path.name}: RESULT.md status must be one of {', '.join(STATUSES)}, got {status!r}"
        )
    return Problem(
        slug=path.name,
        path=path,
        status=status,
        verify=tuple(data.get("verify", ())),
        lean_module=data.get("lean_module", ""),
        lean_theorems=tuple(data.get("lean_theorems", ())),
        reviewed_by=data.get("reviewed_by", "").strip(),
    )


def lean_module_path(root: Path, module: str) -> Path:
    return root.joinpath(*module.split(".")).with_suffix(".lean")


def check_problem(root: Path, problem: Problem) -> list[str]:
    """Structural rules for one record. Running the verify scripts is `run_verify`'s job."""
    name = problem.slug
    errors: list[str] = []
    if not SLUG_RE.match(name):
        errors.append(f"{name}: folder name must match {SLUG_RE.pattern}")
    if not (problem.path / "STATEMENT.md").is_file():
        errors.append(f"{name}: missing STATEMENT.md")

    for script in problem.verify:
        path = problem.path / script
        if Path(script).suffix != ".py" or path.parent != problem.path:
            errors.append(f"{name}: verify entry {script!r} must be a .py file in the problem folder")
        elif not path.is_file():
            errors.append(f"{name}: verify script {script} does not exist")
        else:
            errors.extend(f"{name}: {e}" for e in _verify_independence(path))

    if problem.lean_theorems and not problem.lean_module:
        errors.append(f"{name}: lean_theorems are listed but lean_module is empty")
    if problem.lean_module:
        if not problem.lean_module.startswith(LEAN_PROBLEM_PREFIX):
            errors.append(f"{name}: lean_module must live under {LEAN_PROBLEM_PREFIX}")
        elif not lean_module_path(root, problem.lean_module).is_file():
            errors.append(f"{name}: Lean module {problem.lean_module} has no source file")

    if problem.settled:
        if not problem.verify and not problem.lean_theorems:
            errors.append(
                f"{name}: status {problem.status} needs a verify script or Lean theorems that check it"
            )
        if not problem.reviewed_by:
            errors.append(f"{name}: status {problem.status} needs reviewed_by (a separate reviewer)")
    return errors


def _verify_independence(script: Path) -> list[str]:
    """A verify script must not import the search code it is meant to check.

    This catches imports of problem code by name; the reviewer still confirms independence.
    """
    siblings = {
        p.stem if p.is_file() else p.name
        for p in script.parent.iterdir()
        if p.suffix == ".py" or (p.is_dir() and p.name != "__pycache__")
    } - {script.stem}
    try:
        tree = ast.parse(script.read_text(encoding="utf-8"), filename=str(script))
    except SyntaxError as exc:
        return [f"{script.name} does not parse: {exc}"]
    imported: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                imported.append("." * node.level + (node.module or ""))
            elif node.module:
                imported.append(node.module)
    return [
        f"{script.name} imports {module!r}; verify scripts must re-check results without "
        "loading other code from problems/"
        for module in imported
        if module.startswith(".")
        or module.split(".")[0] in siblings | _DYNAMIC_IMPORT_MODULES | {"problems"}
    ]


def audit_lean(root: Path, problems: list[Problem], lake: str = "lake") -> list[str]:
    """A settled claim's Lean module: every declaration uses only the standard axioms, and
    every listed theorem is declared there."""
    targets = [p for p in problems if p.settled and p.lean_module]
    if not targets:
        return []
    try:
        report = lean.module_axioms(root, (p.lean_module for p in targets), lake=lake)
    except lean.LeanError as exc:
        return [str(exc)]
    errors: list[str] = []
    for problem in targets:
        declarations = report.get(problem.lean_module)
        if not declarations:
            errors.append(f"{problem.slug}: Lean reported no declarations in {problem.lean_module}")
            continue
        for name, axioms in sorted(declarations.items()):
            if extra := sorted(axioms - lean.STANDARD_AXIOMS):
                errors.append(f"{problem.slug}: {name} depends on {', '.join(extra)}")
        errors.extend(
            f"{problem.slug}: {theorem} is not declared in {problem.lean_module}"
            for theorem in problem.lean_theorems
            if theorem not in declarations
        )
    return errors


def run_verify(root: Path, problem: Problem) -> list[str]:
    """Run each verify script from the repo root; each must exit 0."""
    errors: list[str] = []
    for script in problem.verify:
        proc = subprocess.run(
            [sys.executable, str(problem.path / script)],
            cwd=root,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            output = (proc.stdout + proc.stderr).strip()
            errors.append(
                f"{problem.slug}: {script} exited {proc.returncode}" + (f"\n{output}" if output else "")
            )
    return errors
