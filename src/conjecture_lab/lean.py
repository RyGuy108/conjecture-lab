"""Lean audit: the axioms behind every declaration, and the exact type of each claimed theorem,
as the kernel-checked environment reports them."""

from __future__ import annotations

import re
import subprocess
import tempfile
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

# The axioms every Mathlib proof may use. Anything else (sorryAx, a custom `axiom`, the
# auxiliary axioms `native_decide` adds) means the kernel did not check the whole proof.
STANDARD_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})
SORRY = "sorryAx"

_AXIOMS_TAG = "conjecture-lab-axioms"
_MISSING_TAG = "conjecture-lab-missing"
_TYPE_TAG = "conjecture-lab-type"
_CLAIM_TAG = "conjecture-lab-claim"
_AXIOMS_RE = re.compile(
    rf"(?P<tag>{_AXIOMS_TAG}|{_MISSING_TAG})\t(?P<module>[^\t\n]+)"
    r"(?:\t(?P<name>[^\t\n]+)\t\[(?P<axioms>[^\]\n]*)\])?"
)
_TYPE_RE = re.compile(rf"{_TYPE_TAG}\t(?P<name>[^\t\n]+)\t(?P<kind>[^\t\n]+)\t(?P<type>[^\t\n]+)")
_CLAIM_RE = re.compile(rf"{_CLAIM_TAG}\t(?P<name>[^\t\n]+)\t(?P<state>[^\t\n]+)")

# One line per constant defined in each module (private and auxiliary ones included), one per
# claimed theorem with its kind and its type when that type is a bare constant, and one per
# challenge `Claim` saying whether it is a definition of a `Prop`.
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
  for thm in (THEOREMS : List Name) do
    match env.find? thm with
    | none => IO.println s!"TYPE_TAG\\t{thm}\\tmissing\\t-"
    | some info =>
      let kind := match info with
        | .thmInfo _ => "theorem"
        | _ => "not-a-theorem"
      let ty := match info.type with
        | .const n [] => n.toString
        | _ => "-"
      IO.println s!"TYPE_TAG\\t{thm}\\t{kind}\\t{ty}"
  for claim in (CLAIMS : List Name) do
    let state := match env.find? claim with
      | some (.defnInfo d) => if d.type == mkSort levelZero then "prop" else "not-prop"
      | some _ => "not-a-def"
      | none => "missing"
    IO.println s!"CLAIM_TAG\\t{claim}\\t{state}"
"""


class LeanError(Exception):
    """Lean could not produce an audit report."""


@dataclass(frozen=True)
class Target:
    """One module to audit. Each of `theorems` must have type exactly the constant `claim`."""

    label: str
    module: str
    allow_sorry: bool = False
    theorems: tuple[str, ...] = ()
    claim: str = ""
    check_claim: bool = False  # `claim` is declared in this module: check it is a Prop def


@dataclass
class Report:
    axioms: dict[str, dict[str, frozenset[str]]] = field(default_factory=dict)
    types: dict[str, tuple[str, str]] = field(default_factory=dict)
    claims: dict[str, str] = field(default_factory=dict)


def _names(names: Iterable[str]) -> str:
    return "([" + ", ".join(f"`{n}" for n in names) + "] : List Lean.Name)"


def audit_source(
    modules: list[str], theorems: Iterable[str] = (), claims: Iterable[str] = ()
) -> str:
    program = (
        _AUDIT_PROGRAM.replace("(MODULES : List Name)", _names(modules))
        .replace("(THEOREMS : List Name)", _names(theorems))
        .replace("(CLAIMS : List Name)", _names(claims))
        .replace("MISSING_TAG", _MISSING_TAG)
        .replace("AXIOMS_TAG", _AXIOMS_TAG)
        .replace("TYPE_TAG", _TYPE_TAG)
        .replace("CLAIM_TAG", _CLAIM_TAG)
    )
    return "".join(f"import {m}\n" for m in modules) + "import Lean\n\n" + program


def parse_audit(output: str) -> Report:
    """A module Lean reports missing is left out of `axioms`."""
    report = Report()
    for match in _AXIOMS_RE.finditer(output):
        module = match.group("module")
        if match.group("tag") == _MISSING_TAG:
            report.axioms.pop(module, None)
            continue
        axioms = frozenset(a.strip() for a in match.group("axioms").split(",") if a.strip())
        report.axioms.setdefault(module, {})[match.group("name")] = axioms
    for match in _TYPE_RE.finditer(output):
        report.types[match.group("name")] = (match.group("kind"), match.group("type"))
    for match in _CLAIM_RE.finditer(output):
        report.claims[match.group("name")] = match.group("state")
    return report


def run_audit(root: Path, targets: list[Target], lake: str = "lake") -> Report:
    """Needs `lake build` of every target's library to have run."""
    modules = sorted({t.module for t in targets})
    theorems = sorted({thm for t in targets for thm in t.theorems})
    claims = sorted({t.claim for t in targets if t.claim})
    source = audit_source(modules, theorems, claims)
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
        raise LeanError(f"Lean failed on the audit (has `lake build` run?):\n{output.strip()}")
    return parse_audit(output)


def check_targets(report: Report, targets: list[Target]) -> list[str]:
    errors: list[str] = []
    for target in targets:
        declarations = report.axioms.get(target.module)
        if not declarations:
            errors.append(f"{target.label}: Lean reported no declarations in {target.module}")
            continue
        allowed = STANDARD_AXIOMS | ({SORRY} if target.allow_sorry else set())
        for name, axioms in sorted(declarations.items()):
            if extra := sorted(axioms - allowed):
                errors.append(f"{target.label}: {name} depends on {', '.join(extra)}")
        if target.check_claim:
            state = report.claims.get(target.claim, "missing")
            if state != "prop":
                errors.append(
                    f"{target.label}: {target.claim} must be a definition of a Prop ({state})"
                )
        for theorem in target.theorems:
            if theorem not in declarations:
                errors.append(f"{target.label}: {theorem} is not declared in {target.module}")
                continue
            # A listed theorem is a claimed proof: `sorry` may sit in an unsettled problem's
            # drafts, never behind a theorem that `lean_theorems` presents as a check.
            if target.allow_sorry and SORRY in declarations[theorem]:
                errors.append(f"{target.label}: {theorem} is listed in lean_theorems but depends on {SORRY}")
            kind, type_name = report.types.get(theorem, ("missing", "-"))
            if kind != "theorem":
                errors.append(f"{target.label}: {theorem} is not a theorem ({kind})")
            elif not target.claim:
                errors.append(f"{target.label}: {theorem} is listed but there is no challenge")
            elif type_name != target.claim:
                shown = "a statement other than a bare constant" if type_name == "-" else type_name
                errors.append(
                    f"{target.label}: {theorem} states {shown}, not the frozen {target.claim}"
                )
    return errors
