"""Stored SAT refutation proofs: `proofs/manifest.json`, its coupling with status.toml, and
`conjecture-lab check-proofs`.

A SAT upper bound rests on two links:

(a) the problem's own verify script, which `conjecture-lab check` runs on every pull request,
    rebuilds the CNF for the claimed bound and shows that the record's hash is its SHA-256;
(b) a stored CNF with that SHA-256 is unsatisfiable: a stored LRAT proof of it is accepted
    by cake_lpr, a formally verified checker, built in CI from pinned sources.

This module is link (b). Proofs and their CNFs are release assets, never files in the repo;
`proofs/manifest.json` records their names, sizes and hashes.

- `check_problem` and `check_manifest` run inside `conjecture-lab check`, with no downloads.
  They fail closed: a problem whose records pin a CNF hash must say in status.toml
  (`sat_proofs`) how its refutations are checked, and may say `ci` only if every pinned
  hash has a stored proof that CI checks.
- `check_tie` runs there too, with the verify scripts: a problem may say `ci` only if a
  verify script accepts each record that pins a CNF hash and rejects a control that puts
  the same hash beside other parameters. Without that, link (a) is a file name in a script,
  and a valid proof of any unsatisfiable formula could stand under a false bound.
- `run_check` is `conjecture-lab check-proofs`: it obtains each stored pair, checks sizes and
  hashes, and runs the checker. It never counts an entry it did not check.
- `build_manifest` is `conjecture-lab proofs-manifest`: it writes the manifest from a stage
  folder, re-hashing every asset.
"""

from __future__ import annotations

import datetime as dt
import email.utils
import gzip
import hashlib
import http.client
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
import zlib
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, fields
from dataclasses import replace as dataclasses_replace
from pathlib import Path

from conjecture_lab.manifest import MANIFEST as STATUS_MANIFEST
from conjecture_lab.manifest import SAT_PROOFS, Problem

MANIFEST = "proofs/manifest.json"
SCHEMA = 1
COMPRESSION = "zstd --long=27"
TIERS = ("pr", "scheduled")
# What the checker prints, alone on stdout, when the proof derives the empty clause. cake_lpr
# exits 0 whether or not the proof holds, so this line is the verdict.
VERIFIED_LINE = "s VERIFIED UNSAT"
LRAT_CHECK_LINE = "c VERIFIED"
CHECKER_ENV = "CONJECTURE_LAB_CAKE_LPR"
ZSTD_ENV = "CONJECTURE_LAB_ZSTD"
# The words a claim must contain when its SAT refutations are not checked in CI by cake_lpr.
CLAIM_WORDS = {
    "off-ci": "checked off-CI",
    "unchecked": "unchecked",
    "ci-own-checker": "own checker, not cake_lpr",
}
# The value for proofs kept in the repository and checked on every pull request by the
# problem's own verify script, a checker written here and not a formally verified one.
OWN_CHECKER = "ci-own-checker"
# Keys that hold the hash of a proof, not of a formula. A value under one of these needs no
# stored proof of its own, but it does show that the problem records a SAT refutation.
PROOF_HASH_KEYS = frozenset({"lrat_sha256", "drat_sha256"})
CONTROLS_DIR = "controls"
BAD_CONTROLS = "bad"
# The values of `sat_proofs` that say a stored proof is checked in CI.
CI_MODES = ("ci", "ci-scheduled")
RECORD_SUFFIXES = (".json", ".jsonl")
# Largest CNF plus proof, uncompressed, that the per-pull-request tier checks.
DEFAULT_PR_TIER_MAX_BYTES = 32_000_000
# GitHub's limits: "Up to 1000 release assets may be associated with a single release" and
# "Each file included in a release must be under 2 GiB" (docs.github.com, About releases).
# With two assets per proof, a release holds 500 proofs; the builder spills the rest into
# <release>-part2, <release>-part3, ... (a bare -2 after a year-month tag reads as a date)
MAX_RELEASE_ASSETS = 1000
MAX_ASSET_BYTES = 2**31 - 1
# check-proofs exit status when the manifest says the assets are not uploaded yet.
EXIT_UNPUBLISHED = 3
DEFAULT_CACHE = ".proof-cache"
# A request is tried this many times; between tries it waits as long as a Retry-After header
# asks, else 2, 4, 8, ... seconds, and never longer than MAX_RETRY_WAIT seconds.
DOWNLOAD_ATTEMPTS = 6
MAX_RETRY_WAIT = 120
# `run_check`'s base when nothing is compared (None says: the base has no manifest).
NOT_COMPARED = object()

_SLUG_RE = re.compile(r"[a-z][a-z0-9_]*")
_SHA_RE = re.compile(r"[0-9a-f]{64}")
_HASH_RUN_RE = re.compile(r"(?<![0-9A-Fa-f])[0-9A-Fa-f]{64}(?![0-9A-Fa-f])")
_COMMIT_RE = re.compile(r"[0-9a-f]{40}")
_CHECKER_ARG_RE = re.compile(r"--CML_(?:HEAP|STACK)_SIZE=[1-9][0-9]{0,6}")
_BASE_URL_RE = re.compile(r"https://github\.com/[\w.-]+/[\w.-]+/releases/download/")
_TAG_RE = re.compile(r"[\w.-]+")
# Signs that a problem reports a SAT refutation although no JSON record pins a hash: these
# words in its claim (not inside a longer word; UNSAT alone or as unsatisfiable,
# unsatisfiability), or a file outside controls/ named for an LRAT or DRAT proof.
_REFUTATION_WORDS_RE = re.compile(
    r"(?i)(?<![a-z])(lrat|drat|unsat(?![a-z])|unsatisfiab|sat-based|no certificate|without certificate)"
)
_PROOF_FILE_RE = re.compile(r"(?i)lrat|drat")
_MAX_LISTED = 5

# One stored proof, in the order the manifest writes its keys. The first nineteen are the
# stage manifest's keys (one JSON line per pair in <stage>/<problem>/manifest.jsonl).
#
# `cake_lpr`, `cake_lpr_seconds`, `lrat_check`, `solver` and `solve_seconds` are what whoever
# staged the pair reports about their own runs. They are information only: nothing here
# takes them as evidence that a proof holds, and a literal "s VERIFIED UNSAT" in an entry
# verifies nothing. A proof counts when `run_check` has run the checker on it; the sizes
# and hashes are what `run_check` compares the stored files with.
STAGE_KEYS = (
    "problem",
    "cnf_sha256",
    "record_file",
    "claim",
    "cnf_bytes",
    "lrat_bytes",
    "lrat_sha256",
    "cnf_asset",
    "cnf_asset_sha256",
    "cnf_asset_bytes",
    "lrat_asset",
    "lrat_asset_sha256",
    "lrat_asset_bytes",
    "solver",
    "solve_seconds",
    "cake_lpr",
    "cake_lpr_seconds",
    "cake_lpr_args",
    "lrat_check",
)
ENTRY_KEYS = (*STAGE_KEYS, "release", "tier")
CHECKER_KEYS = ("name", "repository", "commit", "build", "sources", "verified_line")
# Files of the checker's repository that the build reads; each is pinned by SHA-256.
CHECKER_SOURCES = ("Makefile", "basis_ffi.c", "cake_lpr.S", "cake_lpr_arm8.S")
TOP_KEYS = (
    "schema",
    "published",
    "release",
    "base_url",
    "compression",
    "pr_tier_max_bytes",
    "checker",
    "proofs",
)


class ProofsError(Exception):
    """The proof manifest, a stage folder or a stored proof is not what it should be."""


@dataclass(frozen=True)
class Entry:
    problem: str
    cnf_sha256: str
    record_file: str
    claim: str
    cnf_bytes: int
    lrat_bytes: int
    lrat_sha256: str
    cnf_asset: str
    cnf_asset_sha256: str
    cnf_asset_bytes: int
    lrat_asset: str
    lrat_asset_sha256: str
    lrat_asset_bytes: int
    solver: str
    solve_seconds: float | None
    cake_lpr: str
    cake_lpr_seconds: float
    cake_lpr_args: tuple[str, ...]
    lrat_check: str
    release: str
    tier: str

    @property
    def tag(self) -> str:
        return f"{self.problem} {self.cnf_sha256[:16]}"

    def to_json(self) -> dict:
        data = {f.name: getattr(self, f.name) for f in fields(self)}
        data["cake_lpr_args"] = list(self.cake_lpr_args)
        return data


@dataclass(frozen=True)
class ProofManifest:
    published: bool
    release: str
    base_url: str
    pr_tier_max_bytes: int
    checker: dict
    entries: tuple[Entry, ...]

    def url(self, entry: Entry, asset: str) -> str:
        return f"{self.base_url}{entry.release}/{asset}"

    def assets(self) -> list[tuple[str, str, str]]:
        """Every asset as (release, problem, file name), in manifest order."""
        return [
            (e.release, e.problem, name) for e in self.entries for name in (e.cnf_asset, e.lrat_asset)
        ]

    def for_problem(self, slug: str) -> dict[str, Entry]:
        return {e.cnf_sha256: e for e in self.entries if e.problem == slug}

    def problems(self) -> list[str]:
        return sorted({e.problem for e in self.entries})


# Hashing ---------------------------------------------------------------------------------


def sha256_stream(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def hashes_in(value: object) -> list[str]:
    """What looks like a SHA-256 in a JSON string: each run of exactly 64 hex digits with at
    least one letter, lowercased. A run inside a longer string counts ("sha256:<hex>").

    A SHA-256 with no letter a-f turns up once in about 10^13, so the letter test loses
    nothing and keeps 64-digit strings such as base-4 colourings out.
    """
    if not isinstance(value, str) or len(value) < 64:
        return []
    return [run.lower() for run in _HASH_RUN_RE.findall(value) if not run.isdigit()]


# Hashes a problem's records pin ----------------------------------------------------------


@dataclass
class Pinned:
    """Every hash-like value in a problem's JSON records, sorted by what it is."""

    # CNF hash -> where it is pinned ("unsat.json: cnf_sha256")
    cnf: dict[str, list[str]] = field(default_factory=dict)
    proof_hashes: int = 0
    # JSON objects holding a proof hash and no CNF hash
    proof_only: list[str] = field(default_factory=list)
    # declared key -> number of values set aside
    ignored: dict[str, int] = field(default_factory=dict)
    # records that could not be read as JSON, so nothing in them was checked
    unreadable: list[str] = field(default_factory=list)

    @property
    def any(self) -> bool:
        return bool(self.cnf or self.proof_hashes)


def read_record(path: Path) -> bytes:
    """The contents of a recorded file, unpacked if its name ends in .gz. Damaged gzip data is a
    ValueError, like damaged JSON."""
    data = path.read_bytes()
    if path.suffix.lower() != ".gz":
        return data
    try:
        return gzip.decompress(data)
    except (OSError, EOFError, zlib.error) as exc:
        raise ValueError(f"not gzip data: {exc}") from exc


def record_type(path: Path) -> str:
    """The suffix that says how to read a file: `.json` for `a.json` and for `a.json.gz`."""
    return (path.with_suffix("") if path.suffix.lower() == ".gz" else path).suffix.lower()


def record_files(problem_path: Path) -> list[Path]:
    """The problem's .json and .jsonl files, gzipped or not, outside controls/ (controls are inputs for the
    verify scripts, deliberately wrong ones included, not the records a claim rests on)."""
    return sorted(
        path
        for path in problem_path.rglob("*")
        if record_type(path) in RECORD_SUFFIXES
        and path.is_file()
        and path.relative_to(problem_path).parts[0] != CONTROLS_DIR
    )


def _documents(path: Path) -> list[object]:
    """The JSON documents in a record: one, or one per line of a .jsonl file."""
    text = read_record(path).decode("utf-8")
    if record_type(path) == ".jsonl":
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    return [json.loads(text)]


def pinned_hashes(problem_path: Path, non_cnf_keys: Iterable[str] = ()) -> Pinned:
    """Sort every hash-like string in the problem's records by the key it sits under.

    The rule is by value, not by key name: a hash-like value is a CNF hash unless its key is
    one of PROOF_HASH_KEYS or one the problem declares in `non_cnf_hash_keys`. Renaming
    `cnf_sha256` therefore changes nothing; only a declaration in status.toml sets a hash
    aside. The key of a value is the nearest enclosing JSON object key (lists pass it down);
    a hash that is itself an object key belongs to the key of that object. A proof key
    excuses only a string that is its direct value: a list or object under `lrat_sha256` is
    scanned as CNF hashes, so a proof key cannot carry a second run's hash.
    """
    declared = frozenset(non_cnf_keys)
    pinned = Pinned()

    def found(digest: str, key: str | None, frame: list[int], name: str, direct: bool) -> None:
        if key in declared:
            pinned.ignored[key] = pinned.ignored.get(key, 0) + 1
        elif key in PROOF_HASH_KEYS and direct:
            pinned.proof_hashes += 1
            frame[1] += 1
        else:
            pinned.cnf.setdefault(digest, []).append(f"{name}: {key or 'top level'}")
            frame[0] += 1

    def walk(node: object, key: str | None, frame: list[int], name: str, direct: bool) -> None:
        if isinstance(node, dict):
            inner = [0, 0]  # CNF hashes, proof hashes directly in this object
            for child_key, child in node.items():
                # a hash used as a key ({"<hash>": {...}}) is pinned like a value
                for digest in hashes_in(child_key):
                    found(digest, key, frame, name, False)
                walk(child, child_key, inner, name, True)
            if inner[1] and not inner[0]:
                pinned.proof_only.append(f"{name}: {key or 'top level'}")
        elif isinstance(node, list):
            for child in node:
                walk(child, key, frame, name, False)
        else:
            digests = hashes_in(node)
            for digest in digests:
                # "direct" also needs the string to be the hash and nothing else
                found(digest, key, frame, name, direct and len(digests) == 1 and len(node) == 64)

    for path in record_files(problem_path):
        name = path.relative_to(problem_path).as_posix()
        try:
            documents = _documents(path)
        except (ValueError, OSError):  # damaged JSON, UTF-8 and gzip are all ValueErrors
            pinned.unreadable.append(name)
            continue
        for data in documents:
            walk(data, None, [0, 0], name, False)
    return pinned


def refutation_signs(problem: Problem) -> list[str]:
    """What, outside the hashes in its JSON records, shows that a problem reports a SAT
    refutation: its claim in status.toml uses one of the words of `_REFUTATION_WORDS_RE`
    (LRAT, DRAT, UNSAT, unsatisfiable, SAT-based, no certificate, without certificate), or
    its folder holds, outside controls/, a file with `lrat` or `drat` in its name (a proof,
    a checker, a checker's log). A hash may sit in a log or a text file, or nowhere; these
    two signs do not depend on where it is.

    The rule reads the claim, not RESULT.md: a refutation mentioned only there is not seen.
    """
    signs: list[str] = []
    words = sorted({match.group(1).lower() for match in _REFUTATION_WORDS_RE.finditer(problem.claim)})
    if words:
        signs.append("its claim says " + ", ".join(repr(word) for word in words))
    files = sorted(
        path.relative_to(problem.path).as_posix()
        for path in problem.path.rglob("*")
        if path.is_file()
        and _PROOF_FILE_RE.search(path.name)
        and path.relative_to(problem.path).parts[0] != CONTROLS_DIR
        and "__pycache__" not in path.parts
    )
    if files:
        signs.append("it holds " + _listed(files))
    return signs


def unverified_records(problem: Problem, pinned: Pinned) -> list[str]:
    """Records holding a CNF hash that no record named in a listed verify script holds.

    A static stand-in for link (a): a hash that appears only in files no verify script even
    mentions is not being rebuilt from the record's parameters and compared. A second copy
    of a hash (a run log beside the record the script reads) is fine.
    """
    scripts = []
    for script in problem.verify:
        try:
            scripts.append((problem.path / script).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            continue
    named: dict[str, bool] = {}
    loose: set[str] = set()
    for places in pinned.cnf.values():
        records = {place.split(": ", 1)[0] for place in places}
        for record in records:
            if record not in named:
                named[record] = any(Path(record).name in text for text in scripts)
        if not any(named[record] for record in records):
            loose |= records
    return sorted(loose)


def _listed(items: list[str]) -> str:
    shown = ", ".join(items[:_MAX_LISTED])
    return shown + (f" and {len(items) - _MAX_LISTED} more" if len(items) > _MAX_LISTED else "")


# The tie between a pinned hash and the record's parameters ---------------------------------


def _shape(node: object) -> str:
    """Canonical JSON text of `node` with every hash-like run replaced by `#`, so two values
    have the same shape exactly when they agree in everything but their hashes."""
    if isinstance(node, dict):
        return "{" + ",".join(sorted(f"{_shape(k)}:{_shape(v)}" for k, v in node.items())) + "}"
    if isinstance(node, list):
        return "[" + ",".join(_shape(child) for child in node) + "]"
    if isinstance(node, str):
        return json.dumps(_HASH_RUN_RE.sub(lambda m: m.group() if m.group().isdigit() else "#", node))
    return json.dumps(node)


def cnf_entries(document: object, non_cnf_keys: Iterable[str] = ()) -> list[tuple[frozenset[str], str]]:
    """The entries of a JSON document: every JSON object that holds a CNF hash itself, as
    (the CNF hashes it holds, everything else that goes with them).

    An object holds a hash that is one of its keys, one of its string values, or in a list
    under one of its keys; a hash in an object nested below belongs to that object. Which
    hashes are CNF hashes is `pinned_hashes`'s rule. "Everything else" is the text of the
    object with its hashes masked, the key it sits under, and for each object around it the
    key that one sits under and its values that are not lists or objects. Positions in a
    list are left out, so a one-entry control can match the entry of a long record. A
    hash in no object at all (a bare list of hashes) is in no entry: it has no parameters.
    """
    declared = frozenset(non_cnf_keys)
    entries: list[tuple[frozenset[str], str]] = []

    def held(node: object, key: str | None, direct: bool) -> set[str]:
        if isinstance(node, list):
            return {digest for child in node for digest in held(child, key, False)}
        digests = hashes_in(node)
        if key in declared or (key in PROOF_HASH_KEYS and direct and len(digests) == 1 and len(node) == 64):
            return set()
        return set(digests)

    def walk(node: object, key: str | None, around: list[str]) -> None:
        if isinstance(node, list):
            for child in node:
                walk(child, key, around)
        elif isinstance(node, dict):
            own: set[str] = set()
            for child_key, child in node.items():
                if key not in declared:
                    own.update(hashes_in(child_key))
                own |= held(child, child_key, True)
            if own:
                entries.append((frozenset(own), "/".join([*around, f"{_shape(key)}={_shape(node)}"])))
            plain = {k: v for k, v in node.items() if not isinstance(v, (dict, list))}
            for child_key, child in node.items():
                walk(child, child_key, [*around, f"{_shape(key)}={_shape(plain)}"])

    walk(document, None, [])
    return entries


def _named_records(problem: Problem, pinned: Pinned) -> dict[str, list[str]]:
    """Listed verify script -> the records pinning a CNF hash whose file name it contains."""
    records = sorted({place.split(": ", 1)[0] for places in pinned.cnf.values() for place in places})
    named: dict[str, list[str]] = {}
    for script in problem.verify:
        try:
            text = (problem.path / script).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        named[script] = [record for record in records if Path(record).name in text]
    return named


def mismatch_controls(problem: Problem, pinned: Pinned) -> dict[str, list[tuple[str, list[Path]]]]:
    """Record -> [(verify script that names it, that script's parameter-mismatch controls)].

    A parameter-mismatch control of a script and a record is a file in the script's
    controls/<stem>/bad/ that is JSON (.json, .jsonl) and has an entry (see `cnf_entries`)
    holding exactly the CNF hashes of an entry of the record, with something else about it
    different: the same hash, recorded with other parameters or another claim. It is found
    by comparing the two files, never by its name. A script that rejects such a control is
    reading the parameters beside the hash; one that accepts it would accept a proof of any
    unsatisfiable formula under any claim.
    """
    found: dict[str, list[tuple[str, list[Path]]]] = {}
    for script, records in _named_records(problem, pinned).items():
        folder = problem.path / CONTROLS_DIR / Path(script).stem / BAD_CONTROLS
        controls: list[tuple[Path, list[tuple[frozenset[str], str]]]] = []
        for control in sorted(folder.glob("*")) if records else ():
            if control.suffix.lower() not in RECORD_SUFFIXES or not control.is_file():
                continue
            try:
                documents = _documents(control)
            except (json.JSONDecodeError, UnicodeDecodeError, OSError):
                continue
            controls.append(
                (control, [e for doc in documents for e in cnf_entries(doc, problem.non_cnf_hash_keys)])
            )
        for record in records:
            recorded: dict[frozenset[str], set[str]] = {}
            for document in _documents(problem.path / record):
                for hashes, rest in cnf_entries(document, problem.non_cnf_hash_keys):
                    recorded.setdefault(hashes, set()).add(rest)
            chosen = [
                control
                for control, entries in controls
                if any(hashes in recorded and rest not in recorded[hashes] for hashes, rest in entries)
            ]
            if chosen:
                found.setdefault(record, []).append((script, chosen))
    return found


def untied_records(pinned: Pinned, tied: Iterable[str]) -> list[str]:
    """The records holding a CNF hash that no record in `tied` holds."""
    tied = set(tied)
    loose: set[str] = set()
    for places in pinned.cnf.values():
        records = {place.split(": ", 1)[0] for place in places}
        if not records & tied:
            loose |= records
    return sorted(loose)


def check_tie(root: Path, problem: Problem, run: Callable[..., tuple[int, str]]) -> list[str]:
    """Link (a), run rather than read, for a problem that says `ci` or `ci-scheduled`.

    Every pinned CNF hash must be in a record that some listed verify script (1) accepts
    when given that record's path and (2) has a parameter-mismatch control for (see
    `mismatch_controls`), every one of which it rejects. `run(script, *args)` runs a script
    and returns (exit status, output); `conjecture-lab check` calls this from
    `records.run_verify`, beside the runs of the script's other controls.
    """
    name, mode = problem.slug, problem.sat_proofs
    if mode not in CI_MODES or not problem.path.is_dir():
        return []
    pinned = pinned_hashes(problem.path, problem.non_cnf_hash_keys)
    candidates = mismatch_controls(problem, pinned)
    tied: set[str] = set()
    why: dict[str, list[str]] = {}
    for record, scripts in candidates.items():
        for script, controls in scripts:
            path = problem.path / script
            code, output = run(path, str(problem.path / record))
            if code != 0:
                said = output.strip().splitlines()[-1][:300] if output.strip() else "it printed nothing"
                why.setdefault(record, []).append(f"{script} rejects {record} (exit {code}: {said})")
                continue
            accepted = [
                control.relative_to(problem.path).as_posix()
                for control in controls
                if run(path, str(control))[0] == 0
            ]
            if accepted:
                why.setdefault(record, []).append(
                    f"{script} accepts {_listed(accepted)}, where a CNF hash of {record} "
                    "stands beside different parameters"
                )
                continue
            tied.add(record)
            break
    errors = []
    for record in untied_records(pinned, tied):
        if record in candidates:  # the others are check_problem's errors: nothing to run
            errors.append(
                f"{name}: sat_proofs = {mode!r}, but no verify script ties the CNF hashes in "
                f"{record} to the parameters recorded with them: {'; '.join(why[record])}. A "
                "stored proof shows only that the CNF with a recorded hash is unsatisfiable"
            )
    return errors


def check_problem(root: Path, problem: Problem) -> list[str]:
    """The fail-closed coupling between a problem's records, its `sat_proofs` and the
    proof manifest. Reads files only; downloads and the checker are `run_check`'s job."""
    name = problem.slug
    if not problem.path.is_dir():
        return []
    pinned = pinned_hashes(problem.path, problem.non_cnf_hash_keys)
    errors: list[str] = []
    for key in problem.non_cnf_hash_keys:
        if "cnf" in key.lower() or key in PROOF_HASH_KEYS:
            errors.append(
                f"{name}: non_cnf_hash_keys may not list {key!r}: a key named for a CNF or a "
                "proof cannot be declared to be something else; rename it in the record"
            )
        elif key not in pinned.ignored:
            errors.append(
                f"{name}: non_cnf_hash_keys lists {key!r}, but no record outside controls/ "
                "has a 64-hex value under that key; drop it"
            )

    if pinned.unreadable:
        errors.append(
            f"{name}: {_listed(pinned.unreadable)} cannot be read as JSON, so the hashes "
            "in it cannot be checked"
        )

    mode = problem.sat_proofs
    if not mode:
        if pinned.any:
            keys = sorted({place.split(": ", 1)[1] for places in pinned.cnf.values() for place in places})
            found = []
            if pinned.cnf:
                found.append(f"{len(pinned.cnf)} hash(es) under {', '.join(keys)}, each taken to be a refuted CNF's")
            if pinned.proof_hashes:
                found.append(f"{pinned.proof_hashes} proof hash(es)")
            errors.append(
                f"{name}: its records hold {' and '.join(found)}, but status.toml does not "
                f"say how the SAT refutations are checked: set sat_proofs to one of {', '.join(SAT_PROOFS)}. "
                "If a key holds something other than the hash of a "
                "refuted CNF, list that key in non_cnf_hash_keys"
            )
        elif signs := refutation_signs(problem):
            errors.append(
                f"{name}: {' and '.join(signs)}, so it reports a SAT refutation, but "
                "status.toml does not say how the SAT refutations are checked: set sat_proofs "
                f"to one of {', '.join(SAT_PROOFS)}"
            )
        return errors

    if mode in CLAIM_WORDS:
        words = CLAIM_WORDS[mode]
        if problem.claim and words not in problem.claim:
            errors.append(
                f"{name}: sat_proofs = {mode!r}, so the claim must contain the words "
                f"{words!r} and say what that covers"
            )
        if mode == OWN_CHECKER and not problem.verify:
            errors.append(
                f"{name}: sat_proofs = {mode!r}, but status.toml lists no verify script for "
                "it, so nothing checks its proofs in CI"
            )
        return errors

    # ci or ci-scheduled: every pinned CNF hash has a stored proof that CI checks.
    try:
        manifest = load_manifest(root)
    except ProofsError as exc:
        return [*errors, f"{name}: sat_proofs = {mode!r} needs a valid {MANIFEST}: {exc}"]
    if not manifest.published:
        errors.append(
            f'{name}: sat_proofs = {mode!r}, but {MANIFEST} has "published": false, so no '
            "stored proof is checked in CI yet; say off-ci or unchecked until it is published"
        )
    if not pinned.cnf:
        errors.append(
            f"{name}: sat_proofs = {mode!r}, but no record pins a CNF hash, so there is "
            "nothing to match a stored proof against"
        )
    if pinned.proof_only:
        errors.append(
            f"{name}: sat_proofs = {mode!r}, but {len(pinned.proof_only)} record object(s) "
            f"hold a proof hash and no CNF hash ({_listed(pinned.proof_only)}); a refutation "
            "is matched to its stored proof by the CNF hash"
        )
    unnamed = unverified_records(problem, pinned)
    if unnamed:
        errors.append(
            f"{name}: sat_proofs = {mode!r}, but no listed verify script names {_listed(unnamed)}. "
            "A stored proof shows that the CNF with the recorded hash is unsatisfiable; a "
            "verify script must also rebuild each CNF from the record's parameters and "
            "match that hash, or the proof is of an unknown formula"
        )
    without = [
        record
        for record in untied_records(pinned, mismatch_controls(problem, pinned))
        if record not in unnamed
    ]
    if without:
        errors.append(
            f"{name}: sat_proofs = {mode!r}, but no listed verify script that names "
            f"{_listed(without)} has a bad control (controls/<script>/{BAD_CONTROLS}/*.json) "
            "in which one of its CNF hashes stands beside different parameters. Add one, a "
            "copy of a recorded run with the same hash and another parameter or claim, which "
            "the script must reject: a script that accepts it would accept a proof of any "
            "unsatisfiable formula under this claim"
        )
    stored = manifest.for_problem(name)
    missing = sorted(h for h in pinned.cnf if h not in stored)
    if missing:
        shown = [f"{h[:16]}… ({pinned.cnf[h][0]})" for h in missing]
        errors.append(
            f"{name}: sat_proofs = {mode!r}, but {len(missing)} pinned CNF hash(es) have no "
            f"stored proof in {MANIFEST}: {_listed(shown)}"
        )
    scheduled = sorted(h for h in pinned.cnf if h in stored and stored[h].tier == "scheduled")
    if mode == "ci" and scheduled:
        errors.append(
            f"{name}: sat_proofs = 'ci', but {len(scheduled)} of its stored proofs are in the "
            f"scheduled tier, which pull requests do not check ({_listed([h[:16] + '…' for h in scheduled])}); "
            "say ci-scheduled"
        )
    if mode == "ci-scheduled" and pinned.cnf and not missing and not scheduled:
        errors.append(
            f"{name}: sat_proofs = 'ci-scheduled', but every stored proof is in the pr tier; say ci"
        )
    return errors


def check_manifest(root: Path, problems: list[Problem]) -> list[str]:
    """`proofs/manifest.json` is well formed and every entry belongs to a record that pins
    its CNF hash. A checkout with no manifest has no stored proofs, which is not an error
    here (a problem that claims `ci` then fails in `check_problem`)."""
    if not (root / MANIFEST).is_file():
        return []
    try:
        manifest = load_manifest(root)
    except ProofsError as exc:
        return [f"{MANIFEST}: {exc}"]
    by_slug = {p.slug: p for p in problems}
    pinned: dict[str, Pinned] = {}
    errors: list[str] = []
    for entry in manifest.entries:
        where = f"{MANIFEST}: {entry.tag}"
        problem = by_slug.get(entry.problem)
        if problem is None:
            errors.append(f"{where}: problem {entry.problem!r} is not in {STATUS_MANIFEST}")
            continue
        if entry.problem not in pinned:
            pinned[entry.problem] = pinned_hashes(problem.path, problem.non_cnf_hash_keys)
        record = Path(entry.record_file).relative_to(f"problems/{entry.problem}").as_posix()
        places = pinned[entry.problem].cnf.get(entry.cnf_sha256, [])
        if not (root / entry.record_file).is_file():
            errors.append(f"{where}: record_file {entry.record_file} does not exist")
        elif not any(place.split(": ", 1)[0] == record for place in places):
            errors.append(
                f"{where}: {entry.record_file} does not pin this CNF hash, so the stored "
                "proof belongs to no recorded run; rebuild the manifest or fix the record"
            )
    return errors


# The manifest ----------------------------------------------------------------------------


def release_index(base: str, tag: str) -> int | None:
    """1 for the base release, n for `<base>-part<n>` (n >= 2), None for any other tag."""
    if tag == base:
        return 1
    match = re.fullmatch(re.escape(base) + r"-part([1-9][0-9]*)", tag) if base else None
    return int(match.group(1)) if match and int(match.group(1)) >= 2 else None


def release_tag(base: str, index: int) -> str:
    return base if index == 1 else f"{base}-part{index}"


def tier_for(cnf_bytes: int, lrat_bytes: int, args: Iterable[str], pr_max_bytes: int) -> str:
    """`pr` when the pair is small enough for every pull request and needs no extra heap."""
    return "pr" if cnf_bytes + lrat_bytes <= pr_max_bytes and not tuple(args) else "scheduled"


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_seconds(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0


def entry_errors(raw: object, keys: tuple[str, ...]) -> list[str]:
    """What is wrong with one manifest entry (or one stage line), field by field."""
    if not isinstance(raw, dict):
        return ["must be a JSON object"]
    errors: list[str] = []
    missing = [k for k in keys if k not in raw]
    unknown = sorted(set(raw) - set(keys))
    if missing:
        errors.append(f"missing keys: {', '.join(missing)}")
    if unknown:
        errors.append(f"unknown keys: {', '.join(unknown)}")
    if errors:
        return errors

    problem = raw["problem"]
    if not isinstance(problem, str) or not _SLUG_RE.fullmatch(problem):
        return [f"problem {problem!r} is not a slug"]
    for key in ("cnf_sha256", "lrat_sha256", "cnf_asset_sha256", "lrat_asset_sha256"):
        if not isinstance(raw[key], str) or not _SHA_RE.fullmatch(raw[key]):
            errors.append(f"{key} must be 64 lowercase hex digits")
    record = raw["record_file"]
    if (
        not isinstance(record, str)
        or not record.startswith(f"problems/{problem}/")
        or not record.endswith(".json")
        or ".." in Path(record).parts
        or Path(record).parts[2:3] == (CONTROLS_DIR,)
    ):
        errors.append(
            f"record_file must be a .json record under problems/{problem}/, outside controls/"
        )
    for key in ("claim", "solver"):
        if not isinstance(raw[key], str) or not raw[key].strip():
            errors.append(f"{key} must be a non-empty string")
    for key in ("cnf_bytes", "cnf_asset_bytes", "lrat_asset_bytes"):
        if not _is_int(raw[key]) or raw[key] <= 0:
            errors.append(f"{key} must be a positive integer")
    for key in ("cnf_asset_bytes", "lrat_asset_bytes"):
        if _is_int(raw[key]) and raw[key] > MAX_ASSET_BYTES:
            errors.append(f"{key} is {raw[key]}; a release asset must be under 2 GiB")
    if not _is_int(raw["lrat_bytes"]) or raw["lrat_bytes"] < 0:
        errors.append("lrat_bytes must be a non-negative integer")
    if isinstance(raw["cnf_sha256"], str):
        stem = f"{problem}--{raw['cnf_sha256'][:16]}"
        for key, suffix in (("cnf_asset", ".cnf.zst"), ("lrat_asset", ".lrat.zst")):
            if raw[key] != stem + suffix:
                errors.append(f"{key} must be {stem + suffix}")
    if raw["solve_seconds"] is not None and not _is_seconds(raw["solve_seconds"]):
        errors.append("solve_seconds must be a non-negative number or null")
    if not _is_seconds(raw["cake_lpr_seconds"]):
        errors.append("cake_lpr_seconds must be a non-negative number")
    if raw["cake_lpr"] != VERIFIED_LINE:
        errors.append(f"cake_lpr must be {VERIFIED_LINE!r}, the line the checker printed")
    if raw["lrat_check"] != LRAT_CHECK_LINE:
        errors.append(f"lrat_check must be {LRAT_CHECK_LINE!r}")
    args = raw["cake_lpr_args"]
    if not isinstance(args, list) or not all(
        isinstance(a, str) and _CHECKER_ARG_RE.fullmatch(a) for a in args
    ):
        errors.append(
            "cake_lpr_args may hold only --CML_HEAP_SIZE=<MiB> and --CML_STACK_SIZE=<MiB>"
        )
    if "release" in keys and not (isinstance(raw["release"], str) and _TAG_RE.fullmatch(raw["release"])):
        errors.append("release must be a release tag")
    if "tier" in keys and raw["tier"] not in TIERS:
        errors.append(f"tier must be one of {', '.join(TIERS)}")
    return errors


def _entry(raw: dict) -> Entry:
    return Entry(**{**raw, "cake_lpr_args": tuple(raw["cake_lpr_args"])})


def _checker_errors(checker: object) -> list[str]:
    if not isinstance(checker, dict) or set(checker) != set(CHECKER_KEYS):
        return [f"checker must be an object with the keys {', '.join(CHECKER_KEYS)}"]
    errors: list[str] = []
    if checker["name"] != "cake_lpr":
        errors.append("checker.name must be cake_lpr")
    if not isinstance(checker["repository"], str) or not checker["repository"].startswith("https://"):
        errors.append("checker.repository must be an https URL")
    if not isinstance(checker["commit"], str) or not _COMMIT_RE.fullmatch(checker["commit"]):
        errors.append("checker.commit must be a full 40-character commit hash")
    if not isinstance(checker["build"], str) or not checker["build"].strip():
        errors.append("checker.build must say how the binary is built")
    if checker["verified_line"] != VERIFIED_LINE:
        errors.append(f"checker.verified_line must be {VERIFIED_LINE!r}")
    sources = checker["sources"]
    if (
        not isinstance(sources, dict)
        or set(sources) != set(CHECKER_SOURCES)
        or not all(isinstance(v, str) and _SHA_RE.fullmatch(v) for v in sources.values())
    ):
        errors.append(
            f"checker.sources must give the SHA-256 of exactly {', '.join(CHECKER_SOURCES)}"
        )
    return errors


def parse_manifest(data: object) -> ProofManifest:
    """The manifest as data, or ProofsError listing everything wrong with it."""
    if not isinstance(data, dict):
        raise ProofsError("must be a JSON object")
    missing = [k for k in TOP_KEYS if k not in data]
    unknown = sorted(set(data) - set(TOP_KEYS))
    if missing or unknown:
        raise ProofsError(
            "; ".join(
                part
                for part in (
                    f"missing keys: {', '.join(missing)}" if missing else "",
                    f"unknown keys: {', '.join(unknown)}" if unknown else "",
                )
                if part
            )
        )
    errors: list[str] = []
    if data["schema"] != SCHEMA:
        errors.append(f"schema must be {SCHEMA}")
    if not isinstance(data["published"], bool):
        errors.append("published must be true or false")
    if data["compression"] != COMPRESSION:
        errors.append(f"compression must be {COMPRESSION!r}")
    release, base_url = data["release"], data["base_url"]
    if not isinstance(base_url, str) or not _BASE_URL_RE.fullmatch(base_url):
        errors.append("base_url must be https://github.com/<owner>/<repo>/releases/download/")
    if not isinstance(release, str) or not _TAG_RE.fullmatch(release):
        errors.append("release must be the tag of the first release that holds the assets")
        release = ""
    threshold = data["pr_tier_max_bytes"]
    if not _is_int(threshold) or threshold <= 0:
        errors.append("pr_tier_max_bytes must be a positive integer")
    errors.extend(_checker_errors(data["checker"]))
    raws = data["proofs"]
    if not isinstance(raws, list):
        raise ProofsError("; ".join([*errors, "proofs must be a list"]))
    entries: list[Entry] = []
    for index, raw in enumerate(raws):
        found = entry_errors(raw, ENTRY_KEYS)
        label = (
            f"{raw.get('problem')} {str(raw.get('cnf_sha256'))[:16]}"
            if isinstance(raw, dict)
            else f"proofs[{index}]"
        )
        errors.extend(f"{label}: {e}" for e in found)
        if not found:
            entries.append(_entry(raw))
    if errors:
        raise ProofsError("; ".join(errors))
    order = [(e.problem, e.cnf_sha256) for e in entries]
    if order != sorted(set(order)):
        raise ProofsError("proofs must be sorted by problem, then cnf_sha256, with no duplicates")
    assets = [e.cnf_asset for e in entries]
    if len(set(assets)) != len(assets):
        raise ProofsError("two proofs of one problem share the first 16 hex digits of their CNF hash")
    per_release: dict[str, int] = {}
    for e in entries:
        per_release[e.release] = per_release.get(e.release, 0) + 2
        if release_index(release, e.release) is None:
            errors.append(
                f"{e.tag}: release {e.release!r} is not {release!r} or {release}-part2, {release}-part3, ..."
            )
    for tag, count in sorted(per_release.items()):
        if count > MAX_RELEASE_ASSETS:
            errors.append(
                f"release {tag} would hold {count} assets; GitHub allows {MAX_RELEASE_ASSETS} per release"
            )
    for e in entries:
        expected = tier_for(e.cnf_bytes, e.lrat_bytes, e.cake_lpr_args, threshold)
        if e.tier != expected:
            errors.append(
                f"{e.tag}: tier is {e.tier!r}, but its size and pr_tier_max_bytes = "
                f"{threshold} make it {expected!r}; tiers are assigned, not chosen"
            )
    if errors:
        raise ProofsError("; ".join(errors))
    return ProofManifest(
        published=data["published"],
        release=release,
        base_url=base_url,
        pr_tier_max_bytes=threshold,
        checker=data["checker"],
        entries=tuple(entries),
    )


def load_manifest(root: Path) -> ProofManifest:
    path = root / MANIFEST
    if not path.is_file():
        raise ProofsError(f"{MANIFEST} does not exist")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ProofsError(f"not valid JSON: {exc}") from exc
    return parse_manifest(data)


def render_manifest(manifest: ProofManifest) -> str:
    """The manifest file: a readable header, then one proof per line so a diff shows
    exactly which proofs changed."""
    head = {
        "schema": SCHEMA,
        "published": manifest.published,
        "release": manifest.release,
        "base_url": manifest.base_url,
        "compression": COMPRESSION,
        "pr_tier_max_bytes": manifest.pr_tier_max_bytes,
        "checker": manifest.checker,
    }
    text = json.dumps(head, indent=2, ensure_ascii=False)
    lines = [json.dumps(e.to_json(), ensure_ascii=False) for e in manifest.entries]
    body = "[\n    " + ",\n    ".join(lines) + "\n  ]" if lines else "[]"
    return text[: text.rindex("}")].rstrip() + ',\n  "proofs": ' + body + "\n}\n"


# The checker's sources -------------------------------------------------------------------


def pin_checker(source_dir: Path, repository: str) -> dict:
    """The `checker` block for a cake_lpr checkout: its commit and its source hashes."""
    head = subprocess.run(
        ["git", "-C", str(source_dir), "rev-parse", "HEAD"], capture_output=True, text=True
    )
    if head.returncode != 0:
        raise ProofsError(f"{source_dir} is not a git checkout: {head.stderr.strip()}")
    dirty = subprocess.run(
        ["git", "-C", str(source_dir), "status", "--porcelain", "--", *CHECKER_SOURCES],
        capture_output=True,
        text=True,
    )
    if dirty.stdout.strip():
        raise ProofsError(f"{source_dir} has modified sources: {dirty.stdout.strip()}")
    missing = [name for name in CHECKER_SOURCES if not (source_dir / name).is_file()]
    if missing:
        raise ProofsError(f"{source_dir} lacks {', '.join(missing)}")
    return {
        "name": "cake_lpr",
        "repository": repository,
        "commit": head.stdout.strip(),
        "build": "make cake_lpr",
        "sources": {name: sha256_stream(source_dir / name) for name in CHECKER_SOURCES},
        "verified_line": VERIFIED_LINE,
    }


def verify_checker_sources(manifest: ProofManifest, source_dir: Path) -> list[str]:
    """The files the checker is built from are the pinned ones, byte for byte."""
    errors: list[str] = []
    for name, expected in sorted(manifest.checker["sources"].items()):
        path = source_dir / name
        if not path.is_file():
            errors.append(f"checker source {name} is missing from {source_dir}")
            continue
        actual = sha256_stream(path)
        if actual != expected:
            errors.append(
                f"checker source {name} has SHA-256 {actual}, but {MANIFEST} pins {expected}"
            )
    if (source_dir / ".git").exists():
        head = subprocess.run(
            ["git", "-C", str(source_dir), "rev-parse", "HEAD"], capture_output=True, text=True
        )
        if head.returncode != 0 or head.stdout.strip() != manifest.checker["commit"]:
            errors.append(
                f"checker checkout is at {head.stdout.strip() or 'no commit'}, "
                f"but {MANIFEST} pins {manifest.checker['commit']}"
            )
    return errors


# Building the manifest from a stage folder ------------------------------------------------


@dataclass
class Build:
    manifest: ProofManifest
    notes: list[str]


def _stage_lines(folder: Path) -> list[tuple[int, object]]:
    lines: list[tuple[int, object]] = []
    text = (folder / "manifest.jsonl").read_text(encoding="utf-8")
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            lines.append((number, json.loads(line)))
        except json.JSONDecodeError as exc:
            raise ProofsError(f"{folder.name}/manifest.jsonl:{number}: not valid JSON: {exc}") from exc
    return lines


def build_manifest(
    root: Path,
    stage: Path,
    problems: list[Problem],
    *,
    existing: ProofManifest | None,
    checker: dict | None = None,
    pr_max_bytes: int | None = None,
    prune: bool = False,
    release: str | None = None,
    base_url: str | None = None,
    max_release_assets: int = MAX_RELEASE_ASSETS,
) -> Build:
    """The manifest for the proofs staged under `stage/<problem>/`.

    Every stage line is validated, both of its assets are re-hashed, and its record must pin
    its CNF hash. The result is a function of the stage folder and the settings kept from
    the existing manifest (published, release, checker, tier threshold). Entries of a staged
    problem are replaced as a whole; entries of problems absent from the stage are kept
    unless `prune` is set.

    A release holds at most `max_release_assets` assets. A proof that the existing manifest
    already lists keeps its release (it may be uploaded there); a new one goes to the first
    of <release>, <release>-part2, <release>-part3, ... that has room.
    """
    if not stage.is_dir():
        raise ProofsError(f"stage folder {stage} does not exist")
    checker = checker or (existing.checker if existing else None)
    if checker is None:
        raise ProofsError("no checker is pinned yet: pass --checker-src with a cake_lpr checkout")
    release = release or (existing.release if existing else None)
    base_url = base_url or (existing.base_url if existing else None)
    if not release or not base_url:
        raise ProofsError("no release is named yet: pass --release and --base-url")
    threshold = pr_max_bytes or (existing.pr_tier_max_bytes if existing else DEFAULT_PR_TIER_MAX_BYTES)
    by_slug = {p.slug: p for p in problems}

    errors: list[str] = []
    notes: list[str] = []
    staged: dict[str, list[Entry]] = {}
    for folder in sorted(p for p in stage.iterdir() if p.is_dir() and not p.name.startswith(("_", "."))):
        slug = folder.name
        failed = folder / "FAILED.txt"
        if failed.is_file() and failed.read_text(encoding="utf-8").strip():
            notes.append(f"{slug}: FAILED.txt lists runs that were not staged:\n{failed.read_text(encoding='utf-8').strip()}")
        if not (folder / "manifest.jsonl").is_file():
            notes.append(f"{slug}: no manifest.jsonl yet; skipped")
            continue
        problem = by_slug.get(slug)
        if problem is None:
            errors.append(f"{slug}: staged, but not a problem in {STATUS_MANIFEST}")
            continue
        pinned = pinned_hashes(problem.path, problem.non_cnf_hash_keys)
        entries: dict[str, Entry] = {}
        named: set[str] = {"manifest.jsonl", "FAILED.txt"}
        for number, raw in _stage_lines(folder):
            where = f"{slug}/manifest.jsonl:{number}"
            found = entry_errors(raw, STAGE_KEYS)
            if not found and raw["problem"] != slug:
                found = [f"problem is {raw['problem']!r} in the folder of {slug}"]
            if found:
                errors.extend(f"{where}: {e}" for e in found)
                continue
            digest = raw["cnf_sha256"]
            if digest in entries:
                errors.append(f"{where}: a second line for CNF {digest[:16]}; one line per pair")
                continue
            record = Path(raw["record_file"]).relative_to(f"problems/{slug}").as_posix()
            if not any(place.split(": ", 1)[0] == record for place in pinned.cnf.get(digest, [])):
                errors.append(
                    f"{where}: {raw['record_file']} does not pin CNF hash {digest[:16]}… "
                    "(as a CNF hash, outside controls/)"
                )
            for key in ("cnf_asset", "lrat_asset"):
                asset = folder / raw[key]
                named.add(raw[key])
                if not asset.is_file():
                    errors.append(f"{where}: asset {raw[key]} is not in the stage folder")
                    continue
                size = asset.stat().st_size
                if size != raw[f"{key}_bytes"]:
                    errors.append(f"{where}: {raw[key]} is {size} bytes, the line says {raw[f'{key}_bytes']}")
                elif sha256_stream(asset) != raw[f"{key}_sha256"]:
                    errors.append(f"{where}: {raw[key]} does not have the SHA-256 the line gives")
            tier = tier_for(raw["cnf_bytes"], raw["lrat_bytes"], raw["cake_lpr_args"], threshold)
            entries[digest] = _entry({**raw, "release": "", "tier": tier})
        stray = sorted(p.name for p in folder.iterdir() if p.is_file() and p.name not in named)
        if stray:
            notes.append(f"{slug}: {len(stray)} file(s) in the stage folder have no manifest line yet: {_listed(stray)}")
        unstaged = sorted(h for h in pinned.cnf if h not in entries)
        if unstaged:
            notes.append(
                f"{slug}: {len(unstaged)} of {len(pinned.cnf)} pinned CNF hash(es) have no "
                f"staged proof yet: {_listed([h[:16] for h in unstaged])}"
            )
        staged[slug] = list(entries.values())
    if errors:
        raise ProofsError("\n".join(errors))

    kept = [] if prune or existing is None else [e for e in existing.entries if e.problem not in staged]
    # A kept entry keeps its sizes; its tier follows the threshold in force.
    kept = [
        _entry({**e.to_json(), "tier": tier_for(e.cnf_bytes, e.lrat_bytes, e.cake_lpr_args, threshold)})
        for e in kept
    ]
    entries_all = sorted(
        [*kept, *(e for group in staged.values() for e in group)],
        key=lambda e: (e.problem, e.cnf_sha256),
    )
    # Releases: keep what the existing manifest assigned, then fill from the first release.
    assigned = {
        (e.problem, e.cnf_sha256): e.release
        for e in (existing.entries if existing and existing.release == release else ())
    }
    wanted = [assigned.get((e.problem, e.cnf_sha256), "") for e in entries_all]
    used: dict[str, int] = {}
    for tag in wanted:
        if tag:
            used[tag] = used.get(tag, 0) + 2
    index = 1
    for position, entry in enumerate(entries_all):
        tag = wanted[position]
        if not tag:
            while used.get(release_tag(release, index), 0) + 2 > max_release_assets:
                index += 1
            tag = release_tag(release, index)
            used[tag] = used.get(tag, 0) + 2
        entries_all[position] = dataclasses_replace(entry, release=tag)
    spilled = sorted(tag for tag in used if tag != release)
    if spilled:
        notes.append(
            f"more than {max_release_assets} assets: {', '.join(f'{tag} holds {used[tag]}' for tag in sorted(used))}; "
            "each of these releases must exist and hold its assets"
        )
    manifest = ProofManifest(
        published=existing.published if existing else False,
        release=release,
        base_url=base_url,
        pr_tier_max_bytes=threshold,
        checker=checker,
        entries=tuple(entries_all),
    )
    # The same validation a later load applies, so a manifest that is written always loads.
    manifest = parse_manifest(json.loads(render_manifest(manifest)))
    return Build(manifest=manifest, notes=notes)


def coverage(problems: list[Problem], manifest: ProofManifest) -> list[str]:
    """For each problem that pins a hash or sets sat_proofs: what its records pin, what is
    stored, and the strongest `sat_proofs` value the checks would accept once the manifest
    is published."""
    lines = []
    for problem in problems:
        pinned = pinned_hashes(problem.path, problem.non_cnf_hash_keys) if problem.path.is_dir() else Pinned()
        if not (pinned.any or problem.sat_proofs):
            continue
        stored = manifest.for_problem(problem.slug)
        have = [h for h in pinned.cnf if h in stored]
        scheduled = sum(stored[h].tier == "scheduled" for h in have)
        blockers = []
        if not pinned.cnf:
            blockers.append("no CNF hash pinned")
        if len(have) < len(pinned.cnf):
            blockers.append(f"{len(pinned.cnf) - len(have)} pinned hash(es) without a stored proof")
        if pinned.proof_only:
            blockers.append(f"{len(pinned.proof_only)} object(s) with a proof hash and no CNF hash")
        unnamed = unverified_records(problem, pinned)
        if unnamed:
            blockers.append(f"no verify script names {_listed(unnamed)}")
        without = [r for r in untied_records(pinned, mismatch_controls(problem, pinned)) if r not in unnamed]
        if without:
            blockers.append(f"no bad control pins a hash of {_listed(without)} beside different parameters")
        could = "; ".join(blockers) if blockers else ("ci-scheduled" if scheduled else "ci")
        lines.append(
            f"{problem.slug}: now {problem.sat_proofs or 'not set'}; pins {len(pinned.cnf)} CNF hash(es), "
            f"{len(have)} stored ({len(have) - scheduled} pr, {scheduled} scheduled); "
            + (f"could say {could}" if not blockers else f"cannot say ci: {could}")
        )
    return lines


def tier_summary(manifest: ProofManifest) -> list[str]:
    lines = []
    for tier in TIERS:
        chosen = [e for e in manifest.entries if e.tier == tier]
        download = sum(e.cnf_asset_bytes + e.lrat_asset_bytes for e in chosen)
        plain = sum(e.cnf_bytes + e.lrat_bytes for e in chosen)
        seconds = sum(e.cake_lpr_seconds for e in chosen)
        lines.append(
            f"tier {tier}: {len(chosen)} proof(s) of {len({e.problem for e in chosen})} problem(s), "
            f"{download / 1e6:.1f} MB to download, {plain / 1e6:.1f} MB uncompressed, "
            f"{seconds:.0f} s of cake_lpr when staged"
        )
    return lines


# check-proofs ----------------------------------------------------------------------------


@dataclass
class Report:
    selected: int = 0
    verified: int = 0
    errors: list[str] = field(default_factory=list)
    unpublished: bool = False
    # of the selected: those outside the tier, selected because they were added or changed
    changed: int = 0
    # entries not selected whose two assets were confirmed to exist with the recorded size
    present: int = 0

    @property
    def ok(self) -> bool:
        return not self.errors and not self.unpublished and self.selected > 0 and self.verified == self.selected


def resolve_tool(explicit: str | None, env: str, default: str) -> Path | None:
    """An executable given by flag, by environment variable, or found on PATH."""
    wanted = explicit or os.environ.get(env) or default
    found = shutil.which(wanted)
    return Path(found) if found else None


def _retry_wait(headers: object, attempt: int) -> int:
    """Seconds to wait before another try: what a Retry-After header asks for (a number of
    seconds or a date), else 2, 4, 8, ...; at least 1 and at most MAX_RETRY_WAIT."""
    asked = headers.get("Retry-After") if headers is not None else None
    wait: int | None = None
    if isinstance(asked, str) and asked.strip().isdigit():
        wait = int(asked.strip())
    elif isinstance(asked, str):
        try:
            when = email.utils.parsedate_to_datetime(asked.strip())
            if when.tzinfo is None:
                when = when.replace(tzinfo=dt.timezone.utc)
            wait = int((when - dt.datetime.now(dt.timezone.utc)).total_seconds()) + 1
        except (TypeError, ValueError, OverflowError):
            wait = None
    if wait is None:
        wait = 2 ** (attempt + 1)
    return max(1, min(wait, MAX_RETRY_WAIT))


def _request(
    url: str,
    use: Callable[[http.client.HTTPResponse], object],
    *,
    what: str,
    attempts: int,
    timeout: int,
    sleep: Callable[[int], None],
) -> object:
    """`use(response)` for a GET of `url`. A refusal (429 and 503 among them, and any status
    that comes with Retry-After) and a broken connection are tried again, `attempts` times
    in all, waiting `_retry_wait` between tries; then it fails. A plain 401, 403, 404 or
    410 says the file is not there and fails at once."""
    last: Exception | None = None
    for attempt in range(attempts):
        headers = None
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "conjecture-lab-check-proofs"})
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return use(response)
        except urllib.error.HTTPError as exc:
            last, headers = exc, exc.headers
            if exc.code in (401, 403, 404, 410) and not (headers and headers.get("Retry-After")):
                break  # the asset is not there; trying again does not help
        except (OSError, EOFError, ValueError, http.client.HTTPException) as exc:
            last = exc  # URLError, timeouts, a connection cut mid-body
        if attempt + 1 < attempts:
            sleep(_retry_wait(headers, attempt))
    raise ProofsError(f"{what} failed: {url}: {last}")


def download(
    url: str,
    dest: Path,
    *,
    attempts: int = DOWNLOAD_ATTEMPTS,
    timeout: int = 120,
    sleep: Callable[[int], None] = time.sleep,
) -> None:
    """Fetch `url` to `dest` (written under another name first, so a broken download is
    never mistaken for an asset)."""
    part = dest.with_name(dest.name + ".part")

    def save(response: http.client.HTTPResponse) -> None:
        with part.open("wb") as out:
            shutil.copyfileobj(response, out, 1 << 20)
        part.replace(dest)

    try:
        _request(url, save, what="download", attempts=attempts, timeout=timeout, sleep=sleep)
    finally:
        part.unlink(missing_ok=True)


def remote_size(
    url: str,
    *,
    attempts: int = DOWNLOAD_ATTEMPTS,
    timeout: int = 60,
    sleep: Callable[[int], None] = time.sleep,
) -> int:
    """The size in bytes the server states for `url`: the Content-Length of a GET whose body
    is not read. It fails as a download would when the file is not there."""

    def stated(response: http.client.HTTPResponse) -> int:
        length = response.headers.get("Content-Length")
        if not isinstance(length, str) or not length.strip().isdigit():
            raise ProofsError(f"request failed: {url}: the server states no size")
        return int(length.strip())

    size = _request(url, stated, what="request", attempts=attempts, timeout=timeout, sleep=sleep)
    assert isinstance(size, int)
    return size


def _asset_matches(path: Path, size: int, digest: str) -> bool:
    return path.is_file() and path.stat().st_size == size and sha256_stream(path) == digest


def _decompress(zstd: Path, asset: Path, out: Path, limit: int) -> tuple[str, int]:
    """Decompress `asset` into `out`, hashing as it goes and stopping past `limit` bytes.
    Returns (SHA-256, size) of what was written."""
    digest = hashlib.sha256()
    total = 0
    with tempfile.TemporaryFile() as stderr, out.open("wb") as target:
        try:
            proc = subprocess.Popen(
                [str(zstd), "-d", "--long=27", "-q", "-c", "--", str(asset)],
                stdout=subprocess.PIPE,
                stderr=stderr,
            )
        except OSError as exc:
            raise ProofsError(f"cannot run zstd ({zstd}): {exc}") from exc
        assert proc.stdout is not None
        try:
            while chunk := proc.stdout.read(1 << 20):
                total += len(chunk)
                if total > limit:
                    proc.kill()
                    raise ProofsError(
                        f"{asset.name} decompresses to more than the {limit} bytes the manifest states"
                    )
                digest.update(chunk)
                target.write(chunk)
        finally:
            proc.stdout.close()
            code = proc.wait()
        if code != 0:
            stderr.seek(0)
            detail = stderr.read().decode("utf-8", "replace").strip()
            raise ProofsError(f"zstd could not decompress {asset.name} (exit {code}): {detail}")
    return digest.hexdigest(), total


def run_checker(
    checker: Path, args: Iterable[str], cnf: Path, lrat: Path, timeout: int
) -> str | None:
    """None when the checker verified the proof, else why not. The proof holds only when
    the checker exits 0 and prints exactly `s VERIFIED UNSAT` on stdout."""
    try:
        proc = subprocess.run(
            [str(checker), *args, str(cnf), str(lrat)],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return f"the checker ran past {timeout} s"
    except OSError as exc:
        return f"cannot run the checker ({checker}): {exc}"
    if proc.returncode == 0 and proc.stdout.splitlines() == [VERIFIED_LINE]:
        return None
    said = " | ".join(part.strip()[:300] for part in (proc.stdout, proc.stderr) if part.strip())
    return (
        f"the checker did not verify the proof (exit {proc.returncode}; "
        f"wanted exactly {VERIFIED_LINE!r} on stdout): {said or 'it printed nothing'}"
    )


# A one-clause-pair formula with its proof, and a satisfiable formula. A checker that does
# not tell them apart is not checking anything.
_SELFTEST_UNSAT = "p cnf 1 2\n1 0\n-1 0\n"
_SELFTEST_PROOF = "3 0 1 2 0\n"
_SELFTEST_SAT = "p cnf 1 1\n1 0\n"


def selftest_checker(checker: Path, workdir: Path, timeout: int = 120) -> str | None:
    """None when the checker accepts a valid two-clause refutation and rejects the same
    proof for a satisfiable formula."""
    unsat, sat, proof = workdir / "selftest_unsat.cnf", workdir / "selftest_sat.cnf", workdir / "selftest.lrat"
    unsat.write_text(_SELFTEST_UNSAT)
    sat.write_text(_SELFTEST_SAT)
    proof.write_text(_SELFTEST_PROOF)
    try:
        refused = run_checker(checker, (), unsat, proof, timeout)
        if refused is not None:
            return f"the checker failed its self-test: it rejected a valid two-clause refutation: {refused}"
        if run_checker(checker, (), sat, proof, timeout) is None:
            return (
                "the checker failed its self-test: it verified a proof for a satisfiable "
                "formula, so it is not checking anything"
            )
    finally:
        for path in (unsat, sat, proof):
            path.unlink(missing_ok=True)
    return None


def check_entry(
    entry: Entry, cnf_asset: Path, lrat_asset: Path, checker: Path, zstd: Path, workdir: Path, timeout: int
) -> str | None:
    """None when the stored pair is what the manifest says and the checker verifies it,
    else the first thing that is wrong."""
    for label, asset, size, digest in (
        ("CNF asset", cnf_asset, entry.cnf_asset_bytes, entry.cnf_asset_sha256),
        ("proof asset", lrat_asset, entry.lrat_asset_bytes, entry.lrat_asset_sha256),
    ):
        actual_size = asset.stat().st_size
        if actual_size != size:
            return f"{label} {asset.name} is {actual_size} bytes, the manifest says {size}"
        actual = sha256_stream(asset)
        if actual != digest:
            return f"{label} {asset.name} has SHA-256 {actual}, the manifest says {digest}"
    cnf, lrat = workdir / "formula.cnf", workdir / "proof.lrat"
    try:
        for label, asset, out, size, digest, key in (
            ("stored CNF", cnf_asset, cnf, entry.cnf_bytes, entry.cnf_sha256, "cnf_sha256"),
            ("stored proof", lrat_asset, lrat, entry.lrat_bytes, entry.lrat_sha256, "lrat_sha256"),
        ):
            try:
                actual, actual_size = _decompress(zstd, asset, out, size)
            except ProofsError as exc:
                return str(exc)
            if actual != digest:
                return f"the {label} hashes to {actual}, not to its {key} {digest}"
            if actual_size != size:
                return f"the {label} is {actual_size} bytes, the manifest says {size}"
        return run_checker(checker, entry.cake_lpr_args, cnf, lrat, timeout)
    finally:
        cnf.unlink(missing_ok=True)
        lrat.unlink(missing_ok=True)


def select(manifest: ProofManifest, tier: str, problem: str | None) -> list[Entry]:
    return [
        e
        for e in manifest.entries
        if (tier == "all" or e.tier == tier) and (problem is None or e.problem == problem)
    ]


# What every entry shares: where an asset is fetched from, how it is unpacked, what checks it.
_SHARED_KEYS = ("schema", "base_url", "compression", "checker")


def changed_entries(manifest: ProofManifest, base: object) -> list[Entry]:
    """The entries that `base` does not hold exactly as they are now: the ones a change adds
    or changes. `base` is the JSON of an earlier proofs/manifest.json, or None for none.

    An entry is unchanged only if the base holds the same JSON object for it, key for key.
    Every entry counts as changed when the base is no manifest (None, or not readable as
    one), when it differs in one of `_SHARED_KEYS`, or when it was not published: entries of
    an unpublished manifest have no assets to check, so no run has checked them.
    """
    current = json.loads(render_manifest(manifest))
    if (
        not isinstance(base, dict)
        or base.get("published") is not True
        or not isinstance(base.get("proofs"), list)
        or any(base.get(key) != current[key] for key in _SHARED_KEYS)
    ):
        return list(manifest.entries)
    known = {json.dumps(raw, sort_keys=True) for raw in base["proofs"] if isinstance(raw, dict)}
    return [e for e in manifest.entries if json.dumps(e.to_json(), sort_keys=True) not in known]


def base_manifest(root: Path, ref: str) -> object:
    """The JSON of proofs/manifest.json at the merge base of `ref` and HEAD, for
    `changed_entries`: None when that commit has no manifest, {} when its manifest is not
    JSON (so nothing is known to be unchanged). ProofsError when git cannot name the commit:
    an unknown ref, or a checkout too shallow to hold the merge base."""

    def git(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)

    found = git("merge-base", ref, "HEAD") if not ref.startswith("-") else None
    if found is None or found.returncode != 0 or not found.stdout.strip():
        detail = (found.stderr.strip() if found else "") or "no common commit"
        raise ProofsError(
            f"cannot find the merge base of {ref} and HEAD ({detail}); the checkout needs "
            "the history back to it (fetch-depth: 0)"
        )
    commit = found.stdout.strip()
    listed = git("ls-tree", "--name-only", commit, "--", MANIFEST)
    if listed.returncode != 0:
        raise ProofsError(f"cannot read commit {commit}: {listed.stderr.strip()}")
    if not listed.stdout.strip():
        return None
    shown = git("show", f"{commit}:./{MANIFEST}")
    if shown.returncode != 0:
        raise ProofsError(f"cannot read {MANIFEST} at {commit}: {shown.stderr.strip()}")
    try:
        return json.loads(shown.stdout)
    except json.JSONDecodeError:
        return {}


def run_check(
    root: Path,
    *,
    tier: str = "all",
    problem: str | None = None,
    base: object = NOT_COMPARED,
    assets_dir: Path | None = None,
    cache: Path | None = None,
    checker: str | None = None,
    zstd: str | None = None,
    timeout: int = 3 * 3600,
    fetch: Callable[[str, Path], None] = download,
    probe: Callable[[str], int] = remote_size,
    fetch_jobs: int = 8,
    check_jobs: int = 1,
    out: Callable[[str], None] = print,
) -> Report:
    """Check every selected stored proof. An entry counts as verified only after its assets
    matched the manifest, its CNF and proof matched their hashes, and the checker printed
    the verified line; everything else is an error naming the problem and the hash.

    With `base` (the JSON of an earlier manifest, or None for none; see `changed_entries`)
    the selection grows by every entry added or changed since then, whatever its tier, and
    each entry still not selected has both assets confirmed: there, with the recorded size
    (a file in `assets_dir`, or the size `probe(url)` returns). An asset that is not there
    is an error, so an entry is never passed over unseen.

    `check_jobs` proofs are checked at a time, each unpacked in its own folder; results are
    reported in manifest order. Each checker process may use its full heap (4 GiB unless the
    entry says otherwise), so the caller picks a number that fits the machine."""
    report = Report()
    try:
        manifest = load_manifest(root)
    except ProofsError as exc:
        report.errors.append(f"{MANIFEST}: {exc}")
        return report
    chosen = select(manifest, tier, problem)
    others: list[Entry] = []
    if base is not NOT_COMPARED:
        in_tier = {(e.problem, e.cnf_sha256) for e in chosen}
        wanted = in_tier | {
            (e.problem, e.cnf_sha256)
            for e in changed_entries(manifest, base)
            if problem is None or e.problem == problem
        }
        report.changed = len(wanted) - len(in_tier)
        chosen = [e for e in manifest.entries if (e.problem, e.cnf_sha256) in wanted]
        others = [
            e
            for e in manifest.entries
            if (e.problem, e.cnf_sha256) not in wanted and (problem is None or e.problem == problem)
        ]
    report.selected = len(chosen)
    if not chosen:
        scope = f"tier {tier}" + (f", problem {problem}" if problem else "")
        report.errors.append(f"{MANIFEST} has no stored proof for {scope}: nothing was checked")
        return report
    if assets_dir is None and not manifest.published:
        report.unpublished = True
        report.errors.append(
            f'{MANIFEST} has "published": false: the release assets are not uploaded, so '
            f"none of the {len(chosen)} selected proof(s) was checked. Pass --assets-dir to "
            "check staged files"
        )
        return report
    checker_path = resolve_tool(checker, CHECKER_ENV, "cake_lpr")
    if checker_path is None:
        report.errors.append(
            f"no checker: {checker or os.environ.get(CHECKER_ENV) or 'cake_lpr'} is not an "
            f"executable (pass --checker or set {CHECKER_ENV}); none of the "
            f"{len(chosen)} selected proof(s) was checked"
        )
        return report
    zstd_path = resolve_tool(zstd, ZSTD_ENV, "zstd")
    if zstd_path is None:
        report.errors.append(
            f"no zstd binary found (set {ZSTD_ENV}); none of the {len(chosen)} selected proof(s) was checked"
        )
        return report

    with tempfile.TemporaryDirectory(prefix="check-proofs-") as tmp:
        workdir = Path(tmp)
        failed = selftest_checker(checker_path, workdir)
        if failed is not None:
            report.errors.append(f"{failed}; none of the {len(chosen)} selected proof(s) was checked")
            return report

        located: dict[tuple[str, str], Path | str] = {}
        if assets_dir is not None:
            for entry in chosen:
                for name in (entry.cnf_asset, entry.lrat_asset):
                    places = (assets_dir / name, assets_dir / entry.problem / name)
                    found = next((p for p in places if p.is_file()), None)
                    located[entry.tag, name] = found or f"asset {name} is not in {assets_dir}"
        else:
            cache = cache or root / DEFAULT_CACHE
            cache.mkdir(parents=True, exist_ok=True)

            def obtain(job: tuple[Entry, str, int, str]) -> tuple[tuple[str, str], Path | str]:
                entry, name, size, digest = job
                path = cache / name
                # A second try covers a transfer that was cut short; a file that is still
                # not the asset goes on to check_entry, which says what is wrong with it.
                for _ in range(2):
                    if _asset_matches(path, size, digest):
                        break
                    try:
                        fetch(manifest.url(entry, name), path)
                    except Exception as exc:  # noqa: BLE001 - any failure is this proof's failure
                        return (entry.tag, name), f"{exc}" if isinstance(exc, ProofsError) else f"download failed: {exc!r}"
                return (entry.tag, name), path

            jobs = [
                job
                for e in chosen
                for job in (
                    (e, e.cnf_asset, e.cnf_asset_bytes, e.cnf_asset_sha256),
                    (e, e.lrat_asset, e.lrat_asset_bytes, e.lrat_asset_sha256),
                )
            ]
            with ThreadPoolExecutor(max_workers=max(1, fetch_jobs)) as pool:
                located = dict(pool.map(obtain, jobs))

        def asset_problem(entry: Entry) -> str | None:
            """None when both assets of an entry that is not checked here are there with
            the recorded size, else what is wrong with the first that is not."""
            for name, size in ((entry.cnf_asset, entry.cnf_asset_bytes), (entry.lrat_asset, entry.lrat_asset_bytes)):
                if assets_dir is not None:
                    places = (assets_dir / name, assets_dir / entry.problem / name)
                    found = next((p for p in places if p.is_file()), None)
                    if found is None:
                        return f"asset {name} is not in {assets_dir}"
                    actual = found.stat().st_size
                else:
                    try:
                        actual = probe(manifest.url(entry, name))
                    except Exception as exc:  # noqa: BLE001 - any failure is this entry's failure
                        return f"{exc}" if isinstance(exc, ProofsError) else f"request failed: {exc!r}"
                if actual != size:
                    return f"asset {name} is {actual} bytes, the manifest says {size}"
            return None

        with ThreadPoolExecutor(max_workers=max(1, fetch_jobs)) as pool:
            for entry, wrong in zip(others, pool.map(asset_problem, others)):
                if wrong is None:
                    report.present += 1
                    out(f"present   {entry.tag}  (both assets have the recorded size; not re-checked here)")
                else:
                    report.errors.append(f"{entry.tag}: {wrong}")
                    out(f"MISSING   {entry.tag}  {wrong}")

        def verdict(entry: Entry) -> tuple[str | None, float]:
            cnf_asset, lrat_asset = located[entry.tag, entry.cnf_asset], located[entry.tag, entry.lrat_asset]
            started = time.monotonic()
            problem_found = next((p for p in (cnf_asset, lrat_asset) if isinstance(p, str)), None)
            if problem_found is None:
                assert isinstance(cnf_asset, Path) and isinstance(lrat_asset, Path)
                with tempfile.TemporaryDirectory(dir=workdir) as own:
                    problem_found = check_entry(
                        entry, cnf_asset, lrat_asset, checker_path, zstd_path, Path(own), timeout
                    )
            return problem_found, time.monotonic() - started

        with ThreadPoolExecutor(max_workers=max(1, check_jobs)) as pool:
            for entry, (problem_found, seconds) in zip(chosen, pool.map(verdict, chosen)):
                if problem_found is None:
                    report.verified += 1
                    out(f"verified  {entry.tag}  ({(entry.cnf_bytes + entry.lrat_bytes) / 1e6:.1f} MB, {seconds:.1f} s)")
                else:
                    report.errors.append(f"{entry.tag}: {problem_found}")
                    out(f"FAILED    {entry.tag}  {problem_found}")
    return report
