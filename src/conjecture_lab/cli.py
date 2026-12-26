"""`conjecture-lab` command line: new, prior, session, freeze, status, check, claims, claim, release,
review-prep, novelty-fresh, paper-data, time-checks, audit-lean, audit-controls, check-proofs, proofs-manifest,
checker-pin."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from conjecture_lab import claims, collab, controls, manifest, paper, prior, proofs, records, review, scaffold, targets


def _report(errors: list[str], ok_message: str) -> int:
    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    if errors:
        return 1
    print(ok_message)
    return 0


def _load(root: Path) -> list[manifest.Problem]:
    return manifest.load(root)


def _backlog(problems: list[manifest.Problem]) -> str:
    slugs = review.waiting(problems)
    return f"{len(slugs)} folder(s) wait for a review by a different model (limit {review.REVIEW_LIMIT}): {', '.join(slugs) or 'none'}"


def _named_reason(text: str) -> tuple[str, str]:
    name, _, why = text.partition("=")
    if not name.strip() or not why.strip():
        raise argparse.ArgumentTypeError(f'{text!r} is not NAME="why this target is another one"')
    return name.strip(), why.strip()


def _prior_objections(root: Path, sources: set[str], args: argparse.Namespace) -> list[str]:
    """Other projects' files that name the source must be read before a folder is made."""
    if not prior.load(root):
        return []
    results = prior.run(root, sources, update=not args.no_fetch)
    print(prior.report(results))
    if not any(r.matches for r in results) or args.prior_read.strip():
        return []
    return ['other AI maths projects name this source (above). Read those files, then add --prior-read "what they show"']


def cmd_new(root: Path, args: argparse.Namespace) -> int:
    problems = _load(root)
    if len(review.waiting(problems)) > review.REVIEW_LIMIT:
        print(f"error: no new folder now: {_backlog(problems)}. Review one of them first (METHOD.md section 7)", file=sys.stderr)
        return 1
    differs = dict(args.differs)
    try:
        sources = tuple(dict.fromkeys(targets.source_id(s) for s in args.source))
        closed = targets.load_excluded(root)
        earlier = targets.folders(problems, set(sources))
        elsewhere = targets.on_branches(
            root, set(sources), {p.slug for p in problems}, remote=args.remote, fetch=not args.no_fetch
        )
        if elsewhere is None:
            print("warning: the other branches could not be read, so nobody's unmerged folders were compared", file=sys.stderr)
        if silent := targets.without_source(problems):
            print(f"note: these folders name no source that can be compared, so look at them yourself: {', '.join(silent)}", file=sys.stderr)
        errors = targets.objections(set(sources), args.statement, earlier + (elsewhere or []), closed, differs, args.reproduces)
        errors = errors or _prior_objections(root, set(sources), args)
        if errors:
            return _report(errors, "")
        related = dict(differs)
        if args.reproduces:
            related[args.reproduces] = "a reproduction, on purpose; the earlier result is named in excluded.toml"
        created = scaffold.new_problem(
            root, args.slug, args.title, field=args.field, with_lean=args.lean,
            sources=sources, statement=args.statement.strip(), related=related, prior_read=args.prior_read.strip(),
        )
    except (scaffold.ScaffoldError, targets.TargetError, prior.PriorError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    for path in created:
        print(path.relative_to(root))
    return 0


def cmd_prior(root: Path, args: argparse.Namespace) -> int:
    problems = {p.slug: p for p in _load(root)}
    if unknown := sorted(set(args.slugs) - set(problems)):
        print(f"error: no such problem: {', '.join(unknown)}", file=sys.stderr)
        return 1
    try:
        if not prior.load(root):
            raise prior.PriorError(f"no {prior.LIST} in {root}")
        sources = {targets.source_id(s) for s in args.source}
        for slug in args.slugs:
            own = targets.sources_of(problems[slug])
            if not own:
                print(f"note: {slug} names no source that can be searched for; use --term", file=sys.stderr)
            sources |= own
        print(f"searching for {', '.join(sorted(sources) + [repr(t) for t in args.term]) or 'nothing'}")
        results = prior.run(root, sources, tuple(args.term), update=not args.no_fetch)
    except (prior.PriorError, targets.TargetError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(prior.report(results, args.limit))
    return 1 if any(r.problem for r in results) else 0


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
    try:
        if collab.sync_board(root, problems):
            print(f"updated the claims board in {collab.COLLAB}")
    except collab.CollabError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


def _part(text: str) -> tuple[int, int]:
    """`2/3` is the second of three parts."""
    number, _, count = text.partition("/")
    if not (number.isdecimal() and count.isdecimal() and 1 <= int(number) <= int(count)):
        raise argparse.ArgumentTypeError(f"{text!r} is not K/N with 1 <= K <= N")
    return int(number), int(count)


def cmd_check(root: Path, args: argparse.Namespace) -> int:
    problems = _load(root)
    number, count = args.part
    in_part = {p.slug for p in problems[number - 1 :: count]}
    errors = records.check_layout(root, problems)
    errors.extend(proofs.check_manifest(root, problems))
    structural = [records.check_problem(root, problem) for problem in problems]
    # any listed verify script must hold; scripts run in parallel (each in its own process),
    # and errors are reported in problem order, exactly as a serial run would report them
    to_verify = [p for p, s in zip(problems, structural) if p.verify and not s and p.slug in in_part]
    # half as many workers as CPUs by default: with one per CPU, the long designs verify scripts
    # sometimes ran past VERIFY_TIMEOUT on GitHub's 4-CPU runners
    jobs = max(1, int(os.environ.get("CONJECTURE_LAB_JOBS") or (os.cpu_count() or 2) // 2))
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        verified = dict(zip((p.slug for p in to_verify),
                            pool.map(lambda p: records.run_verify(root, p), to_verify)))
    for problem, struct in zip(problems, structural):
        errors.extend(struct)
        errors.extend(verified.get(problem.slug, []))
    errors.extend(records.check_receipts(root, problems))
    errors.extend(records.check_readme(root, problems))
    errors.extend(paper.check(root, problems))
    errors.extend(collab.check_board(root, problems))
    errors.extend(targets.check(root, problems))
    print(_backlog(problems))
    settled = sum(p.settled for p in problems)
    if pending := [p for p in problems if p.claims]:
        unreviewed = sum(p.claims == claims.PENDING_NEW for p in pending)
        print(f"{len(pending)} problem(s) have no {claims.CLAIMS} yet; {unreviewed} of them call something new, unreviewed")
    if count > 1:
        print(f"part {number}/{count}: ran the verify scripts of {len(to_verify)} problem(s) only; the other parts run the rest")
    return _report(errors, f"checked {len(problems)} problem(s), {settled} settled: ok")


def cmd_claims(root: Path, args: argparse.Namespace) -> int:
    rows = collab.load(root)
    if rows is None:
        print(f"error: no {collab.COLLAB} in {root}", file=sys.stderr)
        return 1
    claimed = [r for r in rows if not r.free]
    free = [r for r in rows if r.free]
    print("Claimed:" if claimed else "Claimed: none")
    for r in claimed:
        print(f"  {r.problem} ({r.status}): {r.claimed_by} on {r.branch} since {r.since}")
    print("Free: " + (", ".join(f"{r.problem} ({r.status})" for r in free) or "none"))
    print(_backlog(_load(root)))
    warnings = collab.overlaps(root, remote=args.remote, fetch=not args.no_fetch)
    for warning in warnings:
        print(f"overlap: {warning}", file=sys.stderr)
    if not warnings:
        print("no overlapping work on any branch")
    return 1 if warnings else 0


def cmd_claim(root: Path, args: argparse.Namespace) -> int:
    branch = args.branch or collab.current_branch(root)
    if branch in ("", "HEAD", collab.MAIN):
        print("error: claim from your own work branch (or pass --branch)", file=sys.stderr)
        return 1
    if not args.no_fetch:
        others = [w for w in collab.overlaps(root, remote=args.remote) if w.startswith(f"{args.slug}:")]
        others = [w for w in others if branch not in w]
        if others:
            for w in others:
                print(f"error: {w}", file=sys.stderr)
            return 1
    try:
        collab.set_claim(root, args.slug, args.account, branch, dt.date.today())
    except collab.CollabError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"{args.slug}: claimed by {args.account} on {branch}; commit and push COLLAB.md now")
    return 0


def cmd_release(root: Path, args: argparse.Namespace) -> int:
    try:
        collab.release(root, args.slug)
    except collab.CollabError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"{args.slug}: free again; add a hand-off note in {collab.COLLAB}")
    return 0


def cmd_review_prep(root: Path, args: argparse.Namespace) -> int:
    problems = {p.slug: p for p in _load(root)}
    if args.slug not in problems:
        print(f"error: {args.slug} is not in {manifest.MANIFEST}", file=sys.stderr)
        return 1
    try:
        print(review.prep(root, problems[args.slug], args.status, dt.date.today()))
    except review.ReviewError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_novelty_fresh(root: Path, args: argparse.Namespace) -> int:
    problems = _load(root)
    if unknown := sorted(set(args.slugs) - {p.slug for p in problems}):
        print(f"error: no such problem: {', '.join(unknown)}", file=sys.stderr)
        return 1
    chosen = [p for p in problems if not args.slugs or p.slug in args.slugs]
    try:
        lines = claims.stale(root, chosen, args.days, dt.date.today())
    except claims.ClaimsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    # without a claim file nothing says what is claimed new, so a named problem cannot pass
    lines += [f"{p.slug}: no {claims.CLAIMS}" for p in chosen if args.slugs and claims.load(p) is None]
    return _report(lines, f"every novelty search is at most {args.days} days old")


def cmd_paper_data(root: Path, args: argparse.Namespace) -> int:
    try:
        changed = paper.write(root, _load(root))
    except (claims.ClaimsError, paper.RunsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"updated {paper.STYLE}" if changed else f"{paper.STYLE} is up to date")
    return 0


def cmd_time_checks(root: Path, args: argparse.Namespace) -> int:
    chosen = [p for p in _load(root) if p.slug in args.slugs]
    if unknown := sorted(set(args.slugs) - {p.slug for p in chosen}):
        print(f"error: no such problem: {', '.join(unknown)}", file=sys.stderr)
        return 1
    errors = paper.time_checks(root, chosen, lambda script: records._run(root, script))
    paper.write(root, _load(root))
    return _report(errors, f"wrote {paper.RUNS} and {paper.STYLE}")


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


def cmd_check_proofs(root: Path, args: argparse.Namespace) -> int:
    if args.list_problems:
        try:
            stored = proofs.load_manifest(root)
        except proofs.ProofsError as exc:
            print(f"error: {proofs.MANIFEST}: {exc}", file=sys.stderr)
            return 1
        if not stored.published:
            print(f'error: {proofs.MANIFEST} has "published": false: no proof is stored yet', file=sys.stderr)
            return proofs.EXIT_UNPUBLISHED
        print(json.dumps(stored.problems()))
        return 0
    base = proofs.NOT_COMPARED
    if args.changed_since:
        try:
            base = proofs.base_manifest(root, args.changed_since)
        except proofs.ProofsError as exc:
            print(f"error: {exc}; no stored proof was checked", file=sys.stderr)
            return 1
    report = proofs.run_check(
        root,
        tier=args.tier,
        problem=args.problem,
        base=base,
        assets_dir=Path(args.assets_dir).resolve() if args.assets_dir else None,
        cache=Path(args.cache).resolve() if args.cache else None,
        checker=args.checker,
        timeout=args.timeout,
        check_jobs=args.jobs,
        # flushed: a CI log shows each proof as it is checked, and keeps them if the job is cut off
        out=lambda line: print(line, flush=True),
    )
    for error in report.errors:
        print(f"error: {error}", file=sys.stderr)
    if report.unpublished:
        return proofs.EXIT_UNPUBLISHED
    if not report.ok:
        print(
            f"error: {report.verified} of {report.selected} selected stored proof(s) verified",
            file=sys.stderr,
        )
        return 1
    scope = f"tier {args.tier}" + (f", {args.problem}" if args.problem else "")
    if args.changed_since:
        scope += f", plus {report.changed} added or changed since {args.changed_since}"
    print(f"checked {report.selected} stored proof(s) ({scope}) with cake_lpr: all verified")
    if args.changed_since:
        print(
            f"{report.present} other stored proof(s): both assets are there with the recorded "
            "size; not re-checked here"
        )
    return 0


def cmd_proofs_manifest(root: Path, args: argparse.Namespace) -> int:
    path = root / proofs.MANIFEST
    if args.coverage or args.list_assets:
        try:
            stored = proofs.load_manifest(root)
        except proofs.ProofsError as exc:
            print(f"error: {proofs.MANIFEST}: {exc}", file=sys.stderr)
            return 1
        if args.coverage:
            print("\n".join(proofs.coverage(_load(root), stored)))
            return 0
        stage = Path(args.from_stage).resolve() if args.from_stage else None
        missing = 0
        for release, problem, name in stored.assets():
            where = stage / problem / name if stage else Path(name)
            if stage and not where.is_file():
                print(f"error: {where} is not in the stage folder", file=sys.stderr)
                missing += 1
            print(f"{release}\t{where}")
        return 1 if missing else 0
    if not args.from_stage:
        print("error: give --from-stage DIR, --coverage or --list-assets", file=sys.stderr)
        return 1
    try:
        existing = proofs.load_manifest(root) if path.is_file() else None
        checker = (
            proofs.pin_checker(Path(args.checker_src).resolve(), args.checker_repository)
            if args.checker_src
            else None
        )
        build = proofs.build_manifest(
            root,
            Path(args.from_stage).resolve(),
            _load(root),
            existing=existing,
            checker=checker,
            pr_max_bytes=args.pr_max_bytes,
            prune=args.prune,
            release=args.release,
            base_url=args.base_url,
        )
    except proofs.ProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    for note in build.notes:
        print(f"note: {note}")
    for line in proofs.tier_summary(build.manifest):
        print(line)
    text = proofs.render_manifest(build.manifest)
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        print(f"{proofs.MANIFEST} is up to date ({len(build.manifest.entries)} proofs)")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"wrote {proofs.MANIFEST} ({len(build.manifest.entries)} proofs)")
    return 0


def cmd_checker_pin(root: Path, args: argparse.Namespace) -> int:
    try:
        stored = proofs.load_manifest(root)
    except proofs.ProofsError as exc:
        print(f"error: {proofs.MANIFEST}: {exc}", file=sys.stderr)
        return 1
    if not args.verify:
        print(f"{stored.checker['repository']} {stored.checker['commit']}")
        return 0
    errors = proofs.verify_checker_sources(stored, Path(args.verify).resolve())
    return _report(errors, f"checker sources match the hashes pinned in {proofs.MANIFEST}")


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
    new.add_argument(
        "--source", action="append", required=True, metavar="ID",
        help=f"where the statement comes from: {targets.FORMS}; repeat it for a source with several",
    )
    new.add_argument("--statement", required=True, help='its number there, e.g. "Conjecture 3.10" or "Table 2, n = 17"')
    new.add_argument(
        "--differs", action="append", default=[], type=_named_reason, metavar="NAME=WHY",
        help="why this target is not the one of an earlier folder, or excluded.toml entry, from the same source",
    )
    new.add_argument("--reproduces", default="", metavar="ID", help="an excluded.toml entry to reproduce on purpose")
    new.add_argument(
        "--prior-read", default="", metavar="TEXT",
        help=f"what the matches in {prior.LIST} show, once you have read them; goes into STATEMENT.md",
    )
    new.add_argument("--remote", default="origin")
    new.add_argument("--no-fetch", action="store_true", help="skip git fetch")
    new.set_defaults(func=cmd_new)

    prior_ = sub.add_parser(
        "prior", help=f"search the repositories of {prior.LIST} for the source of a problem, or for words",
        description="Exits with 1 when a repository could not be searched in its newest state. Matches are for you to read; "
        f"they do not change the exit code. The copies are kept in ${prior.CACHE_ENV}, or {prior.DEFAULT_CACHE}.",
    )
    prior_.add_argument("slugs", nargs="*", metavar="slug", help="search for the sources of these folders")
    prior_.add_argument("--source", action="append", default=[], metavar="ID", help=f"{targets.FORMS}; may be repeated")
    prior_.add_argument("--term", action="append", default=[], metavar="WORDS", help='e.g. "stable hypersimplex"; may be repeated')
    prior_.add_argument("--limit", type=int, default=8, help="lines shown for each repository (default: 8)")
    prior_.add_argument("--no-fetch", action="store_true", help="search the copies as they are")
    prior_.set_defaults(func=cmd_prior)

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
    check.add_argument(
        "--part", type=_part, default=(1, 1), metavar="K/N",
        help="run the verify scripts of every N-th problem only, starting at the K-th (all other checks still run)",
    )
    check.set_defaults(func=cmd_check)

    claims = sub.add_parser(
        "claims", help="show the claims board and warn about overlapping work on any branch"
    )
    claim = sub.add_parser("claim", help="claim a problem on your branch in COLLAB.md")
    claim.add_argument("slug")
    claim.add_argument("--account", required=True, help="which account is working, e.g. A or B")
    claim.add_argument("--branch", default="", help="default: the current git branch")
    for parser_ in (claims, claim):
        parser_.add_argument("--remote", default="origin")
        parser_.add_argument("--no-fetch", action="store_true", help="skip git fetch")
    claims.set_defaults(func=cmd_claims)
    claim.set_defaults(func=cmd_claim)

    release = sub.add_parser("release", help="free a problem on the claims board")
    release.add_argument("slug")
    release.set_defaults(func=cmd_release)

    prep = sub.add_parser(
        "review-prep", help="print a review packet: commit, checklist and a receipt to fill in"
    )
    prep.add_argument("slug")
    prep.add_argument("--status", default="proved", choices=sorted(manifest.SETTLED))
    prep.set_defaults(func=cmd_review_prep)

    fresh = sub.add_parser(
        "novelty-fresh", help="list the claims of something new whose searches are too old to submit"
    )
    fresh.add_argument("slugs", nargs="*", metavar="slug", help="default: every problem with a claim file")
    fresh.add_argument("--days", type=int, default=7, help="oldest search allowed (default: 7)")
    fresh.set_defaults(func=cmd_novelty_fresh)

    paper_data = sub.add_parser(
        "paper-data", help=f"write {paper.STYLE}: every claim as LaTeX macros, for the papers"
    )
    paper_data.set_defaults(func=cmd_paper_data)

    timed = sub.add_parser(
        "time-checks", help=f"time the verify scripts of these problems for the papers ({paper.RUNS})"
    )
    timed.add_argument("slugs", nargs="+", metavar="slug")
    timed.set_defaults(func=cmd_time_checks)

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

    check_proofs = sub.add_parser(
        "check-proofs",
        help="re-check stored SAT refutation proofs (proofs/manifest.json) with cake_lpr",
    )
    check_proofs.add_argument(
        "--tier", choices=("pr", "all"), default="all",
        help="pr: the small proofs every pull request checks; all: every stored proof (default)",
    )
    check_proofs.add_argument("--problem", help="only this problem's proofs")
    check_proofs.add_argument(
        "--changed-since", metavar="REF",
        help="also check every stored proof added or changed since the merge base of REF and "
             "HEAD, whatever its tier, and confirm that both assets of every other stored "
             "proof exist with the recorded size",
    )
    check_proofs.add_argument(
        "--assets-dir", help="take the assets from DIR (or DIR/<problem>/) instead of downloading"
    )
    check_proofs.add_argument(
        "--cache", help=f"where downloaded assets are kept (default: {proofs.DEFAULT_CACHE}/)"
    )
    check_proofs.add_argument(
        "--checker", help=f"cake_lpr executable (default: ${proofs.CHECKER_ENV}, then cake_lpr on PATH)"
    )
    check_proofs.add_argument(
        "--timeout", type=int, default=3 * 3600, help="seconds allowed per proof (default: 10800)"
    )
    check_proofs.add_argument(
        "--jobs", type=int, default=1,
        help="proofs checked at a time (default: 1); each checker may use 4 GiB of memory",
    )
    check_proofs.add_argument(
        "--list-problems", action="store_true",
        help="print the problems with stored proofs as a JSON list, and check nothing",
    )
    check_proofs.set_defaults(func=cmd_check_proofs)

    build = sub.add_parser(
        "proofs-manifest", help="write proofs/manifest.json from a folder of staged proofs"
    )
    build.add_argument("--from-stage", help="folder with one <problem>/ per problem")
    build.add_argument(
        "--coverage", action="store_true",
        help="change nothing: say, per problem, what is pinned, what is stored, and what sat_proofs could say",
    )
    build.add_argument(
        "--list-assets", action="store_true",
        help="change nothing: print '<release>TAB<asset>' for every asset (with --from-stage, the staged file's path)",
    )
    build.add_argument("--checker-src", help="cake_lpr checkout to pin (commit and source hashes)")
    build.add_argument("--checker-repository", default="https://github.com/tanyongkiam/cake_lpr")
    build.add_argument("--release", help="tag of the first release that holds the assets")
    build.add_argument("--base-url", help="https://github.com/<owner>/<repo>/releases/download/")
    build.add_argument(
        "--pr-max-bytes", type=int,
        help="largest CNF plus proof, uncompressed, in the pr tier (default: keep the manifest's)",
    )
    build.add_argument(
        "--prune", action="store_true", help="drop entries of problems that are not in the stage folder"
    )
    build.set_defaults(func=cmd_proofs_manifest)

    pin = sub.add_parser(
        "checker-pin", help="print the pinned checker's repository and commit, or verify a checkout"
    )
    pin.add_argument("--verify", metavar="DIR", help="check DIR's sources against the pinned hashes")
    pin.set_defaults(func=cmd_checker_pin)

    args = parser.parse_args(argv)
    try:
        root = records.find_root(Path.cwd())
        return args.func(root, args)
    except (records.RecordError, manifest.ManifestError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
