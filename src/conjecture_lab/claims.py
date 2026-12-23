"""claims.toml and novelty.toml: what a problem establishes, in a form a script can check.

`problems/<slug>/claims.toml` has one `[[claim]]` per established statement. The check ties
each claim to the recorded data (`bind`), and `probe` shows that the verify script would
notice a better value than the one recorded. `novelty.toml` records the searches and one-step
constructions behind a claim that something is new, and a receipt in `reviews/<slug>/` records
that another account redid them blind (METHOD.md section 10).
"""

from __future__ import annotations

import copy
import datetime as dt
import hashlib
import json
import re
import tempfile
import tomllib
from collections.abc import Callable
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

from conjecture_lab import receipts
from conjecture_lab.manifest import MANIFEST, SAT_PROOFS, Problem

CLAIMS = "claims.toml"
NOVELTY = "novelty.toml"
PENDING = "pending"  # `claims` in status.toml: this problem has no claims.toml yet

KINDS = ("upper", "lower", "exact", "range", "existence", "nonexistence")
VALUELESS = frozenset({"existence", "nonexistence"})
METHODS = ("witness", "exhaustive", "lrat", "lean", "written-proof")
LEVELS = ("none", "candidate", "new-reviewed")
LEVEL_LABEL = {"none": "nothing new claimed", "candidate": "candidate", "new-reviewed": "new (reviewed)"}
# How strong each kind of checking is; the two at 2 differ in kind, not in strength.
CHECK_RANK = {"unchecked": 0, "off-ci": 1, "ci-own-checker": 2, "ci-scheduled": 2, "ci": 3}
assert set(CHECK_RANK) == set(SAT_PROOFS)

SOURCES = (
    "leaps-in-bounds",
    "zerothesis",
    "zenodo",
    "oeis",
    "arxiv-12-months",
    "github",
    "house-of-graphs",
    "surveys-tables",
    "google-scholar",
    "record-holder",
)
CONSTRUCTIONS = ("doubling", "product", "direct-sum", "recursive", "deletion", "table", "corollary")

_REQUIRED: dict[str, type] = {
    "id": str,
    "statement": str,
    "quantity": str,
    "kind": str,
    "value": str,
    "method": str,
    "check": str,
    "novelty": str,
    "previous_best": str,
    "previous_best_source": str,
}
_OPTIONAL: dict[str, type] = {
    "parameters": dict,
    "strict": bool,
    "verify": str,
    "record": str,
    "bind": dict,
    "from": list,
    "no_probe": str,
}
_ID_RE = re.compile(r"[a-z][a-z0-9_]*")
_VALUE_RE = re.compile(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?")
_COMMIT_RE = re.compile(r"[0-9a-f]{40}")
# Words that say a result is new, unless a "not", "not a", "no" or "nothing" stands right before.
_NEW_RE = re.compile(
    r"(?i)(?<!\bnot )(?<!\bnot a )(?<!\bno )(?<!\bnothing )\b(?:new|novel|first(?= (?:known|explicit|proof|"
    r"example|construction|exact|published)))\b"
)


class ClaimsError(Exception):
    """A claims.toml or novelty.toml that cannot be read."""


@dataclass(frozen=True)
class Claim:
    id: str
    statement: str
    quantity: str
    kind: str
    value: str
    method: str
    check: str
    novelty: str
    previous_best: str
    previous_best_source: str
    parameters: dict = field(default_factory=dict)
    strict: bool = False
    verify: str = ""
    record: str = ""
    bind: dict = field(default_factory=dict)
    parts: tuple[str, ...] = ()
    no_probe: str = ""

    def sha256(self) -> str:
        """The hash a novelty receipt pins: everything but the level the receipt grants."""
        entry = {k: v for k, v in self.__dict__.items() if k != "novelty"}
        return hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _toml(text: str, where: str) -> dict:
    try:
        return tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise ClaimsError(f"{where} is not valid TOML: {exc}") from exc


# claims.toml ----------------------------------------------------------------------------


def _pointer_error(spec: object) -> str | None:
    """A `bind` entry is a JSON pointer, or { at = pointer, plus = int } when the record
    holds, say, n and the claim is n + 1."""
    if isinstance(spec, dict):
        if set(spec) != {"at", "plus"} or not _is_int(spec["plus"]):
            return "must be a JSON pointer or { at = \"/pointer\", plus = <int> }"
        spec = spec["at"]
    if not isinstance(spec, str) or not spec.startswith("/"):
        return "must be a JSON pointer starting with '/'"
    return None


def _worded(statement: str, value: str) -> re.Match | None:
    """Where a statement gives the value: it must be the last number in it, as in
    "T(16,7,4) <= 107", so that a parameter is never taken for the bound."""
    numbers = list(re.finditer(r"(?<![\w.])-?\d+(?:/\d+)?(?![\w/]|\.\d)", statement))
    return numbers[-1] if numbers and numbers[-1].group() == value else None


def _entry_errors(raw: object) -> list[str]:
    if not isinstance(raw, dict):
        return ["must be a table"]
    known = {**_REQUIRED, **_OPTIONAL}
    errors = [f"unknown key `{k}`" for k in sorted(set(raw) - set(known))]
    errors += [f"missing `{k}`" for k in _REQUIRED if k not in raw]
    errors += [
        f"`{k}` must be {known[k].__name__}"
        for k, v in raw.items()
        if k in known and not isinstance(v, known[k])
    ]
    if errors:
        return errors
    for key, allowed in (("kind", KINDS), ("method", METHODS), ("check", SAT_PROOFS), ("novelty", LEVELS)):
        if raw[key] not in allowed:
            errors.append(f"`{key}` must be one of {', '.join(allowed)}, got {raw[key]!r}")
    if not _ID_RE.fullmatch(raw["id"]):
        errors.append(f"`id` must match {_ID_RE.pattern}")
    for key in ("statement", "quantity"):
        if not raw[key].strip() or "\n" in raw[key]:
            errors.append(f"`{key}` must be one non-empty line")
    if raw["kind"] in VALUELESS:
        if raw["value"]:
            errors.append(f"kind {raw['kind']!r} has no value; leave `value` empty")
    elif not _VALUE_RE.fullmatch(raw["value"]):
        errors.append('`value` must be an integer or a fraction written "a/b"')
    if raw["previous_best"] and not _VALUE_RE.fullmatch(raw["previous_best"]):
        errors.append('`previous_best` must be empty, an integer or a fraction written "a/b"')
    if raw["previous_best"] and not raw["previous_best_source"].strip():
        errors.append("`previous_best` needs `previous_best_source`: where it was read, and when")
    if raw.get("strict") and raw["kind"] not in ("upper", "lower"):
        errors.append("`strict` applies only to upper and lower bounds")
    for name, value in raw.get("parameters", {}).items():
        if not (_is_int(value) or isinstance(value, str)):
            errors.append(f"parameter `{name}` must be an integer or a string")
    for name, spec in raw.get("bind", {}).items():
        if name not in ("value", "statement") and name not in raw.get("parameters", {}):
            errors.append(f"`bind.{name}` names neither `value`, `statement` nor a parameter")
        if name == "statement" and (isinstance(spec, dict) or not _worded(raw["statement"], raw["value"])):
            errors.append("`bind.statement` is a plain pointer, for a statement whose last number is the value")
        if problem := _pointer_error(spec):
            errors.append(f"`bind.{name}` {problem}")
    if not all(isinstance(part, str) for part in raw.get("from", [])):
        errors.append("`from` must list claim ids")
    return errors


def parse(text: str, where: str = CLAIMS) -> list[Claim]:
    data = _toml(text, where)
    if set(data) != {"claim"} or not isinstance(data["claim"], list) or not data["claim"]:
        raise ClaimsError(f"{where} must hold one or more [[claim]] tables and nothing else")
    errors, claims = [], []
    for number, raw in enumerate(data["claim"], 1):
        found = _entry_errors(raw)
        label = raw.get("id") if isinstance(raw, dict) and raw.get("id") else f"entry {number}"
        errors += [f"{where} {label}: {e}" for e in found]
        if not found:
            fields = {k: v for k, v in raw.items() if k != "from"}
            claims.append(Claim(**fields, parts=tuple(raw.get("from", ()))))
    ids = [c.id for c in claims]
    errors += [f"{where}: id {i!r} is used twice" for i in sorted({i for i in ids if ids.count(i) > 1})]
    if errors:
        raise ClaimsError("\n".join(errors))
    return claims


def load(problem: Problem) -> list[Claim] | None:
    """The problem's claims, or None when it has no claims.toml."""
    path = problem.path / CLAIMS
    return parse(path.read_text(encoding="utf-8")) if path.is_file() else None


def resolve(document: object, pointer: str) -> object:
    """The value at a JSON pointer (RFC 6901). Raises KeyError when there is none."""
    node = document
    for raw in pointer.split("/")[1:]:
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(node, list) and re.fullmatch(r"0|[1-9][0-9]*", token) and int(token) < len(node):
            node = node[int(token)]
        elif isinstance(node, dict) and token in node:
            node = node[token]
        else:
            raise KeyError(pointer)
    return node


def _split(spec: str | dict) -> tuple[str, int]:
    return (spec["at"], spec["plus"]) if isinstance(spec, dict) else (spec, 0)


def _same(recorded: object, plus: int, claimed: object) -> bool:
    """Whether the record holds what the claim says. Integers compare as numbers, however each
    side writes them; a float or a boolean never matches."""
    if isinstance(recorded, (bool, float)) or not isinstance(recorded, (int, str)):
        return False
    if _VALUE_RE.fullmatch(str(recorded)) and _VALUE_RE.fullmatch(str(claimed)):
        return Fraction(str(recorded)) + plus == Fraction(str(claimed))
    return plus == 0 and recorded == claimed


def _record_path(problem: Problem, claim: Claim) -> Path | None:
    path = problem.path / claim.record
    inside = claim.record and path.resolve().is_relative_to(problem.path.resolve())
    return path if inside and path.is_file() else None


def _binding_errors(problem: Problem, claim: Claim) -> list[str]:
    if claim.method in ("lean", "written-proof") or (claim.kind == "exact" and claim.parts):
        return []
    if not claim.record:
        return ["needs `record`: the data file its value is read from"]
    path = _record_path(problem, claim)
    if path is None:
        return [f"record {claim.record!r} is not a file in the problem folder"]
    if claim.kind not in VALUELESS and not {"value", "statement"} & set(claim.bind):
        return ["needs `bind.value` (or `bind.statement`): where the record holds the value"]
    if not claim.bind:
        return []
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, ValueError):
        return [f"record {claim.record!r} is not a JSON document, so nothing can be bound to it"]
    errors = []
    for name, spec in claim.bind.items():
        pointer, plus = _split(spec)
        claimed = getattr(claim, name) if name in ("value", "statement") else claim.parameters[name]
        try:
            recorded = resolve(document, pointer)
        except KeyError:
            errors.append(f"{claim.record} has nothing at {pointer} (`bind.{name}`)")
            continue
        if not _same(recorded, plus, claimed):
            shown = f"{str(recorded)[:80]!r}" + (f" + {plus}" if plus else "")
            errors.append(f"says {name} = {claimed!r}, but {claim.record} holds {shown} at {pointer}")
    return errors


def _check_errors(problem: Problem, claim: Claim, by_id: dict[str, Claim]) -> list[str]:
    """Whether the claim may say it is checked the way it says."""
    errors = []
    if claim.verify and claim.verify not in problem.verify:
        errors.append(f"verify {claim.verify!r} is not listed under `verify` in {MANIFEST}")
    if claim.parts:
        parts = [by_id.get(p) for p in claim.parts]
        if claim.kind != "exact" or len(parts) != 2 or None in parts:
            return [*errors, "`from` is for an exact value and names its lower and upper claim, both in this file"]
        if sorted(p.kind for p in parts) != ["lower", "upper"] or any(p.strict for p in parts):
            errors.append("`from` must name one lower and one upper bound, neither strict")
        for part in parts:
            if part.kind in ("lower", "upper") and Fraction(part.value) != Fraction(claim.value):
                errors.append(f"is {claim.value}, but {part.id} gives {part.value}")
            if part.quantity != claim.quantity or part.parameters != claim.parameters:
                errors.append(f"and {part.id} are not about the same quantity and parameters")
        weakest = min(parts, key=lambda p: CHECK_RANK[p.check])
        if CHECK_RANK[claim.check] > CHECK_RANK[weakest.check]:
            errors.append(f"says check = {claim.check!r}, but {weakest.id} is only {weakest.check!r}")
        return errors
    if claim.method == "lrat":
        label = problem.sat_proofs
        if not label:
            errors.append(f"rests on SAT proofs, but {MANIFEST} has no `sat_proofs` for this problem")
        elif claim.check != label and CHECK_RANK[claim.check] >= CHECK_RANK[label]:
            errors.append(f"says check = {claim.check!r}, but `sat_proofs` in {MANIFEST} is {label!r}")
    elif claim.check in ("ci-scheduled", "ci-own-checker"):
        errors.append(f"check = {claim.check!r} is only for method 'lrat'")
    if claim.method == "written-proof" and claim.check.startswith("ci"):
        errors.append("a written proof is not checked in CI; say off-ci (a named reviewer read it) or unchecked")
    if claim.method == "lean" and claim.check == "ci" and not problem.lean_theorems:
        errors.append(f"says Lean checks it, but {MANIFEST} lists no `lean_theorems`")
    if claim.method not in ("lean", "written-proof") and claim.check.startswith("ci") and not claim.verify:
        errors.append(f"check = {claim.check!r} needs `verify`: the script that checks it")
    return errors


def check_problem(root: Path, problem: Problem) -> list[str]:
    """Every rule for claims.toml, novelty.toml and novelty receipts that runs no script."""
    name = problem.slug
    if not problem.path.is_dir():
        return []
    path = problem.path / CLAIMS
    if problem.claims not in ("", PENDING):
        return [f"{name}: `claims` in {MANIFEST} may only be {PENDING!r}"]
    if not path.is_file():
        if problem.status in ("partial", "proved", "disproved") and problem.claims != PENDING:
            return [
                f"{name}: status {problem.status} needs {CLAIMS} (README.md gives the format); "
                f"until it is written, set claims = {PENDING!r} in {MANIFEST}"
            ]
        return []
    errors = []
    if problem.claims == PENDING:
        errors.append(f"{name}: has {CLAIMS}, so drop claims = {PENDING!r} from {MANIFEST}")
    try:
        claims = load(problem) or []
    except ClaimsError as exc:
        return [*errors, *(f"{name}: {line}" for line in str(exc).splitlines())]
    by_id = {c.id: c for c in claims}
    for claim in claims:
        found = [*_binding_errors(problem, claim), *_check_errors(problem, claim, by_id)]
        errors += [f"{name}: claim {claim.id} {e}" for e in found]
    errors += [f"{name}: {e}" for e in _novelty_errors(root, problem, claims)]
    if (word := _NEW_RE.search(problem.claim)) and not any(c.novelty == "new-reviewed" for c in claims):
        errors.append(
            f"{name}: the claim in {MANIFEST} says {word.group(0)!r}, but no claim in {CLAIMS} is "
            "new-reviewed (METHOD.md section 10)"
        )
    return errors


# Probes: would the verify script notice a better value? ---------------------------------


def _better(claim: Claim, recorded: object, in_words: bool) -> object:
    """The recorded value, or the number in the recorded statement, moved one step in the
    direction that would make a stronger claim."""
    step = -1 if claim.kind == "upper" else 1
    if in_words:
        place = _worded(recorded, claim.value)
        return f"{recorded[:place.start()]}{Fraction(claim.value) + step}{recorded[place.end():]}"
    if isinstance(recorded, int):
        return recorded + step
    return str(Fraction(recorded) + step)


def probe(root: Path, problem: Problem, run: Callable[..., tuple[int, str]]) -> list[str]:
    """For each claim a verify script checks: the script accepts a copy of the record and
    rejects the same copy with a value one better than recorded. `run(script, path)` returns
    the exit code and output. The unchanged copy runs first, so that a rejection cannot come
    from the file merely standing in another folder."""
    try:
        claims = load(problem) or []
    except ClaimsError:
        return []  # reported by check_problem
    errors: list[str] = []
    copies: dict[tuple[str, str], bool] = {}
    with tempfile.TemporaryDirectory(prefix="claim-probe-") as tmp:
        for claim in claims:
            path = _record_path(problem, claim)
            name = "value" if "value" in claim.bind else "statement"
            if not claim.verify or claim.no_probe or name not in claim.bind or path is None:
                continue
            where = f"{problem.slug}: claim {claim.id}"
            script = problem.path / claim.verify
            document = json.loads(path.read_text(encoding="utf-8"))
            pointer, _ = _split(claim.bind[name])
            try:
                better = _better(claim, resolve(document, pointer), name == "statement")
            except (KeyError, ValueError, TypeError, AttributeError):
                continue  # reported by check_problem
            key = (claim.verify, claim.record)
            if key not in copies:
                same = Path(tmp) / f"{len(copies)}-same" / path.name
                same.parent.mkdir()
                same.write_text(json.dumps(document), encoding="utf-8")
                code, output = run(script, str(same))
                copies[key] = code == 0
                if code != 0:
                    errors.append(
                        f"{where}: {claim.verify} rejects an unchanged copy of {claim.record}, so it "
                        f"cannot be tested with a wrong value\n{output}".rstrip()
                    )
            if not copies[key]:
                continue
            doctored = copy.deepcopy(document)
            parent, _, last = pointer.rpartition("/")
            holder = resolve(doctored, parent) if parent else doctored
            holder[int(last) if isinstance(holder, list) else last.replace("~1", "/").replace("~0", "~")] = better
            wrong = Path(tmp) / f"{claim.id}-better" / path.name
            wrong.parent.mkdir()
            wrong.write_text(json.dumps(doctored), encoding="utf-8")
            code, _ = run(script, str(wrong))
            if code == 0:
                errors.append(
                    f"{where}: {claim.verify} accepts {claim.record} with {better!r} at {pointer}, one "
                    "better than recorded, so it does not check this claim"
                )
    return errors


# Novelty --------------------------------------------------------------------------------


def _entries_errors(record: dict, key: str, field_name: str, required: tuple[str, ...], text_keys: tuple[str, ...]) -> list[str]:
    """Each required source or construction has an entry that says what was done, or why it
    cannot apply."""
    rows = record.get(key, [])
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        return [f"`{key}` must be a list of tables"]
    errors, seen = [], set()
    for row in rows:
        name = row.get(field_name)
        if name not in required:
            errors.append(f"unknown {field_name} {name!r} (one of {', '.join(required)})")
            continue
        extra = sorted(set(row) - {field_name, "not_applicable", "reaches", *text_keys})
        if extra:
            errors.append(f"{name}: unknown keys {', '.join(extra)}")
        if "not_applicable" in row:
            if not str(row["not_applicable"]).strip() or any(k in row for k in text_keys):
                errors.append(f"{name}: not_applicable needs a reason and stands alone")
        else:
            errors += [f"{name}: missing `{k}`" for k in text_keys if not str(row.get(k, "")).strip()]
            if key == "construction" and row.get("reaches") not in ("yes", "no"):
                errors.append(f"{name}: `reaches` must say yes or no: does it reach the claimed value?")
        seen.add(name)
    missing = [name for name in required if name not in seen]
    if missing:
        errors.append(f"no entry for {', '.join(missing)}; a source that cannot apply says why")
    return errors


def record_errors(record: object) -> list[str]:
    """Whether one novelty record is complete (METHOD.md section 10)."""
    if not isinstance(record, dict):
        return ["must be a table"]
    errors = [
        f"unknown key `{k}`"
        for k in sorted(set(record) - {"claim", "date", "account", "model", "search", "construction"})
    ]
    errors += [f"missing `{k}`" for k in ("claim", "account", "model") if not str(record.get(k, "")).strip()]
    if not isinstance(record.get("date"), dt.date):
        errors.append("`date` must be a TOML date")
    elif record["date"] > dt.date.today():
        errors.append("`date` is in the future")
    errors += _entries_errors(record, "search", "source", SOURCES, ("query", "found"))
    errors += _entries_errors(record, "construction", "kind", CONSTRUCTIONS, ("tried", "result"))
    return errors


def _reaching(record: dict) -> list[str]:
    return [row["kind"] for row in record.get("construction", []) if row.get("reaches") == "yes"]


def load_records(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    data = _toml(path.read_text(encoding="utf-8"), path.name)
    if set(data) - {"record"} or not isinstance(data.get("record", []), list):
        raise ClaimsError(f"{path.name} must hold [[record]] tables and nothing else")
    return data.get("record", [])


def _novelty_errors(root: Path, problem: Problem, claims: list[Claim]) -> list[str]:
    try:
        records = load_records(problem.path / NOVELTY)
    except ClaimsError as exc:
        return [str(exc)]
    errors = []
    ids = {c.id for c in claims}
    for record in records:
        label = record.get("claim") if isinstance(record, dict) else None
        if label not in ids:
            errors.append(f"{NOVELTY} has a record for {label!r}, which is not a claim in {CLAIMS}")
        errors += [f"{NOVELTY} {label}: {e}" for e in record_errors(record)]
    if errors:
        return errors
    for claim in claims:
        if claim.novelty == "none":
            continue
        own = [r for r in records if r["claim"] == claim.id]
        if not own:
            errors.append(f"claim {claim.id} is {claim.novelty!r} and needs a record in {NOVELTY}")
        for record in own:
            if kinds := _reaching(record):
                errors.append(
                    f"claim {claim.id} is reached by a one-step construction ({', '.join(kinds)}), "
                    "so its novelty must be 'none'"
                )
        if claim.novelty == "new-reviewed":
            errors += [f"claim {claim.id}: {e}" for e in _receipt_errors(root, problem, claim, own)]
    return errors


_RECEIPT: dict[str, type] = {
    "problem": str,
    "claim_id": str,
    "claim_sha256": str,
    "commit": str,
    "date": dt.date,
    "author_account": str,
    "author_model": str,
    "reviewer_account": str,
    "reviewer_model": str,
    "blind_record": str,
    "blind_commit": str,
    "comparison": str,
    "verdict": str,
}


def receipt_path(problem: Problem, claim: Claim) -> str:
    return f"reviews/{problem.slug}/novelty-{claim.id}.toml"


def _same_name(a: str, b: str) -> bool:
    return receipts._normalize(a) == receipts._normalize(b)


def _receipt_errors(root: Path, problem: Problem, claim: Claim, own: list[dict]) -> list[str]:
    where = receipt_path(problem, claim)
    if not (root / where).is_file():
        return [f"novelty 'new-reviewed' needs the receipt {where}"]
    try:
        data = _toml((root / where).read_text(encoding="utf-8"), where)
    except ClaimsError as exc:
        return [str(exc)]
    errors = [f"{where}: unknown key `{k}`" for k in sorted(set(data) - set(_RECEIPT))]
    errors += [
        f"{where}: `{k}` must be a non-empty {kind.__name__}"
        for k, kind in _RECEIPT.items()
        if not isinstance(data.get(k), kind) or data[k] == ""
    ]
    if errors:
        return errors
    if (data["problem"], data["claim_id"]) != (problem.slug, claim.id):
        errors.append(f"{where} is for {data['problem']}/{data['claim_id']}")
    if data["claim_sha256"] != claim.sha256():
        errors.append(f"{where} covers another version of the claim (it is now {claim.sha256()})")
    if data["verdict"] != "new":
        errors.append(f"{where}: the verdict is {data['verdict']!r}, so the claim is not new")
    if data["date"] > dt.date.today():
        errors.append(f"{where} is dated in the future")
    if _same_name(data["reviewer_account"], data["author_account"]):
        errors.append(f"{where}: the reviewer must not be the author")
    if _same_name(data["reviewer_model"], data["author_model"]) and not _same_name(data["reviewer_model"], receipts.HUMAN):
        errors.append(f"{where}: a different model (or a person) must redo the search")
    if not any(_same_name(r["account"], data["author_account"]) for r in own):
        errors.append(f"{where}: {NOVELTY} has no record by the author account {data['author_account']!r}")

    blind = root / data["blind_record"]
    if not blind.resolve().is_relative_to((root / "reviews" / problem.slug).resolve()) or not blind.is_file():
        return [*errors, f"{where}: blind_record must be a file in reviews/{problem.slug}/"]
    try:
        redone = [r for r in load_records(blind) if isinstance(r, dict) and r.get("claim") == claim.id]
    except ClaimsError as exc:
        return [*errors, str(exc)]
    if len(redone) != 1:
        return [*errors, f"{data['blind_record']} must hold exactly one record for {claim.id}"]
    errors += [f"{data['blind_record']}: {e}" for e in record_errors(redone[0])]
    if not _same_name(str(redone[0].get("account", "")), data["reviewer_account"]):
        errors.append(f"{data['blind_record']} is not by the reviewer account {data['reviewer_account']!r}")
    if kinds := _reaching(redone[0]):
        errors.append(f"{data['blind_record']}: {', '.join(kinds)} reaches the value, so the claim is not new")

    for key in ("commit", "blind_commit"):
        if not _COMMIT_RE.fullmatch(data[key]):
            errors.append(f"{where}: `{key}` must be a full 40-character commit hash")
        elif receipts._git(root, "merge-base", "--is-ancestor", data[key], "HEAD").returncode != 0:
            errors.append(f"{where}: {key} {data[key][:12]} is not in this branch's history")
    if not errors:
        shown = receipts._git(root, "show", f"{data['blind_commit']}:{data['blind_record']}")
        if shown.returncode != 0 or shown.stdout != blind.read_text(encoding="utf-8"):
            errors.append(f"{data['blind_record']} is not as the reviewer committed it in {data['blind_commit'][:12]}")
        elif receipts._git(root, "cat-file", "-e", f"{data['blind_commit']}:{where}").returncode == 0:
            errors.append(f"{where}: the blind record must be committed before the receipt")
    return errors


def stale(root: Path, problems: list[Problem], days: int, today: dt.date) -> list[str]:
    """Claims above `none` whose newest search is more than `days` old, or has no record."""
    lines = []
    for problem in problems:
        for claim in load(problem) or []:
            if claim.novelty == "none":
                continue
            records = load_records(problem.path / NOVELTY)
            for blind in sorted((root / "reviews" / problem.slug).glob("novelty-*-blind.toml")):
                records = records + load_records(blind)
            dates = [r["date"] for r in records if r.get("claim") == claim.id and isinstance(r.get("date"), dt.date)]
            if not dates:
                lines.append(f"{problem.slug} {claim.id}: no novelty search on record")
            elif (age := (today - max(dates)).days) > days:
                lines.append(f"{problem.slug} {claim.id}: last searched {max(dates)}, {age} days ago")
    return lines


def novelty_label(problem: Problem) -> str:
    """The README cell: the highest level any claim has."""
    try:
        claims = load(problem)
    except ClaimsError:
        return "claim file unreadable"
    if not claims:
        return "no claim file yet" if problem.status in ("partial", "proved", "disproved") else "none"
    return LEVEL_LABEL[max((c.novelty for c in claims), key=LEVELS.index)]
