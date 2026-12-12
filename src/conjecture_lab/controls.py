"""Controls for the Lean audit itself: modules it must accept and modules it must reject.

`controls/lean/expectations.toml` lists modules of the ConjectureLabControls library. Each
`pass` control must audit clean; each `fail` control must be rejected with an error that
contains its `reason`. If a change to the auditor lets a `sorry`, a custom axiom,
`native_decide`, or a proof of the wrong statement through, this check fails.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

from conjecture_lab import lean

EXPECTATIONS = Path("controls/lean/expectations.toml")
_KEYS = {"module", "expect", "reason", "theorems", "claim", "check_claim"}


def load_controls(root: Path) -> tuple[list[tuple[lean.Target, str, str]], list[str]]:
    """(target, expect, reason) for every control, plus errors in the expectations file."""
    path = root / EXPECTATIONS
    if not path.is_file():
        return [], [f"missing {EXPECTATIONS}"]
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    default_claim = data.get("claim", "")
    entries = data.get("control", [])
    errors: list[str] = []
    controls: list[tuple[lean.Target, str, str]] = []
    for i, entry in enumerate(entries):
        where = f"{EXPECTATIONS} control {i + 1}"
        if unknown := sorted(set(entry) - _KEYS):
            errors.append(f"{where}: unknown keys {', '.join(unknown)}")
            continue
        module, expect = entry.get("module", ""), entry.get("expect", "")
        if not module or expect not in ("pass", "fail"):
            errors.append(f"{where}: needs `module` and `expect` = \"pass\" or \"fail\"")
            continue
        reason = entry.get("reason", "")
        if expect == "fail" and not reason:
            errors.append(f"{where}: a fail control needs `reason`, text its error must contain")
            continue
        target = lean.Target(
            label=f"control {module}",
            module=module,
            theorems=tuple(entry.get("theorems", [f"{module}.claim"])),
            claim=entry.get("claim", default_claim),
            check_claim=entry.get("check_claim", False),
        )
        controls.append((target, expect, reason))
    if not any(e == "pass" for _, e, _ in controls) or not any(e == "fail" for _, e, _ in controls):
        errors.append(f"{EXPECTATIONS} needs at least one pass and one fail control")
    return controls, errors


def judge(report: lean.Report, controls: list[tuple[lean.Target, str, str]]) -> list[str]:
    errors: list[str] = []
    for target, expect, reason in controls:
        found = lean.check_targets(report, [target])
        if expect == "pass" and found:
            errors.append(f"positive control {target.module} was rejected: {'; '.join(found)}")
        elif expect == "fail" and not any(reason in e for e in found):
            got = "; ".join(found) if found else "accepted"
            errors.append(
                f"negative control {target.module} was not rejected for {reason!r} ({got})"
            )
    return errors


def check_controls(root: Path, lake: str = "lake") -> list[str]:
    controls, errors = load_controls(root)
    if errors:
        return errors
    try:
        report = lean.run_audit(root, [t for t, _, _ in controls], lake=lake)
    except lean.LeanError as exc:
        return [str(exc)]
    return judge(report, controls)
