"""claims.toml and novelty.toml: what a problem establishes, in a form a script can check.

`problems/<slug>/claims.toml` has one `[[claim]]` per established statement. The check ties
each claim to the recorded data (`bind`). `probe` runs the verify script on that data: it must
print the claim's statement, and must reject the data with a better value. `novelty.toml` records the searches and one-step
constructions behind a claim that something is new, and a receipt in `reviews/<slug>/` records
that another account redid them blind (METHOD.md section 10).
"""

from __future__ import annotations

import copy
import datetime as dt
import gzip
import hashlib
import json
import re
import subprocess
import tempfile
import tomllib
from collections.abc import Callable
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

from conjecture_lab import proofs, receipts
from conjecture_lab.manifest import MANIFEST, SAT_PROOFS, Problem

CLAIMS = "claims.toml"
NOVELTY = "novelty.toml"
# `claims` in status.toml, for a problem with no claims.toml yet; the second when its claim
# calls something new, which nobody has reviewed
PENDING = "pending"
PENDING_NEW = "pending-new"

KINDS = ("upper", "lower", "exact", "range", "existence", "nonexistence")
VALUELESS = frozenset({"existence", "nonexistence"})
WORDED = VALUELESS | {"range"}  # kinds whose statement is written out, not built from the fields
RELATION = {
    ("upper", False): "<=",
    ("upper", True): "<",
    ("lower", False): ">=",
    ("lower", True): ">",
    ("exact", False): "=",
}
UNBOUND = ("lean", "written-proof")  # methods with no data for a script to read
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
    "ai-trackers",
    "forward-citations",
)
# How much of a source was read. `partly` needs `gap`, which says what was left out.
READ = ("full", "partly", "no")
# Google Scholar answers agents with a human check, so another citation index may stand in for it.
STAND_IN = {"google-scholar": "forward-citations"}
# Search engines and trackers cover every subject, so `not_applicable` is no answer for them: say `read = "no"`.
# (A work that nothing cites yet has no forward citations, so that source is not in this list.)
ALWAYS_APPLY = ("zenodo", "arxiv-12-months", "github", "google-scholar", "ai-trackers")
CONSTRUCTIONS = ("doubling", "product", "direct-sum", "recursive", "deletion", "table", "corollary")

_REQUIRED: dict[str, type] = {
    "id": str,
    "kind": str,
    "value": str,
    "method": str,
    "check": str,
    "novelty": str,
    "previous_best": str,
    "previous_best_source": str,
}
_OPTIONAL: dict[str, type] = {
    "statement": str,
    "quantity": str,
    "parameters": dict,
    "strict": bool,
    "verify": str,
    "record": str,
    "bind": dict,
    "from": list,
    "no_probe": str,
    "rests_on": str,
}
_ID_RE = re.compile(r"[a-z][a-z0-9_]*")
_VALUE_RE = re.compile(r"-?(?:0|[1-9][0-9]{0,999})(?:/[1-9][0-9]{0,999})?")
_BEST_RE = re.compile(rf"(<=|<|>=|>|=) ({_VALUE_RE.pattern})")  # "> 1048"
_RECORD_RE = re.compile(r"[\w.-]+(?:/[\w.-]+)*")
_COMMIT_RE = re.compile(r"[0-9a-f]{40}")
# Words that say a result is new, unless a negation stands within the four words before them in
# the same clause ("not claimed as new", "neither new nor exact").
_NEW_RE = re.compile(
    r"(?i)\b(?:new(?:ly)?|novel|first-ever|previously (?:unknown|unrecorded)|improv(?:e|es|ed|ing)|"
    r"first(?= (?:known|explicit|proof|example|construction|exact|published|certified|lower|upper|bounds?|values?)))\b"
)
_NOT_RE = re.compile(r"(?i)^(?:not?|nothing|never|neither|nor|none|without|cannot|\w+n't)$")


class ClaimsError(Exception):
    """A claims.toml or novelty.toml that cannot be read."""


@dataclass(frozen=True)
class Claim:
    id: str
    kind: str
    value: str
    method: str
    check: str
    novelty: str
    previous_best: str
    previous_best_source: str
    statement: str = ""
    quantity: str = ""
    parameters: dict = field(default_factory=dict)
    strict: bool = False
    verify: str = ""
    record: str = ""
    bind: dict = field(default_factory=dict)
    parts: tuple[str, ...] = ()
    no_probe: str = ""
    rests_on: str = ""  # cited theorems and written proofs that no script checks

    def sha256(self) -> str:
        """The hash a novelty receipt pins: everything but the level the receipt grants."""
        entry = {k: v for k, v in self.__dict__.items() if k != "novelty"}
        return hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()


    def in_words(self) -> str:
        """What the claim says. For a bound or an exact value this is built from the fields, so
        the direction, the strictness, the parameters and the value cannot disagree with it."""
        if self.kind in WORDED:
            return self.statement
        return f"{_instance(self.quantity, self.parameters)} {RELATION[self.kind, self.strict]} {self.value}"


def _instance(quantity: str, parameters: dict) -> str:
    """`W(r,k)` with r = 4 and k = 3 is `W(4,3)`."""
    if not parameters:
        return quantity
    names = "|".join(sorted(map(re.escape, parameters), key=len, reverse=True))
    return re.sub(
        rf"(?<![A-Za-z0-9])(?:{names})(?![A-Za-z0-9])", lambda m: str(parameters[m.group()]), quantity
    )


def says_new(text: str) -> str:
    """The first word in `text` that calls something new and is not negated, or ""."""
    for match in _NEW_RE.finditer(text):
        clause = re.split(r"[.;:,()]\s|[()]", text[: match.start()])[-1]
        if not any(_NOT_RE.match(word) for word in clause.split()[-4:]):
            return match.group(0)
    return ""


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _toml(source: Path | bytes, where: str) -> dict:
    try:
        return tomllib.loads((source if isinstance(source, bytes) else source.read_bytes()).decode("utf-8"))
    except (ValueError, RecursionError) as exc:  # not UTF-8, not TOML, or too long or deep to read
        raise ClaimsError(f"{where} is not valid TOML: {exc}") from exc


# claims.toml ----------------------------------------------------------------------------


def _pointer_error(spec: object) -> str | None:
    """A `bind` entry is a JSON pointer, or { at = pointer, plus = int } when the record
    holds, say, n and the claim is n + 1."""
    if isinstance(spec, dict):
        if set(spec) != {"at", "plus"} or spec["plus"] not in (1, -1) or not _is_int(spec["plus"]):
            return "must be a JSON pointer or { at = \"/pointer\", plus = 1 or -1 }"
        spec = spec["at"]
    if not isinstance(spec, str) or not spec.startswith("/"):
        return "must be a JSON pointer starting with '/'"
    return None


def _worded(statement: str, value: str) -> re.Match | None:
    """Where a statement gives the value: the last number in it, as in "T(16,7,4) <= 107", so
    that a parameter is never taken for the bound."""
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
    needed, other = ("statement", "quantity") if raw["kind"] in WORDED else ("quantity", "statement")
    if not raw.get(needed, "").strip() or "\n" in raw[needed]:
        errors.append(f"kind {raw['kind']!r} needs `{needed}`, one non-empty line")
    if other in raw:
        errors.append(f"kind {raw['kind']!r} takes no `{other}`" + (
            "; its statement is built from the other fields" if other == "statement" else ""))
    if raw["kind"] == "range" and not _worded(raw.get("statement", ""), raw["value"]):
        errors.append("a range claim's `statement` must end in its value: the last number checked")
    if raw["kind"] in VALUELESS:
        if raw["value"]:
            errors.append(f"kind {raw['kind']!r} has no value; leave `value` empty")
    elif not _VALUE_RE.fullmatch(raw["value"]):
        errors.append('`value` must be an integer or a fraction written "a/b"')
    best = _BEST_RE.fullmatch(raw["previous_best"])
    if raw["previous_best"] and not best:
        errors.append('`previous_best` must be empty or a relation and a value, such as "> 1048" or "= 9"')
    if best and (wrong := {"upper": ">", "lower": "<"}.get(raw["kind"])) and best[1].startswith(wrong):
        errors.append(f"`previous_best` {raw['previous_best']!r} bounds the other side")
    if raw["previous_best"] and not raw["previous_best_source"].strip():
        errors.append("`previous_best` needs `previous_best_source`: where it was read, and when")
    if raw.get("strict") and raw["kind"] not in ("upper", "lower"):
        errors.append("`strict` applies only to upper and lower bounds")
    for name, value in raw.get("parameters", {}).items():
        if not (_is_int(value) or isinstance(value, str)):
            errors.append(f"parameter `{name}` must be an integer or a string")
        elif name in ("value", "statement"):
            errors.append(f"a parameter may not be called `{name}`")
        elif _instance(raw.get("quantity", ""), {name: "\0"}) == raw.get("quantity", ""):
            errors.append(f"parameter `{name}` does not occur in `quantity`")
    for name, spec in raw.get("bind", {}).items():
        if name not in ("value", "statement") and name not in raw.get("parameters", {}):
            errors.append(f"`bind.{name}` names neither `value`, `statement` nor a parameter")
        if name != "value" and isinstance(spec, dict):
            errors.append(f"`bind.{name}` must be a plain pointer; only the value may be off by one")
        if problem := _pointer_error(spec):
            errors.append(f"`bind.{name}` {problem}")
    places = [str(_split(s)[0]) for s in raw.get("bind", {}).values() if not _pointer_error(s)]
    if len(set(places)) < len(places):
        errors.append("`bind` uses one pointer twice; the value and each parameter need their own")
    if raw["method"] in UNBOUND and (used := [k for k in ("bind", "record", "verify", "no_probe") if k in raw]):
        errors.append(f"method {raw['method']!r} is not checked by a script, so leave out {', '.join(used)}")
    if raw.get("record") and (
        not _RECORD_RE.fullmatch(raw["record"]) or {".", ".."} & set(raw["record"].split("/"))
    ):
        errors.append("`record` must be a plain path inside the problem folder")
    if raw["method"] == "witness" and raw["kind"] in ("exact", "nonexistence", "range") and "from" not in raw:
        errors.append(f"one witness does not show a claim of kind {raw['kind']!r}")
    if raw["method"] == "lrat" and raw["kind"] == "exact" and "from" not in raw:
        errors.append("a refutation gives one bound; an exact value names both bounds in `from`")
    if not all(isinstance(part, str) for part in raw.get("from", [])):
        errors.append("`from` must list claim ids")
    return errors


def parse(source: Path | bytes, where: str = CLAIMS) -> list[Claim]:
    data = _toml(source, where)
    if set(data) != {"claim"} or not isinstance(data["claim"], list) or not data["claim"]:
        raise ClaimsError(f"{where} must hold one or more [[claim]] tables and nothing else")
    errors, claims = [], []
    for number, raw in enumerate(data["claim"], 1):
        found = _entry_errors(raw)
        label = raw["id"] if isinstance(raw, dict) and isinstance(raw.get("id"), str) else f"entry {number}"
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
    return parse(path) if path.is_file() else None


def resolve(document: object, pointer: str) -> object:
    """The value at a JSON pointer (RFC 6901). Raises KeyError when there is none."""
    node = document
    for raw in pointer.split("/")[1:]:
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(node, list) and re.fullmatch(r"0|[1-9][0-9]{0,17}", token) and int(token) < len(node):
            node = node[int(token)]
        elif isinstance(node, dict) and token in node:
            node = node[token]
        else:
            raise KeyError(pointer)
    return node


def _split(spec: str | dict) -> tuple[str, int]:
    return (spec["at"], spec["plus"]) if isinstance(spec, dict) else (spec, 0)


def _is_pair(recorded: object) -> bool:
    """A fraction p/q kept as [p, q]."""
    return isinstance(recorded, list) and len(recorded) == 2 and all(map(_is_int, recorded)) and recorded[1] > 0


def _same(recorded: object, plus: int, claimed: object) -> bool:
    """Whether the record holds what the claim says. Integers compare as numbers, however each
    side writes them, and [p, q] is the fraction p/q; a float or a boolean never matches."""
    if _is_pair(recorded):
        recorded = f"{recorded[0]}/{recorded[1]}"
    if isinstance(recorded, (bool, float)) or not isinstance(recorded, (int, str)):
        return False
    if _VALUE_RE.fullmatch(str(recorded)) and _VALUE_RE.fullmatch(str(claimed)):
        return Fraction(str(recorded)) + plus == Fraction(str(claimed))
    return plus == 0 and recorded == claimed


def _record_path(problem: Problem, claim: Claim) -> Path | None:
    path = problem.path / claim.record
    # a link would let one record stand under two names
    plain = claim.record and path.resolve() == problem.path.resolve() / claim.record
    return path if plain and path.is_file() else None


def _binding_errors(problem: Problem, claim: Claim) -> list[str]:
    if claim.method in UNBOUND or claim.parts:
        return []
    if not claim.record:
        return ["needs `record`: the data file its value is read from"]
    path = _record_path(problem, claim)
    if path is None:
        return [f"record {claim.record!r} is not a file in the problem folder"]
    if claim.kind not in VALUELESS and not {"value", "statement"} & set(claim.bind):
        return ["needs `bind.value` (or `bind.statement`): where the record holds the value"]
    if not claim.verify and (loose := sorted(set(claim.parameters) - set(claim.bind))):
        return [f"has no script to print it, so `bind` must also name {', '.join(loose)}"]
    if not claim.bind:
        return []
    try:
        document = json.loads(proofs.read_record(path))
    except (UnicodeDecodeError, ValueError):
        return [f"record {claim.record!r} is not a JSON document, so nothing can be bound to it"]
    errors = []
    for name, spec in claim.bind.items():
        pointer, plus = _split(spec)
        claimed = {"value": claim.value, "statement": claim.in_words(), **claim.parameters}[name]
        try:
            recorded = resolve(document, pointer)
        except KeyError:
            errors.append(f"{claim.record} has nothing at {pointer} (`bind.{name}`)")
            continue
        if not _same(recorded, plus, claimed):
            shown = f"{str(recorded)[:80]!r}" + (f" + {plus}" if plus else "")
            errors.append(f"says {name} = {claimed!r}, but {claim.record} holds {shown} at {pointer}")
    return errors


def _refutation_records(problem: Problem) -> set[str]:
    """The records that pin hashes of refuted CNFs or of their proofs."""
    pinned = proofs.pinned_hashes(problem.path, problem.non_cnf_hash_keys)
    places = [place for where in pinned.cnf.values() for place in where] + pinned.proof_only
    return {place.split(": ", 1)[0] for place in places}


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
        for part in parts:
            if claim.check != part.check and CHECK_RANK[claim.check] >= CHECK_RANK[part.check]:
                errors.append(f"says check = {claim.check!r}, but {part.id} is only {part.check!r}")
        return errors
    if claim.method == "lrat":
        label = problem.sat_proofs
        if not label:
            errors.append(f"rests on SAT proofs, but {MANIFEST} has no `sat_proofs` for this problem")
        elif claim.check != label and CHECK_RANK[claim.check] >= CHECK_RANK[label]:
            errors.append(f"says check = {claim.check!r}, but `sat_proofs` in {MANIFEST} is {label!r}")
    elif claim.check in ("ci-scheduled", "ci-own-checker"):
        errors.append(f"check = {claim.check!r} is only for method 'lrat'")
    elif claim.record and claim.record in _refutation_records(problem):
        errors.append(f"reads {claim.record}, which pins CNF or proof hashes, so its method is 'lrat'")
    if claim.method == "written-proof" and claim.check.startswith("ci"):
        errors.append("a written proof is not checked in CI; say off-ci (a named reviewer read it) or unchecked")
    if claim.method == "lean" and claim.check == "ci" and not (problem.lean_theorems and problem.challenge_sha256):
        errors.append(f"says Lean checks it, but {MANIFEST} lists no `lean_theorems` for a frozen challenge")
    if claim.method not in UNBOUND and claim.check.startswith("ci") and not claim.verify:
        errors.append(f"check = {claim.check!r} needs `verify`: the script that checks it")
    return errors


def check_problem(root: Path, problem: Problem) -> list[str]:
    """Every rule for claims.toml, novelty.toml and novelty receipts that runs no script."""
    name = problem.slug
    if not problem.path.is_dir():
        return []
    path = problem.path / CLAIMS
    if problem.claims not in ("", PENDING, PENDING_NEW):
        return [f"{name}: `claims` in {MANIFEST} may only be {PENDING!r} or {PENDING_NEW!r}"]
    word = "" if problem.status == "withdrawn" else says_new(problem.claim) or says_new(problem.title)
    if not path.is_file():
        claimed = problem.status in ("partial", "proved", "disproved")
        wanted = PENDING_NEW if word else PENDING if claimed else ""
        # an author may choose the stronger mark for a claim that says "new" in other words
        if problem.claims != wanted and not (claimed and problem.claims == PENDING_NEW):
            reason = f"its title or claim says {word!r}" if word else f"status {problem.status} needs {CLAIMS}"
            return [
                f"{name}: {reason} and there is no {CLAIMS} (README.md gives the format); until it is "
                f"written, set claims = {wanted!r} in {MANIFEST}"
                if wanted
                else f"{name}: nothing is claimed, so drop `claims` from {MANIFEST}"
            ]
        return []
    errors = []
    if problem.claims:
        errors.append(f"{name}: has {CLAIMS}, so drop claims = {problem.claims!r} from {MANIFEST}")
    try:
        claims = load(problem) or []
    except ClaimsError as exc:
        return [*errors, *(f"{name}: {line}" for line in str(exc).splitlines())]
    by_id = {c.id: c for c in claims}
    for claim in claims:
        found = [*_binding_errors(problem, claim), *_check_errors(problem, claim, by_id)]
        errors += [f"{name}: claim {claim.id} {e}" for e in found]
    errors += [f"{name}: {e}" for e in _novelty_errors(root, problem, claims)]
    if word and not any(c.novelty == "new-reviewed" for c in claims):
        errors.append(
            f"{name}: the title or claim in {MANIFEST} says {word!r}, but no claim in {CLAIMS} is "
            "new-reviewed (METHOD.md section 10)"
        )
    return errors


# Probes: what does the verify script say about the record, and about a better one? --------


def _better(claim: Claim, recorded: object, in_words: bool, up: bool) -> object:
    """The recorded value, or the number in the recorded statement, moved up or down by one unit
    of its last place: an integer by 1, a fraction written a/b or [a, b] by 1/b."""
    def moved(value: str) -> str:
        top, _, bottom = value.partition("/")
        return str(int(top) + (1 if up else -1)) + (f"/{bottom}" if bottom else "")

    if in_words:
        place = _worded(recorded, claim.value)
        return f"{recorded[:place.start()]}{moved(claim.value)}{recorded[place.end():]}"
    if _is_pair(recorded):
        return [int(moved(str(recorded[0]))), recorded[1]]
    return int(moved(str(recorded))) if isinstance(recorded, int) else moved(recorded)


def _replaced(document: object, pointer: str, value: object) -> object:
    doctored = copy.deepcopy(document)
    parent, _, last = pointer.rpartition("/")
    holder = resolve(doctored, parent) if parent else doctored
    holder[int(last) if isinstance(holder, list) else last.replace("~1", "/").replace("~0", "~")] = value
    return doctored


def _says(output: str, statement: str) -> bool:
    """The output has the line `CLAIM: <statement>` and nothing more on it, so that neither
    "NOT SHOWN: W(3) >= 9" nor "W(3) >= 90" counts."""
    return f"CLAIM: {statement}" in (line.rstrip() for line in output.splitlines())


def probe(root: Path, problem: Problem, run: Callable[..., tuple[int, str]]) -> list[str]:
    """What each claim's verify script does with the claim's record. `run(script, path)` returns
    the exit code and the output. The script must

    - accept a copy of the record and print the line `CLAIM: <statement>`, which ties the direction,
      strictness, parameters and value to what the script says it checked;
    - reject the copy with the value one better than recorded (both ways for an exact value), by
      saying no and not by crashing. A range claim is not tried: the next case may well hold.
    """
    try:
        claims = load(problem) or []
    except ClaimsError:
        return []  # reported by check_problem
    errors: list[str] = []
    accepted: dict[tuple[str, str], str | None] = {}
    with tempfile.TemporaryDirectory(prefix="claim-probe-") as tmp:

        def try_copy(claim: Claim, folder: str, document: bytes) -> tuple[int, str]:
            """The document under the record's name, beside links to the files that stand beside
            the record, since a script may read those too."""
            record = problem.path / claim.record
            target = Path(tmp) / folder / record.name
            target.parent.mkdir()
            for sibling in record.parent.iterdir():
                if sibling.name != record.name:
                    (target.parent / sibling.name).symlink_to(sibling.resolve())
            target.write_bytes(document)
            return run(problem.path / claim.verify, str(target))

        for claim in claims:
            path = _record_path(problem, claim)
            if not claim.verify or path is None:
                continue
            where = f"{problem.slug}: claim {claim.id}"
            key = (claim.verify, claim.record)
            if key not in accepted:
                code, output = try_copy(claim, f"{len(accepted)}-same", path.read_bytes())
                accepted[key] = output if code == 0 else None
                if code != 0:
                    errors.append(f"{where}: {claim.verify} rejects a copy of {claim.record}\n{output}".rstrip())
            if accepted[key] is None:
                continue
            if not _says(accepted[key], claim.in_words()):
                errors.append(
                    f"{where}: {claim.verify} accepts {claim.record} but does not print the line "
                    f"'CLAIM: {claim.in_words()}', so nothing shows that this is what it checked"
                )
                continue
            name = "value" if "value" in claim.bind else "statement"
            if claim.no_probe or name not in claim.bind or claim.kind in WORDED:
                continue
            pointer, _ = _split(claim.bind[name])
            for up in {"upper": (False,), "lower": (True,), "exact": (True, False)}[claim.kind]:
                try:
                    document = json.loads(proofs.read_record(path))
                    better = _better(claim, resolve(document, pointer), name == "statement", up)
                except (KeyError, ValueError, TypeError, AttributeError, ArithmeticError):
                    break  # reported by check_problem
                doctored = json.dumps(_replaced(document, pointer, better)).encode()
                if path.suffix.lower() == ".gz":
                    doctored = gzip.compress(doctored)
                code, output = try_copy(claim, f"{claim.id}-{'up' if up else 'down'}", doctored)
                shown = f"{claim.record} with {better!r} at {pointer}"
                if code == 0:
                    errors.append(f"{where}: {claim.verify} accepts {shown}, so it does not check this claim")
                elif code < 0 or "Traceback (most recent call last)" in output:
                    errors.append(f"{where}: {claim.verify} crashes or times out on {shown} instead of rejecting it")
    return errors


# Novelty --------------------------------------------------------------------------------


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_date(value: object) -> bool:
    return isinstance(value, dt.date) and not isinstance(value, dt.datetime)


def _entries_errors(record: dict, key: str, field_name: str, required: tuple[str, ...], text_keys: tuple[str, ...]) -> list[str]:
    """Each required source or construction has an entry that says what was done, or why it
    cannot apply."""
    rows = record.get(key, [])
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        return [f"`{key}` must be a list of tables"]
    errors, seen = [], set()
    for row in rows:
        name = row.get(field_name)
        if not isinstance(name, str) or name not in required:
            errors.append(f"unknown {field_name} {name!r} (one of {', '.join(required)})")
            continue
        allowed = {"read", "gap"} if key == "search" else {"reaches"}
        extra = sorted(set(row) - {field_name, "not_applicable", *allowed, *text_keys})
        if extra:
            errors.append(f"{name}: unknown keys {', '.join(extra)}")
        if "not_applicable" in row:
            if not _text(row["not_applicable"]) or any(k in row for k in (*text_keys, *allowed)):
                errors.append(f"{name}: not_applicable needs a reason and stands alone")
            if key == "search" and name in ALWAYS_APPLY:
                errors.append(f"{name}: covers every subject, so it cannot be `not_applicable`; search it, or say read = 'no'")
        else:
            errors += [f"{name}: missing `{k}`" for k in text_keys if not _text(row.get(k))]
            if key == "construction" and row.get("reaches") not in ("yes", "no"):
                errors.append(f"{name}: `reaches` must say yes or no: does it reach the claimed value?")
            if key == "search":
                errors += _reading_errors(name, row)
        seen.add(name)
    missing = [name for name in required if name not in seen]
    if missing:
        errors.append(f"no entry for {', '.join(missing)}; a source that cannot apply says why")
    return errors


def _reading_errors(name: str, row: dict) -> list[str]:
    if row.get("read") not in READ:
        return [f"{name}: `read` must be one of {', '.join(READ)}: how much of the source was read?"]
    if row["read"] == "partly" and not _text(row.get("gap")):
        return [f"{name}: read = 'partly' needs `gap`: what was not read"]
    if row["read"] != "partly" and "gap" in row:
        return [f"{name}: `gap` goes with read = 'partly' only"]
    return []


def unread(records: list[dict]) -> list[str]:
    """The sources that apply and that nobody read, in any of these records of one claim. The
    stand-in of a source counts as that source."""
    rows = [row for record in records for row in record.get("search", [])]
    read = {row["source"] for row in rows if "not_applicable" in row or row["read"] != "no"}
    looked_up = {row["source"] for row in rows if row.get("read") in ("full", "partly")}
    return [s for s in SOURCES if s not in read and STAND_IN.get(s) not in looked_up]


def record_errors(record: object) -> list[str]:
    """Whether one novelty record is complete (METHOD.md section 10)."""
    if not isinstance(record, dict):
        return ["must be a table"]
    errors = [
        f"unknown key `{k}`"
        for k in sorted(set(record) - {"claim", "date", "account", "model", "previous_best_quote", "search", "construction"})
    ]
    errors += [f"missing `{k}`" for k in ("claim", "account", "model") if not _text(record.get(k))]
    if "previous_best_quote" in record and not _text(record["previous_best_quote"]):
        errors.append("`previous_best_quote` must be the line or table cell itself; leave it out if there is none")
    if not _is_date(record.get("date")):
        errors.append("`date` must be a TOML date")
    elif record["date"] > dt.date.today():
        errors.append("`date` is in the future")
    errors += _entries_errors(record, "search", "source", SOURCES, ("query", "found"))
    errors += _entries_errors(record, "construction", "kind", CONSTRUCTIONS, ("tried", "result"))
    return errors


def _reaching(record: dict) -> list[str]:
    return [row["kind"] for row in record.get("construction", []) if row.get("reaches") == "yes"]


def load_records(path: Path) -> list[dict]:
    return parse_records(path, path.name) if path.is_file() else []


def parse_records(source: Path | bytes, where: str) -> list[dict]:
    """The complete novelty records in a file; anything less raises ClaimsError."""
    data = _toml(source, where)
    if set(data) - {"record"} or not isinstance(data.get("record", []), list):
        raise ClaimsError(f"{where} must hold [[record]] tables and nothing else")
    errors = []
    for record in data.get("record", []):
        label = record.get("claim") if isinstance(record, dict) else None
        errors += [f"{where} {label}: {e}" for e in record_errors(record)]
    if errors:
        raise ClaimsError("\n".join(errors))
    return data.get("record", [])


def _beats(claim: Claim) -> bool:
    """Whether the claim says more than `previous_best`. Two whole numbers are taken to bound a
    whole-number quantity, where "> 8" and ">= 9" say the same; "8/1" stands for a real 8."""
    if not claim.previous_best or claim.kind in VALUELESS:
        return True
    relation, before = _BEST_RE.fullmatch(claim.previous_best).groups()
    if claim.kind == "exact":
        return relation != "="
    if claim.kind == "range":
        return Fraction(claim.value) > Fraction(before)
    if relation == "=":
        return False
    sign = 1 if claim.kind == "lower" else -1
    whole = "/" not in claim.value + before

    def strength(value: str, strict: bool) -> tuple[Fraction, bool]:
        shifted = sign * Fraction(value) + (strict and whole)
        return shifted, strict and not whole

    return strength(claim.value, claim.strict) > strength(before, relation in ("<", ">"))


def _novelty_errors(root: Path, problem: Problem, claims: list[Claim]) -> list[str]:
    try:
        records = load_records(problem.path / NOVELTY)
    except ClaimsError as exc:
        return str(exc).splitlines()
    ids = {c.id for c in claims}
    errors = [
        f"{NOVELTY} has a record for {r['claim']!r}, which is not a claim in {CLAIMS}"
        for r in records
        if r["claim"] not in ids
    ]
    for claim in claims:
        if claim.novelty == "none":
            continue
        own = [r for r in records if r["claim"] == claim.id]
        if not own:
            errors.append(f"claim {claim.id} is {claim.novelty!r} and needs a record in {NOVELTY}")
        elif missing := unread(own):
            errors.append(
                f"claim {claim.id}: nobody has read {', '.join(missing)}, so its novelty must be 'none' until "
                "someone has (METHOD.md section 10)"
            )
        if own and claim.previous_best and not any("previous_best_quote" in r for r in own):
            errors.append(
                f"claim {claim.id} is {claim.novelty!r} and needs `previous_best_quote` in {NOVELTY}: the line or "
                "table cell that gives the previous best, copied from its source"
            )
        if not _beats(claim):
            errors.append(
                f"claim {claim.id} does not improve on its previous_best {claim.previous_best}, so its "
                "novelty must be 'none'"
            )
        for record in own:
            if kinds := _reaching(record):
                errors.append(
                    f"claim {claim.id} is reached by a one-step construction ({', '.join(kinds)}), "
                    "so its novelty must be 'none'"
                )
        if claim.novelty == "new-reviewed" and claim.check == "unchecked":
            errors.append(f"claim {claim.id} is unchecked, so it cannot be new-reviewed")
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


# METHOD.md section 10: Claude models check each other for correctness, not for novelty.
_CLAUDE = re.compile(r"claude|anthropic|opus|fable|sonnet|haiku", re.IGNORECASE)


def _same_name(a: str, b: str) -> bool:
    return receipts._normalize(a) == receipts._normalize(b)


def _receipt_errors(root: Path, problem: Problem, claim: Claim, own: list[dict]) -> list[str]:
    where = receipt_path(problem, claim)
    if not (root / where).is_file():
        return [f"novelty 'new-reviewed' needs the receipt {where}"]
    try:
        data = _toml(root / where, where)
    except ClaimsError as exc:
        return [str(exc)]
    errors = [f"{where}: unknown key `{k}`" for k in sorted(set(data) - set(_RECEIPT))]
    errors += [
        f"{where}: `{k}` must be a non-empty {kind.__name__}"
        for k, kind in _RECEIPT.items()
        if not (_is_date(data.get(k)) if kind is dt.date else _text(data.get(k)))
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
    if _CLAUDE.search(data["reviewer_model"]):
        errors.append(f"{where}: a Claude model cannot make a claim new; that needs a person or another vendor's model")
    if not any(_by(r, data, "author") for r in own):
        errors.append(
            f"{where}: {NOVELTY} has no record by the author, account {data['author_account']!r} on "
            f"{data['author_model']!r}"
        )

    blind = root / data["blind_record"]
    folder = root.resolve() / "reviews" / problem.slug
    if blind.resolve() != folder / blind.name or data["blind_record"] != f"reviews/{problem.slug}/{blind.name}" or not blind.is_file():
        return [*errors, f"{where}: blind_record must be a file (no link) in reviews/{problem.slug}/"]
    try:
        redone = [r for r in load_records(blind) if r["claim"] == claim.id]
    except ClaimsError as exc:
        return [*errors, *str(exc).splitlines()]
    if len(redone) != 1:
        return [*errors, f"{data['blind_record']} must hold exactly one record for {claim.id}"]
    if not _by(redone[0], data, "reviewer"):
        errors.append(
            f"{data['blind_record']} is not by the reviewer, account {data['reviewer_account']!r} on "
            f"{data['reviewer_model']!r}"
        )
    if any(_same_name(r["account"], data["reviewer_account"]) and r["date"] <= redone[0]["date"] for r in own):
        errors.append(f"{where}: the reviewer had already written in {NOVELTY}, so their search was not blind")
    if data["date"] < redone[0]["date"]:
        errors.append(f"{where} is dated before the reviewer's own search")
    if missing := unread(redone):
        errors.append(f"{data['blind_record']}: the reviewer did not read {', '.join(missing)}")
    if kinds := _reaching(redone[0]):
        errors.append(f"{data['blind_record']}: {', '.join(kinds)} reaches the value, so the claim is not new")

    if receipts._git(root, "rev-parse", "--is-shallow-repository").stdout.strip() != "false":
        return [*errors, f"{where}: a novelty receipt needs the full git history (git fetch --unshallow)"]
    for key in ("commit", "blind_commit"):
        if not _COMMIT_RE.fullmatch(data[key]):
            errors.append(f"{where}: `{key}` must be a full 40-character commit hash")
        elif receipts._git(root, "merge-base", "--is-ancestor", data[key], "HEAD").returncode != 0:
            errors.append(f"{where}: {key} {data[key][:12]} is not in this branch's history")
    return errors or _history_errors(root, problem, claim, data, where, own)


def _by(record: dict, data: dict, role: str) -> bool:
    return _same_name(record["account"], data[f"{role}_account"]) and _same_name(record["model"], data[f"{role}_model"])


def _history_errors(root: Path, problem: Problem, claim: Claim, data: dict, where: str, own: list[dict]) -> list[str]:
    """What git can show: the reviewed commit holds this claim and the author's record, and the
    reviewer's record was written once, in `blind_commit`, before any receipt for this claim."""

    def git(*args: str) -> subprocess.CompletedProcess[str]:
        return receipts._git(root, *args)

    def commits(path: str) -> list[str]:
        """Every commit in HEAD's history that touched the path, on any side of any merge."""
        return git("log", "--full-history", "--no-merges", "--format=%H", "HEAD", "--", path).stdout.split()

    blind, since = data["blind_record"], data["blind_commit"]
    errors = []
    folder = f"{data['commit']}:problems/{problem.slug}"
    try:
        reviewed = {c.sha256() for c in parse(git("show", f"{folder}/{CLAIMS}").stdout.encode())}
    except ClaimsError:
        reviewed = set()
    if claim.sha256() not in reviewed:
        errors.append(f"{where}: commit {data['commit'][:12]} does not hold this claim")
    try:
        seen = [r for r in parse_records(git("show", f"{folder}/{NOVELTY}").stdout.encode(), NOVELTY) if r["claim"] == claim.id]
    except ClaimsError:
        seen = []
    if not seen or any(r not in own for r in seen):
        errors.append(f"{where}: the author's record in {NOVELTY} is not the one in commit {data['commit'][:12]}")
    if commits(blind) != [since] or git("diff", "--quiet", since, "--", blind).returncode != 0:
        errors.append(
            f"{blind} must be as it was first committed, in {since[:12]}, and never changed, renamed or "
            "squashed; a search done again needs a new file name"
        )
    for commit in commits(where):
        if git("merge-base", "--is-ancestor", since, commit).returncode == 0:
            continue
        # an older receipt is fine when it was for another version of the claim
        if claim.sha256() in git("show", f"{commit}:{where}").stdout:
            errors.append(f"{where}: the blind record must be committed before the first receipt for this claim")
            break
    return errors


def stale(root: Path, problems: list[Problem], days: int, today: dt.date) -> list[str]:
    """Claims above `none` whose newest search is more than `days` old, or has no record."""
    lines = []
    for problem in problems:
        for claim in load(problem) or []:
            if claim.novelty == "none":
                continue
            records = load_records(problem.path / NOVELTY)
            for blind in sorted((root / "reviews" / problem.slug).glob("novelty-*-blind*.toml")):
                records = records + load_records(blind)
            dates = [r["date"] for r in records if r["claim"] == claim.id]
            if not dates:
                lines.append(f"{problem.slug} {claim.id}: no novelty search on record")
            elif (age := (today - max(dates)).days) > days:
                lines.append(f"{problem.slug} {claim.id}: last searched {max(dates)}, {age} days ago")
    return lines


def novelty_label(problem: Problem) -> str:
    """The README cell: the highest level any claim has."""
    if problem.claims == PENDING_NEW:
        return "called new, not reviewed"
    try:
        claims = load(problem)
    except ClaimsError:
        return "claim file unreadable"
    if not claims:
        return "no claim file yet" if problem.claims == PENDING else "none"
    return LEVEL_LABEL[max((c.novelty for c in claims), key=LEVELS.index)]
