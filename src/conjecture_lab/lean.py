"""Lean axiom audit: the axioms behind every declaration of a module, as the kernel sees them."""

from __future__ import annotations

import re
import subprocess
import tempfile
from collections.abc import Iterable
from pathlib import Path

# The axioms every Mathlib proof may use. Anything else (sorryAx, a custom `axiom`, the
# auxiliary axiom `native_decide` adds) means the kernel did not check the whole proof.
STANDARD_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})

_AXIOMS_TAG = "conjecture-lab-axioms"
_MISSING_TAG = "conjecture-lab-missing"
_LINE_RE = re.compile(
    rf"(?P<tag>{_AXIOMS_TAG}|{_MISSING_TAG})\t(?P<module>[^\t\n]+)"
    r"(?:\t(?P<name>[^\t\n]+)\t\[(?P<axioms>[^\]\n]*)\])?"
)

# Prints one line per constant defined in each module, private and auxiliary ones included.
_AUDIT_PROGRAM = """\
open Lean Elab Command in
#eval show CommandElabM Unit from do
  let env ← getEnv
  for mod in (MODULES : List Name) do
    let some idx := env.getModuleIdx? mod
      | IO.println s!"MISSING_TAG\\t{mod}"
    for name in env.header.moduleData[idx]!.constNames do
      let axioms ← collectAxioms name
      IO.println s!"AXIOMS_TAG\\t{mod}\\t{name}\\t{axioms.toList}"
"""


class LeanError(Exception):
    """Lean could not produce an axiom report."""


def audit_source(modules: list[str]) -> str:
    names = ", ".join(f"`{m}" for m in modules)
    program = (
        _AUDIT_PROGRAM.replace("MODULES", f"[{names}]")
        .replace("MISSING_TAG", _MISSING_TAG)
        .replace("AXIOMS_TAG", _AXIOMS_TAG)
    )
    return "".join(f"import {m}\n" for m in modules) + "import Lean\n\n" + program


def parse_audit(output: str) -> dict[str, dict[str, frozenset[str]]]:
    """module -> declaration -> axioms. A module Lean reports missing is left out."""
    report: dict[str, dict[str, frozenset[str]]] = {}
    for match in _LINE_RE.finditer(output):
        module = match.group("module")
        if match.group("tag") == _MISSING_TAG:
            report.pop(module, None)
            continue
        axioms = frozenset(a.strip() for a in match.group("axioms").split(",") if a.strip())
        report.setdefault(module, {})[match.group("name")] = axioms
    return report


def module_axioms(
    root: Path, modules: Iterable[str], lake: str = "lake"
) -> dict[str, dict[str, frozenset[str]]]:
    """Axioms of every declaration in each module. Needs `lake build` to have run."""
    source = audit_source(sorted(set(modules)))
    with tempfile.TemporaryDirectory() as tmp:
        audit_file = Path(tmp) / "AxiomAudit.lean"
        audit_file.write_text(source, encoding="utf-8")
        try:
            proc = subprocess.run(
                [lake, "env", "lean", str(audit_file)], cwd=root, capture_output=True, text=True
            )
        except FileNotFoundError as exc:
            raise LeanError(f"`{lake}` not found; install elan (see README)") from exc
    output = proc.stdout + proc.stderr
    if proc.returncode != 0:
        raise LeanError(f"Lean failed on the axiom audit (has `lake build` run?):\n{output.strip()}")
    return parse_audit(output)
