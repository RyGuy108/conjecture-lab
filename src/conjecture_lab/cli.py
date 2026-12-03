"""`conjecture-lab` command line: new, check, audit-lean."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from conjecture_lab import records, scaffold


def _load_all(root: Path) -> tuple[list[records.Problem], list[str]]:
    problems: list[records.Problem] = []
    errors: list[str] = []
    for path in records.problem_dirs(root):
        try:
            problems.append(records.load_problem(path))
        except records.RecordError as exc:
            errors.append(str(exc))
    return problems, errors


def _report(errors: list[str], ok_message: str) -> int:
    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    if errors:
        return 1
    print(ok_message)
    return 0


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


def cmd_check(root: Path, args: argparse.Namespace) -> int:
    problems, errors = _load_all(root)
    for problem in problems:
        structural = records.check_problem(root, problem)
        errors.extend(structural)
        if problem.settled and not structural:
            errors.extend(records.run_verify(root, problem))
    settled = sum(p.settled for p in problems)
    return _report(errors, f"checked {len(problems)} problem(s), {settled} settled: ok")


def cmd_audit_lean(root: Path, args: argparse.Namespace) -> int:
    problems, errors = _load_all(root)
    errors.extend(records.audit_lean(root, problems, lake=args.lake))
    count = sum(1 for p in problems if p.settled and p.lean_module)
    return _report(errors, f"audited {count} settled Lean module(s): standard axioms only")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="conjecture-lab", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    new = sub.add_parser("new", help="create problems/<slug>/ from templates/problem/")
    new.add_argument("slug", help="folder and Python package name, e.g. schur_number_two")
    new.add_argument("--title", required=True, help="one-line name of the statement")
    new.add_argument("--field", default="math", help="field label for STATEMENT.md (default: math)")
    new.add_argument("--lean", action="store_true", help="also create a Lean module stub")
    new.set_defaults(func=cmd_new)

    check = sub.add_parser(
        "check", help="validate problem records and run verify scripts of settled problems"
    )
    check.set_defaults(func=cmd_check)

    audit = sub.add_parser(
        "audit-lean", help="#print axioms for every settled claim's Lean theorems (after lake build)"
    )
    audit.add_argument("--lake", default="lake", help="lake executable (default: lake)")
    audit.set_defaults(func=cmd_audit_lean)

    args = parser.parse_args(argv)
    try:
        root = records.find_root(Path.cwd())
    except records.RecordError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return args.func(root, args)


if __name__ == "__main__":
    raise SystemExit(main())
