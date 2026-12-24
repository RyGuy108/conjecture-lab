"""Review receipts: a separate reviewer's sign-off, tied to the exact commit it reviewed.

A receipt lives at the path a problem's `review` key names (by convention
`reviews/<slug>/<status>.toml`). It records the commit the reviewer checked out, who wrote
the work and with which model, and who reviewed it with which model. The check confirms that
the commit is in this checkout's history and that nothing under review has changed since,
so a receipt cannot be carried over to work its reviewer never saw.
"""

from __future__ import annotations

import datetime as dt
import re
import subprocess
import tomllib
from pathlib import Path

from conjecture_lab.manifest import Problem, module_path

FIELDS: dict[str, type] = {
    "problem": str,
    "status": str,
    "claim": str,
    "commit": str,
    "challenge_sha256": str,
    "author": str,
    "author_model": str,
    "reviewer": str,
    "reviewer_model": str,
    "date": dt.date,
    "verdict": str,
    "checks_rerun": list,
    "statement_matches": bool,
    "notes": str,
}
REQUIRED = (
    "problem",
    "status",
    "claim",
    "commit",
    "author",
    "author_model",
    "reviewer",
    "reviewer_model",
    "date",
    "verdict",
    "checks_rerun",
    "statement_matches",
)
# A person reviewing by hand records this as reviewer_model.
HUMAN = "human"
_COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")


def reviewed_paths(root: Path, problem: Problem) -> list[str]:
    """What a receipt freezes: the problem folder except RESULT.md (where the reviewer writes
    the Review section), its Lean module, and its challenge."""
    paths = [f"problems/{problem.slug}", f":(exclude)problems/{problem.slug}/RESULT.md"]
    if problem.lean_module:
        paths.append(module_path(root, problem.lean_module).relative_to(root).as_posix())
    if problem.challenge:
        paths.append(problem.challenge)
    return paths


def _normalize(model: str) -> str:
    return re.sub(r"[\s_]+", "-", model.strip().lower())


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def check_receipt(root: Path, problem: Problem) -> list[str]:
    """Errors for the receipt of a settled problem (an empty list means it holds)."""
    name = problem.slug
    if not problem.review:
        return [f"{name}: status {problem.status} needs a review receipt (`review` in status.toml)"]
    path = root / problem.review
    if not path.is_file():
        return [f"{name}: review receipt {problem.review} does not exist"]
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        return [f"{name}: review receipt {problem.review} is not valid TOML: {exc}"]

    errors: list[str] = []
    unknown = sorted(set(data) - set(FIELDS))
    if unknown:
        errors.append(f"{name}: review receipt has unknown keys: {', '.join(unknown)}")
    for key in REQUIRED:
        if key not in data or data[key] in ("", []):
            errors.append(f"{name}: review receipt is missing `{key}`")
    for key, kind in FIELDS.items():
        if key in data and not isinstance(data[key], kind):
            errors.append(f"{name}: review receipt `{key}` must be {kind.__name__}")
    if errors:
        return errors

    if data["problem"] != name:
        errors.append(f"{name}: review receipt is for problem {data['problem']!r}")
    if data["status"] != problem.status:
        errors.append(
            f"{name}: review receipt approves status {data['status']!r}, "
            f"but status.toml says {problem.status!r}"
        )
    if data["claim"].strip() != problem.claim:
        errors.append(f"{name}: review receipt approves a different claim than status.toml states")
    if data["verdict"] != "approve":
        errors.append(f"{name}: review verdict is {data['verdict']!r}, not 'approve'")
    if data["statement_matches"] is not True:
        errors.append(f"{name}: reviewer did not confirm the checks state what STATEMENT.md says")
    if data["date"] > dt.date.today():
        errors.append(f"{name}: review receipt is dated in the future")

    if _normalize(data["reviewer"]) == _normalize(data["author"]):
        errors.append(f"{name}: the reviewer must not be the author")
    author_model, reviewer_model = _normalize(data["author_model"]), _normalize(data["reviewer_model"])
    if re.search(r"\bunknown\b", data["author_model"], re.IGNORECASE) and reviewer_model != HUMAN:
        errors.append(
            f"{name}: the author's model is unknown, so no model can be shown to differ from it; "
            "only a person (reviewer_model = 'human') may sign"
        )
    elif reviewer_model == author_model and reviewer_model != HUMAN:
        errors.append(
            f"{name}: reviewer_model {data['reviewer_model']!r} is the author's model; "
            "a different model (or a person) must review"
        )

    if problem.challenge:
        if data.get("challenge_sha256", "").lower() != problem.challenge_sha256:
            errors.append(
                f"{name}: review receipt pins a different challenge_sha256 than status.toml"
            )
    errors.extend(_check_commit(root, problem, data["commit"]))
    return errors


def _check_commit(root: Path, problem: Problem, commit: str) -> list[str]:
    name = problem.slug
    if not _COMMIT_RE.match(commit):
        return [f"{name}: review receipt `commit` must be a full 40-character commit hash"]
    if _git(root, "rev-parse", "--is-inside-work-tree").returncode != 0:
        return [f"{name}: review receipts need a git checkout"]
    if _git(root, "cat-file", "-e", f"{commit}^{{commit}}").returncode != 0:
        return [
            f"{name}: reviewed commit {commit[:12]} is not in this checkout "
            "(fetch full history: actions/checkout with fetch-depth: 0)"
        ]
    if _git(root, "merge-base", "--is-ancestor", commit, "HEAD").returncode != 0:
        return [f"{name}: reviewed commit {commit[:12]} is not an ancestor of HEAD"]

    paths = reviewed_paths(root, problem)
    diff = _git(root, "diff", "--name-only", commit, "--", *paths)
    untracked = _git(root, "ls-files", "--others", "--exclude-standard", "--", *paths)
    changed = sorted(set(diff.stdout.split()) | set(untracked.stdout.split()))
    if diff.returncode != 0:
        return [f"{name}: git diff against the reviewed commit failed: {diff.stderr.strip()}"]
    if changed:
        return [
            f"{name}: changed since the reviewed commit {commit[:12]}, so the review no longer "
            f"covers it: {', '.join(changed)}"
        ]
    return []
