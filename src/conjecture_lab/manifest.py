"""status.toml: the single manifest of every problem's status, checks, and review."""

from __future__ import annotations

import hashlib
import tomllib
from dataclasses import dataclass
from pathlib import Path

MANIFEST = "status.toml"
STATUSES = ("open", "partial", "proved", "disproved", "withdrawn")
SETTLED = frozenset({"proved", "disproved"})
LEAN_PROBLEM_PREFIX = "ConjectureLab.Problems."
LEAN_CHALLENGE_PREFIX = "ConjectureLab.Challenges."
CLAIM_NAME = "Claim"
# How a problem's SAT refutations (its UNSAT upper bounds) are checked; see proofs.py.
SAT_PROOFS = ("ci", "ci-scheduled", "off-ci", "unchecked", "ci-own-checker")

HEADER = """\
# The single source of truth for problem status. Every folder in problems/ has one table here.
# `conjecture-lab status --write` regenerates the README's scoreboard and tables and docs/results.md from
# this file, and `conjecture-lab check` fails if they disagree. Keys are documented in README.md.
"""

# Key order is the order `write_manifest` emits.
_FIELDS: dict[str, type] = {
    "title": str,
    "status": str,
    "area": str,
    "summary": str,
    "claim": str,
    "verify": list,
    "sat_proofs": str,
    "non_cnf_hash_keys": list,
    "lean_module": str,
    "lean_theorems": list,
    "challenge": str,
    "challenge_sha256": str,
    "review": str,
    "claims": str,
    "source": list,
    "statement": str,
    "lemma_check": str,
    "reviewed_commit": str,
}


class ManifestError(Exception):
    """status.toml cannot be read as a manifest."""


@dataclass(frozen=True)
class Problem:
    slug: str
    path: Path
    title: str
    status: str
    claim: str = ""
    verify: tuple[str, ...] = ()
    sat_proofs: str = ""
    non_cnf_hash_keys: tuple[str, ...] = ()
    lean_module: str = ""
    lean_theorems: tuple[str, ...] = ()
    challenge: str = ""
    challenge_sha256: str = ""
    review: str = ""
    claims: str = ""
    source: tuple[str, ...] = ()
    statement: str = ""
    lemma_check: str = ""
    reviewed_commit: str = ""
    area: str = ""
    summary: str = ""

    @property
    def settled(self) -> bool:
        return self.status in SETTLED

    @property
    def challenge_module(self) -> str:
        """`ConjectureLab/Challenges/Foo.lean` -> `ConjectureLab.Challenges.Foo`."""
        if not self.challenge:
            return ""
        return ".".join(Path(self.challenge).with_suffix("").parts)

    @property
    def claim_constant(self) -> str:
        """The `Prop` every listed theorem must have as its type."""
        return f"{self.challenge_module}.{CLAIM_NAME}" if self.challenge else ""

    def to_table(self) -> dict:
        table = {
            "title": self.title,
            "status": self.status,
            "area": self.area,
            "summary": self.summary,
            "claim": self.claim,
            "verify": list(self.verify),
            "sat_proofs": self.sat_proofs,
            "non_cnf_hash_keys": list(self.non_cnf_hash_keys),
            "lean_module": self.lean_module,
            "lean_theorems": list(self.lean_theorems),
            "challenge": self.challenge,
            "challenge_sha256": self.challenge_sha256,
            "review": self.review,
            "claims": self.claims,
            "source": list(self.source),
            "statement": self.statement,
            "lemma_check": self.lemma_check,
            "reviewed_commit": self.reviewed_commit,
        }
        return {k: v for k, v in table.items() if v or k in ("title", "status")}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def module_path(root: Path, module: str) -> Path:
    return root.joinpath(*module.split(".")).with_suffix(".lean")


def load(root: Path) -> list[Problem]:
    """Every problem in status.toml, sorted by slug."""
    path = root / MANIFEST
    if not path.is_file():
        raise ManifestError(f"missing {MANIFEST}")
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise ManifestError(f"{MANIFEST} is not valid TOML: {exc}") from exc
    unknown_top = sorted(set(data) - {"problems"})
    if unknown_top:
        raise ManifestError(f"{MANIFEST}: unknown top-level keys: {', '.join(unknown_top)}")
    tables = data.get("problems", {})
    if not isinstance(tables, dict):
        raise ManifestError(f"{MANIFEST}: [problems] must be a table of problem tables")
    return [_problem(root, slug, table) for slug, table in sorted(tables.items())]


def _problem(root: Path, slug: str, table: object) -> Problem:
    where = f"{MANIFEST} [problems.{slug}]"
    if not isinstance(table, dict):
        raise ManifestError(f"{where} must be a table")
    unknown = sorted(set(table) - set(_FIELDS))
    if unknown:
        raise ManifestError(f"{where}: unknown keys: {', '.join(unknown)}")
    for key, kind in _FIELDS.items():
        value = table.get(key)
        if value is None:
            continue
        if not isinstance(value, kind) or (
            kind is list and not all(isinstance(item, str) for item in value)
        ):
            expected = "a list of strings" if kind is list else "a string"
            raise ManifestError(f"{where}: `{key}` must be {expected}")
    status = table.get("status")
    if status not in STATUSES:
        raise ManifestError(f"{where}: status must be one of {', '.join(STATUSES)}, got {status!r}")
    if not table.get("title", "").strip():
        raise ManifestError(f"{where}: `title` is required")
    sat_proofs = table.get("sat_proofs", "")
    if sat_proofs and sat_proofs not in SAT_PROOFS:
        raise ManifestError(
            f"{where}: sat_proofs must be one of {', '.join(SAT_PROOFS)}, got {sat_proofs!r}"
        )
    return Problem(
        slug=slug,
        path=root / "problems" / slug,
        title=table["title"].strip(),
        status=status,
        claim=table.get("claim", "").strip(),
        verify=tuple(table.get("verify", ())),
        sat_proofs=sat_proofs,
        non_cnf_hash_keys=tuple(table.get("non_cnf_hash_keys", ())),
        lean_module=table.get("lean_module", ""),
        lean_theorems=tuple(table.get("lean_theorems", ())),
        challenge=table.get("challenge", ""),
        challenge_sha256=table.get("challenge_sha256", "").strip().lower(),
        review=table.get("review", ""),
        claims=table.get("claims", ""),
        source=tuple(table.get("source", ())),
        statement=table.get("statement", "").strip(),
        lemma_check=table.get("lemma_check", ""),
        reviewed_commit=table.get("reviewed_commit", ""),
        area=table.get("area", ""),
        summary=table.get("summary", "").strip(),
    )


def _toml_value(value: object) -> str:
    if isinstance(value, list):
        return "[" + ", ".join(_toml_value(v) for v in value) + "]"
    text = str(value)
    escaped = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return f'"{escaped}"'


def render(problems: list[Problem]) -> str:
    parts = [HEADER]
    for problem in sorted(problems, key=lambda p: p.slug):
        parts.append(f"\n[problems.{problem.slug}]\n")
        for key, value in problem.to_table().items():
            parts.append(f"{key} = {_toml_value(value)}\n")
    return "".join(parts)


def write(root: Path, problems: list[Problem]) -> None:
    (root / MANIFEST).write_text(render(problems), encoding="utf-8")
