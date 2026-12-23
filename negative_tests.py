"""Negative tests for stored SAT proofs: every way a wrong upper bound could get past the
checks is built here as a tiny fixture in a temporary folder and shown to FAIL, with the
message it fails with. One good fixture shows the same code can pass.

    uv run python negative_tests.py        # prints one line per case, exits 1 if any misbehaves
    uv run pytest tests/test_negative.py   # the same cases, collected by pytest

The cases that run the real checker need cake_lpr: pass its path in CONJECTURE_LAB_CAKE_LPR
(or have `cake_lpr` on PATH). Without it those cases FAIL. They are skipped only when
CONJECTURE_LAB_NO_CHECKER=1 says outright that there is no checker, and never in CI. zstd
must be on PATH (or in CONJECTURE_LAB_ZSTD).

The formulas and proofs are tests/fixtures/proofs/ (see generate.py there): the Schur
formula for [1, 5] (unsatisfiable, S(2) = 4), the one for [1, 4] (satisfiable), and a
pigeonhole formula with its own proof. The fixture problem's verify script is verify.py in
that folder: it rebuilds each of these formulas from the record's parameters.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from conjecture_lab import manifest, proofs, records

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "tests" / "fixtures" / "proofs"
NO_CHECKER_ENV = "CONJECTURE_LAB_NO_CHECKER"
SLUG = "demo_bound"
CHECKER_PIN = {
    "name": "cake_lpr",
    "repository": "https://github.com/tanyongkiam/cake_lpr",
    "commit": "2f20b1486c7c22d9e78417c6e956004b3f0bf1f2",
    "build": "make cake_lpr",
    "sources": {name: "0" * 64 for name in proofs.CHECKER_SOURCES},
    "verified_line": proofs.VERIFIED_LINE,
}
RELEASE = "proofs-test"
BASE_URL = "https://github.com/example/example/releases/download/"
# Link (a) in miniature: a verify script that rebuilds each CNF from the record's parameters
# and compares its SHA-256 with the record (tests/fixtures/proofs/verify.py).
VERIFY = (FIXTURES / "verify.py").read_text(encoding="utf-8")
# What stood here before: a script that only names the record. The file-name rule accepts
# it, so it is the stand-in for a verify script that ties no hash to any parameter.
NAMES_ONLY_VERIFY = "# rebuilds each CNF listed in unsat.json and compares its SHA-256 with the record\n"
# The bad control every `ci` problem needs: a recorded hash beside other parameters.
MISMATCH_CONTROL = "controls/verify/bad/other_parameters.json"
LITERATURE = "# Demo\n\n## Literature check\n\nSchur (1916).\n\n## Target screen\n\nA fixture.\n"


def fixture(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parameters(digest: str) -> dict:
    """The parameters that VERIFY rebuilds the fixture CNF with this hash from ({"n": 5} for
    a hash that is no fixture's, as a record with a made-up hash would say)."""
    known = {
        sha256(fixture("schur2_n5.cnf")): {"n": 5},
        sha256(fixture("schur2_n4.cnf")): {"n": 4},
        sha256(fixture("php_4_3.cnf")): {"pigeons": 4, "holes": 3},
    }
    return dict(known.get(digest, {"n": 5}))


# Building a tiny checkout with one SAT upper bound -------------------------------------------


def make_repo(tmp: Path) -> Path:
    """An empty conjecture-lab checkout in `tmp`."""
    root = tmp / "repo"
    (root / "problems").mkdir(parents=True)
    (root / "lakefile.toml").write_text('name = "ConjectureLab"\n')
    manifest.write(root, [])
    return root


def add_problem(
    root: Path,
    pinned: list[str],
    *,
    slug: str = SLUG,
    key: str = "cnf_sha256",
    sat_proofs: str = "ci",
    claim: str = "S(2) <= 4: the formula for [1, 5] is unsatisfiable",
    extra: dict | None = None,
    **fields: object,
) -> manifest.Problem:
    """A problem whose record unsat.json pins the hashes in `pinned` under `key`."""
    path = root / "problems" / slug
    path.mkdir(parents=True)
    (path / "STATEMENT.md").write_text(LITERATURE)
    (path / "RESULT.md").write_text("# Result\n")
    runs = [{**parameters(digest), key: digest, **(extra or {})} for digest in pinned]
    (path / "unsat.json").write_text(json.dumps({"unsat": runs}, indent=1) + "\n")
    (path / "verify.py").write_text(VERIFY)
    if runs:
        add_mismatch_control(path)
    fields.setdefault("verify", ("verify.py",))
    problem = manifest.Problem(
        slug=slug, path=path, title="Demo bound", status="partial", claim=claim,
        sat_proofs=sat_proofs, **fields,
    )
    manifest.write(root, [*manifest.load(root), problem])
    return next(p for p in manifest.load(root) if p.slug == slug)


def add_mismatch_control(folder: Path) -> Path:
    """The known-bad input that shows the verify script ties a hash to its parameters: the
    record's first run with the same hash and its first parameter lowered by one."""
    first = json.loads((folder / "unsat.json").read_text())["unsat"][0]
    name = next(iter(first))
    control = folder / MISMATCH_CONTROL
    control.parent.mkdir(parents=True, exist_ok=True)
    control.write_text(json.dumps({"unsat": [first | {name: first[name] - 1}]}, indent=1) + "\n")
    return control


def zstd_binary() -> str:
    found = shutil.which(os.environ.get(proofs.ZSTD_ENV) or "zstd")
    if not found:
        raise AssertionError(f"zstd is not on PATH (set {proofs.ZSTD_ENV}); the fixtures cannot be built")
    return found


def compress(data: bytes, dest: Path) -> None:
    subprocess.run(
        [zstd_binary(), "-19", "--long=27", "-q", "-f", "-o", str(dest)], input=data, check=True
    )


def stage_pair(
    stage: Path, cnf: bytes, lrat: bytes, *, recorded: bytes | None = None, slug: str = SLUG
) -> dict:
    """Stage `cnf` and `lrat` as the stored pair of the CNF hash of `recorded` (default: of
    `cnf` itself), as a staging agent would, and return the stage line."""
    digest = sha256(recorded if recorded is not None else cnf)
    folder = stage / slug
    folder.mkdir(parents=True, exist_ok=True)
    stem = f"{slug}--{digest[:16]}"
    cnf_asset, lrat_asset = folder / f"{stem}.cnf.zst", folder / f"{stem}.lrat.zst"
    compress(cnf, cnf_asset)
    compress(lrat, lrat_asset)
    line = {
        "problem": slug,
        "cnf_sha256": digest,
        "record_file": f"problems/{slug}/unsat.json",
        "claim": "n=5: UNSAT",
        "cnf_bytes": len(cnf),
        "lrat_bytes": len(lrat),
        "lrat_sha256": sha256(lrat),
        "cnf_asset": cnf_asset.name,
        "cnf_asset_sha256": proofs.sha256_stream(cnf_asset),
        "cnf_asset_bytes": cnf_asset.stat().st_size,
        "lrat_asset": lrat_asset.name,
        "lrat_asset_sha256": proofs.sha256_stream(lrat_asset),
        "lrat_asset_bytes": lrat_asset.stat().st_size,
        "solver": "CaDiCaL 3.1.1 --unsat --lrat=true --binary=false",
        "solve_seconds": 0.01,
        "cake_lpr": proofs.VERIFIED_LINE,
        "cake_lpr_seconds": 0.01,
        "cake_lpr_args": [],
        "lrat_check": proofs.LRAT_CHECK_LINE,
    }
    with (folder / "manifest.jsonl").open("a") as handle:
        handle.write(json.dumps(line) + "\n")
    return line


def write_manifest(root: Path, stage: Path, *, published: bool = False) -> proofs.ProofManifest:
    """proofs/manifest.json for everything staged, built by the real builder."""
    build = proofs.build_manifest(
        root, stage, manifest.load(root), existing=None, checker=CHECKER_PIN,
        release=RELEASE, base_url=BASE_URL,
    )
    stored = dataclasses.replace(build.manifest, published=published)
    path = root / proofs.MANIFEST
    path.parent.mkdir(exist_ok=True)
    path.write_text(proofs.render_manifest(stored))
    return stored


def setup(
    tmp: Path, cnf: bytes, lrat: bytes, *, recorded: bytes | None = None, published: bool = False
) -> tuple[Path, Path]:
    """A checkout whose one problem pins the CNF hash of `recorded` (default `cnf`), with
    `cnf` and `lrat` staged and listed in the manifest as its stored proof."""
    root = make_repo(tmp)
    add_problem(root, [sha256(recorded if recorded is not None else cnf)])
    stage = tmp / "stage"
    stage_pair(stage, cnf, lrat, recorded=recorded)
    write_manifest(root, stage, published=published)
    return root, stage


def real_checker() -> str | None:
    found = proofs.resolve_tool(None, proofs.CHECKER_ENV, "cake_lpr")
    return str(found) if found else None


def check(root: Path, stage: Path | None, **kwargs: object) -> proofs.Report:
    return proofs.run_check(root, assets_dir=stage, out=lambda line: None, **kwargs)


def stub_checker(tmp: Path, body: str) -> str:
    """An executable that stands in for a checker; `body` is Python run with sys.argv."""
    path = tmp / "stub_checker"
    path.write_text(f"#!{sys.executable}\nimport sys\n{body}\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return str(path)


def plumbing_checker(tmp: Path) -> str:
    """A stand-in for cases that fail before any proof is read: it passes the self-test
    (it rejects the self-test's satisfiable formula) and accepts everything else."""
    return stub_checker(
        tmp, f"print({proofs.VERIFIED_LINE!r}) if 'p cnf 1 1' not in open(sys.argv[-2]).read() else None"
    )


def expect_failure(report: proofs.Report, *needles: str) -> str:
    """The run failed, verified nothing, and said why; returns the message."""
    text = "\n".join(report.errors)
    assert not report.ok, "the check passed, but it must fail"
    assert report.verified == 0, f"{report.verified} proof(s) were reported verified"
    for needle in needles:
        assert needle in text, f"expected {needle!r} in the failure message, got: {text or '(no message)'}"
    assert SLUG in text or "selected proof" in text, f"the message does not name the problem: {text}"
    return text


def expect_errors(errors: list[str], *needles: str) -> str:
    text = "\n".join(errors)
    assert errors, "no error was reported, but the check must fail"
    for needle in needles:
        assert needle in text, f"expected {needle!r} in the failure message, got: {text}"
    return text


# The cases -----------------------------------------------------------------------------------


def good_fixture_passes(tmp: Path) -> str:
    cnf, lrat = fixture("schur2_n5.cnf"), fixture("schur2_n5.lrat")
    root, stage = setup(tmp, cnf, lrat)
    report = check(root, stage)
    assert report.ok and report.verified == report.selected == 1, report.errors
    # and the fail-closed coupling accepts `ci` for it once the manifest is published
    write_manifest(root, stage, published=True)
    problems = manifest.load(root)
    assert proofs.check_problem(root, problems[0]) == []
    assert proofs.check_manifest(root, problems) == []
    # link (a), run: the verify script accepts the record and rejects its hash beside n = 4
    assert records.run_verify(root, problems[0]) == []
    return "1 stored proof verified by cake_lpr; `sat_proofs = ci` accepted"


def tampered_proof(tmp: Path) -> str:
    """One hint of the last step changed; the manifest carries the tampered proof's own
    hash, so only the checker stands in the way."""
    lines = fixture("schur2_n5.lrat").decode().splitlines()
    last = lines[-1].split()
    assert last[1] == "0" and last[-1] == "0", "the last step should derive the empty clause"
    last[-2] = str(int(last[-2]) - 1)  # clause 11 -> clause 10
    tampered = ("\n".join([*lines[:-1], " ".join(last)]) + "\n").encode()
    root, stage = setup(tmp, fixture("schur2_n5.cnf"), tampered)
    return expect_failure(check(root, stage), "did not verify the proof")


def truncated_proof(tmp: Path) -> str:
    lines = fixture("schur2_n5.lrat").decode().splitlines()
    truncated = ("\n".join(lines[:-1]) + "\n").encode()  # the empty clause is never derived
    root, stage = setup(tmp, fixture("schur2_n5.cnf"), truncated)
    return expect_failure(check(root, stage), "did not verify the proof")


def proof_of_a_different_cnf(tmp: Path) -> str:
    root, stage = setup(tmp, fixture("schur2_n5.cnf"), fixture("php_4_3.lrat"))
    return expect_failure(check(root, stage), "did not verify the proof")


def wrong_cnf_under_the_recorded_hash(tmp: Path) -> str:
    """The record pins the right hash, but the stored CNF is another formula, one that is
    unsatisfiable and comes with a valid proof. The checker would accept that pair, so
    the CNF hash check has to reject it."""
    root, stage = setup(
        tmp, fixture("php_4_3.cnf"), fixture("php_4_3.lrat"), recorded=fixture("schur2_n5.cnf")
    )
    return expect_failure(check(root, stage), "the stored CNF hashes to", "not to its cnf_sha256")


def false_bound_with_made_up_proof(tmp: Path) -> str:
    """The attack this work closes: a record "S(2) <= 3" with the true hash of the true CNF
    for [1, 4], which is satisfiable, and proof fields that are made up."""
    sat = fixture("schur2_n4.cnf")
    made_up = b"9 0 1 2 3 4 5 6 7 8 0\n"
    root, stage = setup(tmp, sat, made_up)
    text = expect_failure(check(root, stage), "did not verify the proof")
    # the same with a real proof borrowed from the unsatisfiable instance next to it
    root, stage = setup(tmp / "borrowed", sat, fixture("schur2_n5.lrat"))
    expect_failure(check(root, stage), "did not verify the proof")
    return text


def valid_proof_under_a_hash_recorded_with_other_parameters(tmp: Path) -> str:
    """The mismatched parameter. Beside the honest run, the record says
    {"n": 4, "claim": "S(2) <= 3"} with the hash of the pigeonhole CNF, and that CNF is
    stored with its own valid proof. Link (b) holds: cake_lpr verifies the stored pair, and
    every rule that only reads files is met. The bound is false, so link (a) has to refuse
    it when it is run: the CNF rebuilt for n = 4 does not have the recorded hash."""
    schur, php = fixture("schur2_n5.cnf"), fixture("php_4_3.cnf")
    root = make_repo(tmp)
    add_problem(root, [sha256(schur)])
    folder = root / "problems" / SLUG
    record = folder / "unsat.json"
    data = json.loads(record.read_text())
    data["unsat"].append({"n": 4, "claim": "S(2) <= 3", "cnf_sha256": sha256(php)})
    record.write_text(json.dumps(data))
    stage = tmp / "stage"
    stage_pair(stage, schur, fixture("schur2_n5.lrat"))
    stage_pair(stage, php, fixture("php_4_3.lrat"))
    write_manifest(root, stage, published=True)
    problem = manifest.load(root)[0]
    report = check(root, stage)
    assert report.ok and report.verified == 2, f"both stored pairs are valid refutations: {report.errors}"
    assert proofs.check_manifest(root, [problem]) == [] and proofs.check_problem(root, problem) == []
    text = expect_errors(
        records.run_verify(root, problem),
        f"{SLUG}: sat_proofs = 'ci', but no verify script ties the CNF hashes in unsat.json",
        "verify.py rejects unsat.json",
        "n = 4: the rebuilt CNF hashes to " + sha256(fixture("schur2_n4.cnf")),
        "but the record pins " + sha256(php),
    )
    # a verify script that only names the record accepts the record, and the same hash
    # beside any other parameter with it
    (folder / "verify.py").write_text(NAMES_ONLY_VERIFY)
    assert proofs.check_problem(root, problem) == []
    expect_errors(
        records.run_verify(root, problem),
        f"{SLUG}: sat_proofs = 'ci'", f"verify.py accepts {MISMATCH_CONTROL}", "beside different parameters",
    )
    # and without such a control there is nothing to run, so `ci` is refused on sight
    (folder / MISMATCH_CONTROL).unlink()
    expect_errors(
        proofs.check_problem(root, problem),
        f"{SLUG}: sat_proofs = 'ci', but no listed verify script that names unsat.json has a bad control",
    )
    assert any("has a bad control" in e for e in records.check_problem(root, problem))
    return text


def asset_differs_from_manifest(tmp: Path) -> str:
    """A stored file that is not the one the manifest names, by hash and then by size. The
    checker here says yes to almost anything, so the asset check is what fails."""
    root, stage = setup(tmp, fixture("schur2_n5.cnf"), fixture("schur2_n5.lrat"))
    stored = proofs.load_manifest(root).entries[0]
    asset = stage / SLUG / stored.lrat_asset
    original = asset.read_bytes()
    workdir = tmp / "work"
    workdir.mkdir()
    yes = Path(stub_checker(tmp, f"print({proofs.VERIFIED_LINE!r})"))
    zstd = Path(zstd_binary())

    def run() -> str | None:
        return proofs.check_entry(stored, stage / SLUG / stored.cnf_asset, asset, yes, zstd, workdir, 60)

    assert run() is None, "the untouched pair should pass this stub"
    asset.write_bytes(bytes([original[0] ^ 1]) + original[1:])
    by_hash = run()
    assert by_hash and "has SHA-256" in by_hash and "the manifest says" in by_hash, by_hash
    asset.write_bytes(original + b"\0")
    by_size = run()
    assert by_size and "bytes, the manifest says" in by_size, by_size
    asset.write_bytes(bytes([original[0] ^ 1]) + original[1:])
    return expect_failure(check(root, stage, checker=real_checker() or plumbing_checker(tmp)), "has SHA-256")


def hash_without_stored_proof_while_status_says_ci(tmp: Path) -> str:
    """`conjecture-lab check`, no downloads: a record pins a CNF hash, status.toml says
    `ci`, and the manifest has no proof for that hash."""
    root, stage = setup(tmp, fixture("schur2_n5.cnf"), fixture("schur2_n5.lrat"))
    write_manifest(root, stage, published=True)
    false_bound = sha256(fixture("schur2_n4.cnf"))
    record = root / "problems" / SLUG / "unsat.json"
    data = json.loads(record.read_text())
    data["unsat"].append({"n": 4, "claim": "S(2) <= 3", "cnf_sha256": false_bound})
    record.write_text(json.dumps(data))
    problem = manifest.load(root)[0]
    text = expect_errors(proofs.check_problem(root, problem), "have no stored proof", false_bound[:16])
    assert any("have no stored proof" in e for e in records.check_problem(root, problem))

    # renaming the key does not hide the hash
    data["unsat"][-1] = {"n": 4, "claim": "S(2) <= 3", "formula_digest": false_bound}
    record.write_text(json.dumps(data))
    expect_errors(proofs.check_problem(root, problem), "have no stored proof", "formula_digest")
    # nor does parking it under a proof key: alone, or in a list beside an honest run's hash
    data["unsat"][-1] = {"n": 4, "claim": "S(2) <= 3", "lrat_sha256": false_bound}
    record.write_text(json.dumps(data))
    expect_errors(proofs.check_problem(root, problem), "hold a proof hash and no CNF hash")
    honest = data["unsat"][0] | {"lrat_sha256": ["ab" * 32, false_bound]}
    record.write_text(json.dumps({"unsat": [honest]}))
    expect_errors(proofs.check_problem(root, problem), "have no stored proof", false_bound[:16])
    # nor does a record that no verify script reads, even with a stored proof for its hash:
    # nothing ties that hash to the formula the claim is about
    record.write_text(json.dumps({"unsat": [data["unsat"][0]]}))
    assert proofs.check_problem(root, problem) == []
    record.rename(record.with_name("more.json"))
    expect_errors(proofs.check_problem(root, problem), "no listed verify script names more.json")
    # a problem that pins a hash must say how it is checked
    silent = dataclasses.replace(problem, sat_proofs="")
    expect_errors(proofs.check_problem(root, silent), "does not say how the SAT refutations are checked")
    # and `off-ci` or `unchecked` must be said in the claim, in those words
    for mode, words in proofs.CLAIM_WORDS.items():
        quiet = dataclasses.replace(problem, sat_proofs=mode)
        expect_errors(proofs.check_problem(root, quiet), f"must contain the words {words!r}")
        said = dataclasses.replace(quiet, claim=f"{problem.claim}; the refutation is {words}")
        assert proofs.check_problem(root, said) == []
    return text


def ci_claimed_before_the_proofs_are_published(tmp: Path) -> str:
    root, stage = setup(tmp, fixture("schur2_n5.cnf"), fixture("schur2_n5.lrat"), published=False)
    problem = manifest.load(root)[0]
    text = expect_errors(proofs.check_problem(root, problem), '"published": false')
    report = proofs.run_check(root, out=lambda line: None)  # no --assets-dir: nothing to download
    assert report.unpublished and not report.ok and report.verified == 0
    expect_errors(report.errors, '"published": false', "was checked")
    return text


def missing_checker(tmp: Path) -> str:
    root, stage = setup(tmp, fixture("schur2_n5.cnf"), fixture("schur2_n5.lrat"))
    report = check(root, stage, checker=str(tmp / "no" / "cake_lpr"))
    return expect_failure(report, "no checker", "none of the 1 selected proof(s) was checked")


def checker_that_accepts_everything(tmp: Path) -> str:
    root, stage = setup(tmp, fixture("schur2_n4.cnf"), b"9 0 1 2 0\n")
    yes = stub_checker(tmp, f"print({proofs.VERIFIED_LINE!r})")
    return expect_failure(check(root, stage, checker=yes), "failed its self-test")


def missing_asset(tmp: Path) -> str:
    root, stage = setup(tmp, fixture("schur2_n5.cnf"), fixture("schur2_n5.lrat"))
    stored = proofs.load_manifest(root).entries[0]
    (stage / SLUG / stored.lrat_asset).unlink()
    return expect_failure(check(root, stage, checker=real_checker() or plumbing_checker(tmp)), "is not in")


def proof_for_an_unpinned_hash(tmp: Path) -> str:
    """A stored proof for a hash that no record pins: the manifest builder refuses the stage
    line, and `conjecture-lab check` refuses the same entry written into the manifest."""
    root = make_repo(tmp)
    add_problem(root, [sha256(fixture("schur2_n5.cnf"))])
    stage = tmp / "stage"
    stage_pair(stage, fixture("php_4_3.cnf"), fixture("php_4_3.lrat"))  # hash no record pins
    try:
        write_manifest(root, stage)
    except proofs.ProofsError as exc:
        text = str(exc)
    else:
        raise AssertionError("the builder accepted a proof for a hash no record pins")
    assert "does not pin CNF hash" in text, text
    # the same entry written into the manifest by hand is caught by `conjecture-lab check`
    shutil.rmtree(stage)
    stage_pair(stage, fixture("schur2_n5.cnf"), fixture("schur2_n5.lrat"))
    stored = write_manifest(root, stage, published=True)
    other = sha256(fixture("php_4_3.cnf"))
    forged = stored.entries[0].to_json() | {
        "cnf_sha256": other,
        "cnf_asset": f"{SLUG}--{other[:16]}.cnf.zst",
        "lrat_asset": f"{SLUG}--{other[:16]}.lrat.zst",
    }
    data = json.loads((root / proofs.MANIFEST).read_text())
    data["proofs"] = [forged]
    (root / proofs.MANIFEST).write_text(json.dumps(data))
    expect_errors(proofs.check_manifest(root, manifest.load(root)), "does not pin this CNF hash")
    return text


@dataclass(frozen=True)
class Case:
    name: str
    run: Callable[[Path], str]
    needs_checker: bool


CASES = [
    Case("good fixture passes", good_fixture_passes, True),
    Case("tampered proof (one hint changed)", tampered_proof, True),
    Case("truncated proof", truncated_proof, True),
    Case("proof of a different CNF", proof_of_a_different_cnf, True),
    Case("wrong CNF under the recorded hash", wrong_cnf_under_the_recorded_hash, True),
    Case("false bound, right hash, made-up proof", false_bound_with_made_up_proof, True),
    Case("mismatched parameter: a valid proof under a hash recorded with other parameters",
         valid_proof_under_a_hash_recorded_with_other_parameters, True),
    Case("asset SHA-256 or size differs from the manifest", asset_differs_from_manifest, False),
    Case("record hash with no stored proof while status says ci", hash_without_stored_proof_while_status_says_ci, False),
    Case("ci claimed before the proofs are published", ci_claimed_before_the_proofs_are_published, False),
    Case("missing checker binary", missing_checker, False),
    Case("a checker that accepts everything", checker_that_accepts_everything, False),
    Case("missing asset", missing_asset, False),
    Case("proof for a hash no record pins", proof_for_an_unpinned_hash, False),
]


def skip_reason(case: Case) -> str | None:
    """None when the case can run. A reason when it needs the checker, there is none, and
    CONJECTURE_LAB_NO_CHECKER=1 says so on purpose. Otherwise a missing checker is an error."""
    if not case.needs_checker or real_checker():
        return None
    if os.environ.get(NO_CHECKER_ENV) != "1":
        raise AssertionError(
            f"{case.name!r} needs cake_lpr: set {proofs.CHECKER_ENV} to the binary. To skip "
            f"the cases that need it, set {NO_CHECKER_ENV}=1 (never in CI)"
        )
    if os.environ.get("CI"):
        raise AssertionError(f"{NO_CHECKER_ENV}=1 is set in CI; the checker must be built and these cases must run")
    return f"{NO_CHECKER_ENV}=1: no checker on this machine"


def main() -> int:
    failed = skipped = 0
    for case in CASES:
        try:
            reason = skip_reason(case)
            if reason:
                skipped += 1
                print(f"SKIPPED  {case.name}: {reason}")
                continue
            with tempfile.TemporaryDirectory(prefix="negative-tests-") as tmp:
                detail = case.run(Path(tmp))
            print(f"ok       {case.name}\n           {' '.join(detail.split())[:300]}")
        except AssertionError as exc:
            failed += 1
            print(f"WRONG    {case.name}: {exc}")
    total = len(CASES)
    print(f"{total - failed - skipped} of {total} cases behaved as they must, {failed} did not, {skipped} skipped")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
