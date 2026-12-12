"""`conjecture-lab` command line: new, session, freeze, status, check, audit-lean, audit-controls."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from conjecture_lab import controls, manifest, records, scaffold


def _report(errors: list[str], ok_message: str) -> int:
    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    if errors:
        return 1
    print(ok_message)
    return 0


def _load(root: Path) -> list[manifest.Problem]:
    return manifest.load(root)


def cmd_new(root: Path, args: argparse.Namespace) -> int:
    try:
        created = scaffold.new_problem(
            root, args.slug, args.title, field=args.field, with_lean=args.lean
        )
    except scaffold.ScaffoldError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    for path in created:
        print(path.relative_to(root))
    return 0


def cmd_session(root: Path, args: argparse.Namespace) -> int:
    try:
        path = scaffold.new_session(root, args.slug, args.topic)
    except scaffold.ScaffoldError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(path.relative_to(root))
    return 0


def cmd_freeze(root: Path, args: argparse.Namespace) -> int:
    try:
        digest = scaffold.freeze(root, args.slug)
    except (scaffold.ScaffoldError, manifest.ManifestError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"{args.slug}: challenge frozen, sha256 {digest}")
    return 0


def cmd_status(root: Path, args: argparse.Namespace) -> int:
    problems = _load(root)
    if not args.write:
        print(records.status_table(problems))
        return 0
    path = root / records.README
    text = path.read_text(encoding="utf-8")
    try:
        updated = records.render_readme(text, problems)
    except records.RecordError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if updated != text:
        path.write_text(updated, encoding="utf-8")
        print(f"updated the status table in {records.README}")
    else:
        print(f"{records.README} status table is up to date")
    return 0


def cmd_check(root: Path, args: argparse.Namespace) -> int:
    problems = _load(root)
    errors = records.check_layout(root, problems)
    for problem in problems:
        structural = records.check_problem(root, problem)
        errors.extend(structural)
        if problem.verify and not structural:  # any listed verify script must hold
            errors.extend(records.run_verify(root, problem))
    errors.extend(records.check_receipts(root, problems))
    errors.extend(records.check_readme(root, problems))
    settled = sum(p.settled for p in problems)
    return _report(errors, f"checked {len(problems)} problem(s), {settled} settled: ok")


def cmd_audit_lean(root: Path, args: argparse.Namespace) -> int:
    problems = _load(root)
    errors = records.audit_lean(root, problems, lake=args.lake)
    modules = len(records.lean_modules(root))
    return _report(
        errors,
        f"audited {modules} Lean module(s): standard axioms only, "
        "sorry only in unsettled work, every claimed theorem states its frozen challenge",
    )


def cmd_audit_controls(root: Path, args: argparse.Namespace) -> int:
    errors = controls.check_controls(root, lake=args.lake)
    return _report(errors, "Lean audit controls: every positive control passes, every negative control is caught")


def cmd_lean_modules(root: Path, args: argparse.Namespace) -> int:
    names = records.lean_modules(root)
    if args.controls:
        names += records.control_modules(root)
    print(" ".join(names))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="conjecture-lab", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    new = sub.add_parser("new", help="create problems/<slug>/ and its status.toml entry")
    new.add_argument("slug", help="folder and Python package name, e.g. schur_number_two")
    new.add_argument("--title", required=True, help="one-line name of the statement")
    new.add_argument("--field", default="math", help="field label for STATEMENT.md (default: math)")
    new.add_argument("--lean", action="store_true", help="also create a challenge and a Lean module")
    new.set_defaults(func=cmd_new)

    session = sub.add_parser(
        "session", help="start a work session: problems/<slug>/sessions/<date>-<topic>.md"
    )
    session.add_argument("slug")
    session.add_argument("topic", help="short kebab-case name, e.g. small-cases")
    session.set_defaults(func=cmd_session)

    freeze = sub.add_parser("freeze", help="pin a problem's challenge file by SHA-256")
    freeze.add_argument("slug")
    freeze.set_defaults(func=cmd_freeze)

    status = sub.add_parser("status", help="print the status table generated from status.toml")
    status.add_argument("--write", action="store_true", help="rewrite the table in README.md")
    status.set_defaults(func=cmd_status)

    check = sub.add_parser(
        "check",
        help="records, receipts, README table, and verify scripts with their controls",
    )
    check.set_defaults(func=cmd_check)

    for name, func, text in (
        ("audit-lean", cmd_audit_lean, "axioms and claimed statements of every module (after lake build)"),
        ("audit-controls", cmd_audit_controls, "run the Lean audit on its positive and negative controls"),
    ):
        audit = sub.add_parser(name, help=text)
        audit.add_argument("--lake", default="lake", help="lake executable (default: lake)")
        audit.set_defaults(func=func)

    modules = sub.add_parser("lean-modules", help="print every module of the ConjectureLab library")
    modules.add_argument(
        "--controls", action="store_true", help="also print the audit's control modules"
    )
    modules.set_defaults(func=cmd_lean_modules)

    args = parser.parse_args(argv)
    try:
        root = records.find_root(Path.cwd())
        return args.func(root, args)
    except (records.RecordError, manifest.ManifestError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
