"""`conjecture-lab review-prep`: everything a reviewer needs to audit one commit of a problem.

A review is an adversarial audit of an exact commit, by someone who did not do the work, on
a different model (or a person). This prints the commit to check out, the claim under
review, the checklist from METHOD.md, and a receipt with every field the receipt check
requires already filled in except the reviewer's own.
"""

from __future__ import annotations

import datetime as dt
import subprocess
from pathlib import Path

from conjecture_lab.manifest import SETTLED, Problem

CHECKLIST = """\
1. Check out exactly this commit in a fresh clone: git checkout {commit}
2. Re-run every check: make check (or the pytest, check and Lean audit steps CI runs).
3. Read STATEMENT.md and the challenge (if any) side by side: same quantifiers, domains, edge cases.
4. Reconstruct the argument or computation yourself from RESULT.md; do not take its prose on trust.
5. Try to break the verify script: write at least one near-miss input of your own and confirm it fails.
6. Search for prior art again (METHOD.md section 2) under the exact statement.
7. Write the Review section of RESULT.md (verdict, what you re-ran, what you could not check)
   and commit the receipt below at reviews/{slug}/{status}.toml with verdict "approve" or "reject".
"""


class ReviewError(Exception):
    """The working tree is not in a state that can be reviewed."""


def _git(root: Path, *args: str) -> str:
    out = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if out.returncode != 0:
        raise ReviewError(out.stderr.strip() or f"git {' '.join(args)} failed")
    return out.stdout.strip()


def _toml_str(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def prep(root: Path, problem: Problem, target: str, today: dt.date) -> str:
    """The review packet for `problem` at HEAD, asking to approve status `target`."""
    if target not in SETTLED:
        raise ReviewError(f"a receipt approves 'proved' or 'disproved', not {target!r}")
    if _git(root, "status", "--porcelain"):
        raise ReviewError("the working tree has uncommitted changes; commit them first")
    commit = _git(root, "rev-parse", "HEAD")
    if not problem.claim:
        raise ReviewError(f"{problem.slug} has no claim in status.toml to review")
    receipt = [
        f"problem = {_toml_str(problem.slug)}",
        f"status = {_toml_str(target)}",
        f"claim = {_toml_str(problem.claim)}",
        f"commit = {_toml_str(commit)}",
    ]
    if problem.challenge_sha256:
        receipt.append(f"challenge_sha256 = {_toml_str(problem.challenge_sha256)}")
    receipt += [
        'author = "<who did the work>"',
        'author_model = "<model id, or human>"',
        'reviewer = "<you>"',
        'reviewer_model = "<your model id, or human; must differ from author_model>"',
        f"date = {today.isoformat()}",
        'verdict = "<approve or reject>"',
        'checks_rerun = ["make check"]',
        "statement_matches = false  # set true only after step 3",
        'notes = "<what you re-derived, which near-miss you tried, anything not checked>"',
    ]
    lines = [
        f"Review packet for {problem.slug} (now {problem.status}, asking for {target})",
        f"Commit: {commit}",
        f"Claim: {problem.claim}",
        "",
        "Checklist:",
        CHECKLIST.format(commit=commit, slug=problem.slug, status=target),
        f"Receipt (reviews/{problem.slug}/{target}.toml):",
        "",
        *receipt,
        "",
        f"After the receipt is committed, set status = {_toml_str(target)} and "
        f"review = {_toml_str(f'reviews/{problem.slug}/{target}.toml')} in status.toml, "
        "then run `conjecture-lab status --write` and `conjecture-lab check`.",
    ]
    return "\n".join(lines)
