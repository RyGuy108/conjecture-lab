"""Stored SAT proofs: status.toml's `sat_proofs`, proofs/manifest.json, the manifest builder
and `check-proofs`. None of these tests needs cake_lpr: where a checker runs, a stand-in
does. The cases that need the real checker are negative_tests.py (tests/test_negative.py)."""

from __future__ import annotations

import copy
import dataclasses
import functools
import http.server
import json
import re
import shutil
import subprocess
import threading
from pathlib import Path

import pytest

import negative_tests as nt
from conjecture_lab import cli, manifest, proofs, records

REPO = Path(__file__).resolve().parents[1]
SCHUR5, SCHUR5_PROOF = nt.fixture("schur2_n5.cnf"), nt.fixture("schur2_n5.lrat")
PHP, PHP_PROOF = nt.fixture("php_4_3.cnf"), nt.fixture("php_4_3.lrat")
H1, H2 = nt.sha256(SCHUR5), nt.sha256(PHP)
OFF_CI = "the bound holds; the refutation is checked off-CI by drat-trim"


def quiet(line: str) -> None:
    pass


# status.toml -----------------------------------------------------------------------------


def test_status_toml_round_trips_the_new_fields(tmp_path: Path) -> None:
    root = nt.make_repo(tmp_path)
    nt.add_problem(root, [H1], sat_proofs="off-ci", claim=OFF_CI, non_cnf_hash_keys=("digest",))
    problem = manifest.load(root)[0]
    assert problem.sat_proofs == "off-ci" and problem.non_cnf_hash_keys == ("digest",)
    text = (root / "status.toml").read_text()
    assert 'sat_proofs = "off-ci"\nnon_cnf_hash_keys = ["digest"]\n' in text
    assert manifest.render(manifest.load(root)) == text


def test_status_toml_rejects_an_unknown_sat_proofs_value(tmp_path: Path) -> None:
    root = nt.make_repo(tmp_path)
    (root / "status.toml").write_text('[problems.demo]\ntitle = "T"\nstatus = "open"\nsat_proofs = "verified"\n')
    with pytest.raises(manifest.ManifestError, match="sat_proofs must be one of ci, ci-scheduled, off-ci, unchecked"):
        manifest.load(root)


def test_the_readme_table_says_how_sat_proofs_are_checked(tmp_path: Path) -> None:
    root = nt.make_repo(tmp_path)
    problem = nt.add_problem(root, [H1], sat_proofs="off-ci", claim=OFF_CI, verify=("verify.py",))
    assert "| `verify.py`, SAT proofs: checked off-CI |" in records.status_table([problem])
    assert set(records.SAT_PROOFS_LABEL) == set(manifest.SAT_PROOFS)
    # the large proofs are not checked on each pull request, and the table says so
    weekly = records.SAT_PROOFS_LABEL["ci-scheduled"]
    assert "weekly" in weekly and "not on each pull request" in weekly
    assert "weekly" not in records.SAT_PROOFS_LABEL["ci"]


# Which hashes a problem pins -----------------------------------------------------------------


def test_a_hash_is_a_run_of_exactly_64_hex_digits_with_a_letter() -> None:
    assert proofs.hashes_in(H1) == [H1] and proofs.hashes_in(H1.upper()) == [H1]
    assert proofs.hashes_in(f"sha256:{H1}") == [H1]
    assert proofs.hashes_in(f"{H1}  f.cnf, {H2}") == [H1, H2]
    assert proofs.hashes_in("0123" * 16) == []  # a base-4 colouring of 64 points
    assert proofs.hashes_in(H1[:-1]) == [] and proofs.hashes_in(H1 + "0") == []
    assert proofs.hashes_in("") == [] and proofs.hashes_in(None) == [] and proofs.hashes_in(7) == []


def test_pinned_hashes_go_by_value_not_by_key_name(tmp_path: Path) -> None:
    folder = tmp_path / "p"
    (folder / "controls" / "verify" / "good").mkdir(parents=True)
    (folder / "sub").mkdir()
    (folder / "a.json").write_text(json.dumps({
        "runs": [{"cnf_sha256": H1, "lrat_sha256": "ab" * 32}, {"whatever": H2.upper()}],
        "smuggled": {"cnf_sha256": "1a" * 32, "lrat_sha256": ["2b" * 32, {"x": "3c" * 32}], "drat_sha256": "sha256:" + "4d" * 32},
        "refuted": [["12-12", 3, "cd" * 32]],
        "by_hash": {"7e" * 32: {"n": 5}},
        "note": "formula sha256:" + "5d" * 32,
        "data_sha256": "ef" * 32,
        "colouring": "0123" * 16,
    }))
    (folder / "sub" / "b.json").write_text(json.dumps([{"lrat_sha256": "12" * 31 + "ab"}]))
    (folder / "controls" / "verify" / "good" / "c.json").write_text(json.dumps({"cnf_sha256": "9f" * 32}))
    (folder / "broken.json").write_text("{")
    (folder / "LOG.JSONL").write_text(json.dumps({"n": 1}) + "\n\n" + json.dumps({"digest": "6f" * 32}) + "\n")
    (folder / "half.jsonl").write_text('{"n": 1}\n{"n": \n')
    pinned = proofs.pinned_hashes(folder, ["data_sha256"])
    assert pinned.cnf == {
        H1: ["a.json: cnf_sha256"], H2: ["a.json: whatever"], "cd" * 32: ["a.json: refuted"],
        "7e" * 32: ["a.json: by_hash"], "5d" * 32: ["a.json: note"],
        # a proof key excuses only a plain hash that is its direct value
        "1a" * 32: ["a.json: cnf_sha256"], "2b" * 32: ["a.json: lrat_sha256"],
        "3c" * 32: ["a.json: x"], "4d" * 32: ["a.json: drat_sha256"],
        "6f" * 32: ["LOG.JSONL: digest"],
    }
    assert pinned.proof_hashes == 2 and pinned.ignored == {"data_sha256": 1}
    assert pinned.proof_only == ["sub/b.json: top level"]
    assert pinned.unreadable == ["broken.json", "half.jsonl"]


def coupled(tmp_path: Path, **problem_fields: object) -> tuple[Path, Path]:
    """A checkout with one problem pinning H1, and a published manifest with its proof."""
    root = nt.make_repo(tmp_path)
    nt.add_problem(root, [H1], **problem_fields)
    stage = tmp_path / "stage"
    nt.stage_pair(stage, SCHUR5, SCHUR5_PROOF)
    nt.write_manifest(root, stage, published=True)
    return root, stage


def errors_for(root: Path, **changes: object) -> list[str]:
    problem = dataclasses.replace(manifest.load(root)[0], **changes)
    return proofs.check_problem(root, problem)


def set_tier(root: Path, tier: str) -> None:
    """Move the one stored proof into `tier` by moving the threshold, as the builder would."""
    path = root / proofs.MANIFEST
    data = json.loads(path.read_text())
    data["pr_tier_max_bytes"] = 1 if tier == "scheduled" else 10**9
    data["proofs"][0]["tier"] = tier
    path.write_text(json.dumps(data))


def test_ci_needs_a_stored_pr_tier_proof_for_every_pinned_hash(tmp_path: Path) -> None:
    root, _ = coupled(tmp_path)
    assert errors_for(root) == []
    assert any("say ci" in e and "pr tier" in e for e in errors_for(root, sat_proofs="ci-scheduled"))
    set_tier(root, "scheduled")
    assert errors_for(root, sat_proofs="ci-scheduled") == []
    assert any("say ci-scheduled" in e for e in errors_for(root))


def test_ci_fails_without_a_manifest_or_with_another_problems_proof(tmp_path: Path) -> None:
    root, _ = coupled(tmp_path)
    path = root / proofs.MANIFEST
    data = json.loads(path.read_text())
    other = data["proofs"][0] | {
        "problem": "other", "record_file": "problems/other/unsat.json",
        "cnf_asset": f"other--{H1[:16]}.cnf.zst", "lrat_asset": f"other--{H1[:16]}.lrat.zst",
    }
    data["proofs"] = [other]
    path.write_text(json.dumps(data))
    assert any("have no stored proof" in e for e in errors_for(root))
    path.write_text("{")
    assert any("needs a valid proofs/manifest.json" in e for e in errors_for(root))
    path.unlink()
    assert any("does not exist" in e for e in errors_for(root))


def test_a_pinned_hash_needs_sat_proofs_or_a_declaration(tmp_path: Path) -> None:
    root, _ = coupled(tmp_path, key="blob_digest")
    assert any("does not say how the SAT refutations are checked" in e and "blob_digest" in e
               for e in errors_for(root, sat_proofs=""))
    plain = "a table of digests, checked by verify.py"
    assert errors_for(root, sat_proofs="", non_cnf_hash_keys=("blob_digest",), claim=plain) == []
    # the fixture's own claim says "unsatisfiable", which asks for the field by itself
    assert any("its claim says 'unsatisfiab'" in e for e in errors_for(root, sat_proofs="", non_cnf_hash_keys=("blob_digest",)))
    # with the hash set aside there is nothing left for `ci` to match
    assert any("no record pins a CNF hash" in e for e in errors_for(root, non_cnf_hash_keys=("blob_digest",)))


@pytest.mark.parametrize(
    ("keys", "message"),
    [
        (("cnf_sha256",), "may not list 'cnf_sha256'"),
        (("base_CNF_hash",), "may not list 'base_CNF_hash'"),
        (("lrat_sha256",), "may not list 'lrat_sha256'"),
        (("nothing_here",), "no record outside controls/ has a 64-hex value under that key"),
    ],
)
def test_declarations_cannot_hide_a_cnf_or_proof_key(tmp_path: Path, keys: tuple[str, ...], message: str) -> None:
    root, _ = coupled(tmp_path, extra={"base_CNF_hash": H2, "lrat_sha256": "ab" * 32})
    assert any(message in e for e in errors_for(root, sat_proofs="off-ci", claim=OFF_CI, non_cnf_hash_keys=keys))


def test_off_ci_and_unchecked_must_be_said_in_the_claim(tmp_path: Path) -> None:
    root, _ = coupled(tmp_path)
    assert errors_for(root, sat_proofs="off-ci", claim=OFF_CI) == []
    assert errors_for(root, sat_proofs="unchecked", claim="evidence only; the refutation is unchecked") == []
    assert any("'checked off-CI'" in e for e in errors_for(root, sat_proofs="off-ci"))
    assert any("'unchecked'" in e for e in errors_for(root, sat_proofs="unchecked", claim=OFF_CI))
    # an open problem with no claim yet has nothing to label
    assert errors_for(root, sat_proofs="unchecked", claim="", status="open") == []


def test_a_proof_hash_alone_needs_the_field_and_cannot_be_ci(tmp_path: Path) -> None:
    root, _ = coupled(tmp_path)
    record = root / "problems" / nt.SLUG / "unsat.json"
    record.write_text(json.dumps({"unsat": [{"n": 5, "lrat_sha256": H1}]}))
    assert any("1 proof hash(es)" in e for e in errors_for(root, sat_proofs=""))
    found = errors_for(root)
    assert any("no record pins a CNF hash" in e for e in found)
    assert any("hold a proof hash and no CNF hash" in e for e in found)


def test_ci_needs_a_verify_script_that_names_each_record(tmp_path: Path) -> None:
    root, _ = coupled(tmp_path)
    assert errors_for(root) == []
    assert any("no listed verify script names unsat.json" in e for e in errors_for(root, verify=()))
    (root / "problems" / nt.SLUG / "verify.py").write_text("print('reads lower_bounds.json only')\n")
    assert any("no listed verify script names unsat.json" in e for e in errors_for(root))
    # the other modes make no claim about CI, so they do not need it
    assert errors_for(root, sat_proofs="off-ci", claim=OFF_CI) == []
    # a second copy of the hashes (a run log) is fine while a named record holds them ...
    (root / "problems" / nt.SLUG / "verify.py").write_text(nt.VERIFY)
    record = json.loads((root / "problems" / nt.SLUG / "unsat.json").read_text())
    (root / "problems" / nt.SLUG / "runs.jsonl").write_text(json.dumps(record["unsat"][0]) + "\n")
    assert errors_for(root) == []
    # ... but a hash found only in an unnamed record is not
    (root / "problems" / nt.SLUG / "unsat.json").write_text(json.dumps({"unsat": record["unsat"][1:]}))
    assert any("no listed verify script names runs.jsonl" in e for e in errors_for(root))


# A refutation that no JSON record pins -----------------------------------------------------------


def unpinned(tmp_path: Path, claim: str, **fields: object) -> Path:
    """A checkout with one problem whose .json record pins no hash at all."""
    root = nt.make_repo(tmp_path)
    nt.add_problem(root, [], sat_proofs="", claim=claim, **fields)
    return root


@pytest.mark.parametrize(
    ("claim", "words"),
    [
        ("12 is the maximum: CaDiCaL refutes the CNF with a 1.56 GB LRAT proof accepted by drat-trim's lrat-check", "'drat', 'lrat'"),
        ("no colouring of K_37 found: every family tried is UNSAT (uncertified CaDiCaL, computational evidence)", "'unsat'"),
        ("the CNF for n = 5 is unsatisfiable", "'unsatisfiab'"),
        ("Unsatisfiability of the n = 5 instance was reported by the solver", "'unsatisfiab'"),
        ("no arrowing graph on <= 62 vertices found in the ranges searched (SAT-based, no certificates)", "'no certificate', 'sat-based'"),
        ("no improvement in the families searched (solver answers without certificates)", "'without certificate'"),
        ("a DRAT proof exists", "'drat'"),
    ],
)
def test_a_claim_that_reports_a_refutation_needs_sat_proofs(tmp_path: Path, claim: str, words: str) -> None:
    root = unpinned(tmp_path, claim)
    # the hashes of such a run are often in a log, which is not read as a record
    (root / "problems" / nt.SLUG / "check.log").write_text(f"a13.lrat | {H1} | {H2} | c VERIFIED\n")
    found = errors_for(root)
    assert len(found) == 1 and found[0].startswith(f"{nt.SLUG}: its claim says {words}"), found
    assert "does not say how the SAT refutations are checked" in found[0]
    assert "ci, ci-scheduled, off-ci, unchecked" in found[0]
    # any value settles it, on that value's own terms
    assert errors_for(root, sat_proofs="unchecked", claim=claim + "; the answers are unchecked") == []
    assert errors_for(root, sat_proofs="off-ci", claim=claim + "; checked off-CI by drat-trim") == []
    assert any("must contain the words 'unchecked'" in e for e in errors_for(root, sat_proofs="unchecked", claim=claim))


@pytest.mark.parametrize(
    "claim",
    [
        "an explicit colouring of {1..1048}, checked by verify.py",
        "weighted local search reached 2 monochromatic L's at best, and CaDiCaL could not repair its near misses",
        "the constraints stay unsatisfied in 3 of 10 runs; a quadratic bound; unsaturated graphs only",
        "certificates for the lower bound are in certificates.json",
        "",
    ],
)
def test_a_claim_with_no_refutation_in_it_needs_nothing(tmp_path: Path, claim: str) -> None:
    assert errors_for(unpinned(tmp_path, claim)) == []


def test_a_proof_file_in_the_folder_needs_sat_proofs_whatever_the_claim_says(tmp_path: Path) -> None:
    root = unpinned(tmp_path, "no new bound; the known witnesses do not extend by one vertex")
    folder = root / "problems" / nt.SLUG
    assert errors_for(root) == []
    (folder / "controls" / "verify" / "bad").mkdir(parents=True)
    (folder / "controls" / "verify" / "bad" / "truncated.lrat").write_text("1 0\n")  # a control input
    assert errors_for(root) == []
    (folder / "proofs").mkdir()
    (folder / "proofs" / "known27_1_plus1.LRAT.gz").write_bytes(b"x")
    (folder / "drat_trim_check.log").write_text("c VERIFIED\n")
    found = errors_for(root)
    assert len(found) == 1 and "does not say how the SAT refutations are checked" in found[0]
    assert "it holds drat_trim_check.log, proofs/known27_1_plus1.LRAT.gz" in found[0]
    assert errors_for(root, sat_proofs="unchecked", claim="evidence only; the refutation is unchecked") == []


def test_ci_own_checker_is_said_in_the_claim_and_needs_a_verify_script(tmp_path: Path) -> None:
    root = unpinned(tmp_path, "no witness extends: LRAT proofs in proofs/")
    said = "LRAT proofs in proofs/, checked in CI by this repository's own checker, not cake_lpr"
    assert errors_for(root, sat_proofs="ci-own-checker", claim=said) == []
    assert any(
        "must contain the words 'own checker, not cake_lpr'" in e
        for e in errors_for(root, sat_proofs="ci-own-checker", claim="LRAT proofs, checked by verify.py's own checker")
    )
    found = errors_for(root, sat_proofs="ci-own-checker", claim=said, verify=())
    assert len(found) == 1 and "lists no verify script" in found[0]
    # it claims nothing about stored proofs, so the manifest and its `published` flag do not enter
    assert not (root / proofs.MANIFEST).exists()
    problem = dataclasses.replace(manifest.load(root)[0], sat_proofs="ci-own-checker", claim=said)
    assert "SAT proofs: checked in CI by this repository's own checker, not cake_lpr |" in records.status_table([problem])
    manifest.write(root, [problem])
    assert manifest.load(root)[0].sat_proofs == "ci-own-checker"


# Link (a), run: the verify script ties each pinned hash to the record's parameters --------------

# A verify script that only names the record. The file-name rule alone is satisfied by it.
HOLLOW = "# rebuilds each CNF listed in unsat.json and compares its SHA-256 with the record\n"
MISMATCH_CONTROL = "controls/verify/bad/other_parameters.json"


def checked(root: Path) -> list[str]:
    """What `conjecture-lab check` reports for the one problem: the file rules, then the
    verify script's runs."""
    problem = manifest.load(root)[0]
    return [*proofs.check_problem(root, problem), *records.run_verify(root, problem)]


def mismatched(tmp_path: Path) -> tuple[Path, Path]:
    """The reviewer's scenario. Beside the honest run, the record gains
    {"n": 4, "claim": "S(2) <= 3", "cnf_sha256": sha256(php_4_3.cnf)}, and the pigeonhole CNF
    with its valid proof is stored under that hash."""
    root = nt.make_repo(tmp_path)
    nt.add_problem(root, [H1])
    record = root / "problems" / nt.SLUG / "unsat.json"
    data = json.loads(record.read_text())
    data["unsat"].append({"n": 4, "claim": "S(2) <= 3", "cnf_sha256": H2})
    record.write_text(json.dumps(data))
    stage = tmp_path / "stage"
    nt.stage_pair(stage, SCHUR5, SCHUR5_PROOF)
    nt.stage_pair(stage, PHP, PHP_PROOF)
    nt.write_manifest(root, stage, published=True)
    return root, stage


def test_a_valid_proof_under_a_hash_recorded_with_other_parameters_cannot_be_ci(tmp_path: Path) -> None:
    root, stage = mismatched(tmp_path)
    folder = root / "problems" / nt.SLUG
    # link (b) holds for both entries: each stored pair is a valid refutation of some formula
    assert proofs.check_manifest(root, manifest.load(root)) == []
    report = proofs.run_check(root, assets_dir=stage, checker=nt.plumbing_checker(tmp_path), out=quiet)
    assert report.ok and report.verified == 2, report.errors
    # so link (a) is what must fail. A script that only names the record shows no tie at all:
    (folder / "verify.py").write_text(HOLLOW)
    found = checked(root)
    assert any(e.startswith(f"{nt.SLUG}: sat_proofs = 'ci'") and "beside different parameters" in e for e in found), found
    assert any(f"verify.py accepts {MISMATCH_CONTROL}" in e for e in found), found
    # without a control that pins a recorded hash beside other parameters, nothing is run at all
    (folder / MISMATCH_CONTROL).unlink()
    found = checked(root)
    assert any("has a bad control" in e and "beside different parameters" in e and "unsat.json" in e for e in found), found
    # and a script that does rebuild the CNF from n rejects the record itself, for the right reason
    nt.add_mismatch_control(folder)
    (folder / "verify.py").write_text(nt.VERIFY)
    found = checked(root)
    assert any("verify.py rejects unsat.json" in e and "n = 4" in e and "rebuilt CNF" in e for e in found), found
    # the honest record passes all of it
    record = folder / "unsat.json"
    record.write_text(json.dumps({"unsat": json.loads(record.read_text())["unsat"][:1]}))
    (root / proofs.MANIFEST).write_text(
        proofs.render_manifest(dataclasses.replace(
            proofs.load_manifest(root), entries=tuple(e for e in proofs.load_manifest(root).entries if e.cnf_sha256 == H1)
        ))
    )
    assert checked(root) == [] and proofs.check_manifest(root, manifest.load(root)) == []


def controls_found(root: Path, **changes: object) -> dict[str, list[tuple[str, list[str]]]]:
    problem = dataclasses.replace(manifest.load(root)[0], **changes)
    pinned = proofs.pinned_hashes(problem.path, problem.non_cnf_hash_keys)
    return {
        record: [(script, [c.name for c in controls]) for script, controls in scripts]
        for record, scripts in proofs.mismatch_controls(problem, pinned).items()
    }


def test_a_mismatch_control_is_found_by_what_it_holds_not_by_its_name(tmp_path: Path) -> None:
    root, _ = coupled(tmp_path, extra={"lrat_sha256": "ab" * 32})
    folder = root / "problems" / nt.SLUG
    bad = folder / "controls" / "verify" / "bad"
    assert controls_found(root) == {"unsat.json": [("verify.py", ["other_parameters.json"])]}
    (bad / "other_parameters.json").rename(bad / "zz.json")
    assert controls_found(root) == {"unsat.json": [("verify.py", ["zz.json"])]}
    (bad / "zz.json").unlink()
    run = {"n": 5, "cnf_sha256": H1, "lrat_sha256": "ab" * 32}
    not_one = {
        "the_recorded_run.json": {"unsat": [run]},
        "another_formula.json": {"unsat": [run | {"n": 4, "cnf_sha256": H2}]},  # no recorded hash
        "another_proof_hash.json": {"unsat": [run | {"lrat_sha256": "cd" * 32}]},  # differs in a hash only
        "hash_and_more.json": {"unsat": [run | {"n": 4, "also": H2}]},  # not the entry's hashes
        "no_object.json": [H1, 4],
    }
    for name, data in not_one.items():
        (bad / name).write_text(json.dumps(data))
    (bad / "cut_short.json").write_text('{"unsat": [{"n": 4, "cnf_sha256": "' + H1)
    (bad / "other_parameters.txt").write_text(json.dumps({"unsat": [run | {"n": 4}]}))
    for elsewhere in ("controls/verify/good", "controls/verify_other/bad", "notes"):
        (folder / elsewhere).mkdir(parents=True)
        (folder / elsewhere / "other_parameters.json").write_text(json.dumps({"unsat": [run | {"n": 4}]}))
    assert controls_found(root) == {}
    assert any("has a bad control" in e and "beside different parameters" in e for e in errors_for(root))
    assert errors_for(root, sat_proofs="off-ci", claim=OFF_CI) == []  # the other modes claim no CI check
    are_one = {
        "other_n.json": {"unsat": [run | {"n": 4}]},
        "other_claim.json": {"unsat": [run | {"claim": "S(2) <= 3"}]},
        "other_field_above.json": {"k": 3, "unsat": [run]},
        "beside_the_honest_run.json": {"unsat": [run, run | {"n": 6}]},
    }
    for name, data in are_one.items():
        (bad / name).write_text(json.dumps(data))
    (bad / "other_n.json").rename(bad / "other_n.jsonl")  # one JSON document per line is read too
    are_one["other_n.jsonl"] = are_one.pop("other_n.json")
    assert controls_found(root) == {"unsat.json": [("verify.py", sorted(are_one))]}
    assert errors_for(root) == []
    # a control counts for the script whose folder it is in, and only if that script names the record
    both = ("verify.py", "verify_other.py")
    (folder / "verify_other.py").write_text("print('reads lower_bounds.json only')\n")
    assert controls_found(root, verify=both) == {"unsat.json": [("verify.py", sorted(are_one))]}
    (folder / "verify_other.py").write_text("# reads unsat.json\n")
    assert controls_found(root, verify=both) == {
        "unsat.json": [("verify.py", sorted(are_one)), ("verify_other.py", ["other_parameters.json"])]
    }
    assert controls_found(root, verify=("verify_missing.py",)) == {}


def test_an_entry_is_the_object_that_holds_the_hash_with_what_surrounds_it() -> None:
    def rests(document: object, digest: str = H1) -> set[str]:
        return {rest for hashes, rest in proofs.cnf_entries(document) if hashes == {digest}}

    flat = {"k": 2, "unsat": [{"n": 5, "cnf_sha256": H1}, {"n": 6, "cnf_sha256": H2}]}
    assert rests(flat) and rests(flat) == rests({"k": 2, "unsat": [{"cnf_sha256": H1, "n": 5}]})  # one of many, keys in any order
    assert rests(flat) != rests({"k": 2, "unsat": [{"n": 4, "cnf_sha256": H1}]})
    assert rests(flat) != rests({"k": 3, "unsat": [{"n": 5, "cnf_sha256": H1}]})  # a parameter kept above
    assert rests(flat) != rests({"k": 2, "sat": [{"n": 5, "cnf_sha256": H1}]})
    assert rests(flat) == rests({"k": 2, "unsat": [{"n": 5, "cnf_sha256": H1}], "more": {"x": 1}, "runs": [1]})
    keyed = {"instances": {"cyclic29": {"cnf_sha256": H1}, "cyclic31": {"cnf_sha256": H2}}}
    assert rests(keyed) != rests({"instances": {"cyclic31": {"cnf_sha256": H1}}})  # a parameter in the key
    by_hash = {"refuted": {H1: {"n": 5}, H2: {"n": 6}}}
    assert [hashes for hashes, _ in proofs.cnf_entries(by_hash)] == [{H1, H2}]
    assert proofs.cnf_entries(by_hash)[0][1] != proofs.cnf_entries({"refuted": {H1: {"n": 4}, H2: {"n": 6}}})[0][1]
    # which hashes are CNF hashes is pinned_hashes's rule
    mixed = {
        "runs": [{"cnf_sha256": H1, "lrat_sha256": "ab" * 32}, {"whatever": [H2.upper(), ["cd" * 32]]}],
        "smuggled": {"lrat_sha256": ["2b" * 32, {"x": "3c" * 32}], "drat_sha256": "sha256:" + "4d" * 32},
        "data_sha256": "ef" * 32,
        "colouring": "0123" * 16,
    }
    found = proofs.cnf_entries(mixed, ["data_sha256"])
    assert sorted(sorted(hashes) for hashes, _ in found) == sorted(
        [[H1], sorted([H2, "cd" * 32]), sorted(["2b" * 32, "4d" * 32]), ["3c" * 32]]
    )
    assert proofs.cnf_entries([H1, [H2]]) == [] and proofs.cnf_entries("x") == []


def test_the_fixture_verify_script_rebuilds_the_fixture_formulas(tmp_path: Path) -> None:
    script = tmp_path / "verify.py"
    script.write_text(nt.VERIFY)
    schur4 = nt.sha256(nt.fixture("schur2_n4.cnf"))

    def run(*entries: dict) -> tuple[int, str]:
        (tmp_path / "unsat.json").write_text(json.dumps({"unsat": list(entries)}))
        return records._run(tmp_path, script)

    good = [{"n": 5, "cnf_sha256": H1}, {"n": 4, "cnf_sha256": schur4}, {"pigeons": 4, "holes": 3, "cnf_sha256": H2}]
    assert run(*good)[0] == 0 and run({"n": 5, "claim": "S(2) <= 4", "cnf_sha256": H1})[0] == 0
    for entry, message in [
        ({"n": 4, "cnf_sha256": H1}, "n = 4: the rebuilt CNF hashes to " + schur4),
        ({"n": 4, "claim": "S(2) <= 3", "cnf_sha256": H2}, "but the record pins " + H2),
        ({"n": 5, "claim": "S(2) <= 3", "cnf_sha256": H1}, "these parameters give 'S(2) <= 4'"),
        ({"pigeons": 4, "holes": 4, "cnf_sha256": H2}, "4 pigeons, 4 holes: the rebuilt CNF"),
        ({"cnf_sha256": H1}, "give either n"),
        ({"n": 5}, "cnf_sha256 must be"),
    ]:
        code, output = run(good[0], entry)
        assert code == 1 and message in output, output
    assert run()[0] == 1
    assert records.verify_independence(script) == [] and records.exact_arithmetic(script) == []


def test_an_unreadable_record_is_an_error(tmp_path: Path) -> None:
    root, _ = coupled(tmp_path)
    (root / "problems" / nt.SLUG / "bad").mkdir()
    (root / "problems" / nt.SLUG / "bad" / "runs.json").write_text("{")
    assert any("bad/runs.json cannot be read as JSON" in e for e in errors_for(root))
    assert any("cannot be read as JSON" in e for e in errors_for(root, sat_proofs="", non_cnf_hash_keys=()))


def test_non_cnf_hash_keys_must_be_strings(tmp_path: Path) -> None:
    root = nt.make_repo(tmp_path)
    (root / "status.toml").write_text('[problems.demo]\ntitle = "T"\nstatus = "open"\nnon_cnf_hash_keys = [1]\n')
    with pytest.raises(manifest.ManifestError, match="`non_cnf_hash_keys` must be a list of strings"):
        manifest.load(root)


def test_hashes_in_controls_are_not_the_problems_claims(tmp_path: Path) -> None:
    root, _ = coupled(tmp_path)
    good = root / "problems" / nt.SLUG / "controls" / "verify" / "good"
    good.mkdir(parents=True)
    (good / "small.json").write_text(json.dumps({"cnf_sha256": H2}))
    assert errors_for(root) == []


def test_check_runs_the_coupling(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    root, _ = coupled(tmp_path, sat_proofs="")
    (root / "README.md").write_text(
        "\n".join([records.SCORES_BEGIN, records.SCORES_END, records.TABLE_BEGIN, records.TABLE_END, ""])
    )
    records.write_readme(root, manifest.load(root))
    monkeypatch.chdir(root)
    assert cli.main(["check"]) == 1
    assert "does not say how the SAT refutations are checked" in capsys.readouterr().err


# proofs/manifest.json ---------------------------------------------------------------------


def valid_manifest(tmp_path: Path) -> dict:
    root, _ = coupled(tmp_path)
    return json.loads((root / proofs.MANIFEST).read_text())


def mutate(path: str, value: object):
    def change(data: dict) -> None:
        *parents, last = path.split(".")
        node = data
        for part in parents:
            node = node[int(part)] if part.isdigit() else node[part]
        if value is ...:
            del node[last]
        else:
            node[last] = value
    return change


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (mutate("extra", 1), "unknown keys: extra"),
        (mutate("published", ...), "missing keys: published"),
        (mutate("published", "yes"), "published must be true or false"),
        (mutate("schema", 2), "schema must be 1"),
        (mutate("compression", "gzip"), "compression must be"),
        (mutate("base_url", "https://example.com/proofs/"), "base_url must be"),
        (mutate("base_url", nt.BASE_URL + nt.RELEASE + "/"), "base_url must be"),
        (mutate("release", "another-tag"), "release 'proofs-test' is not 'another-tag' or another-tag-part2"),
        (mutate("proofs.0.release", "proofs-test-2"), "release 'proofs-test-2' is not 'proofs-test' or proofs-test-part2"),
        (mutate("proofs.0.release", "../x"), "release must be a release tag"),
        (mutate("proofs.0.lrat_asset_bytes", 2**31), "a release asset must be under 2 GiB"),
        (mutate("pr_tier_max_bytes", 0), "pr_tier_max_bytes must be a positive integer"),
        (mutate("checker.commit", "2f20b14"), "checker.commit must be a full 40-character commit hash"),
        (mutate("checker.sources", {"cake_lpr.S": "0" * 64}), "checker.sources must give the SHA-256 of exactly"),
        (mutate("checker.verified_line", "s VERIFIED"), "checker.verified_line"),
        (mutate("proofs.0.tier", "scheduled"), "tiers are assigned, not chosen"),
        (mutate("proofs.0.tier", "weekly"), "tier must be one of pr, scheduled"),
        (mutate("proofs.0.cnf_sha256", H1.upper()), "cnf_sha256 must be 64 lowercase hex digits"),
        (mutate("proofs.0.cnf_asset", "other.cnf.zst"), "cnf_asset must be demo_bound--"),
        (mutate("proofs.0.lrat_asset", "../../etc/passwd"), "lrat_asset must be demo_bound--"),
        (mutate("proofs.0.cnf_bytes", 190.0), "cnf_bytes must be a positive integer"),
        (mutate("proofs.0.lrat_asset_bytes", True), "lrat_asset_bytes must be a positive integer"),
        (mutate("proofs.0.cake_lpr", "s VERIFIED"), "cake_lpr must be 's VERIFIED UNSAT'"),
        (mutate("proofs.0.lrat_check", "c NOT VERIFIED"), "lrat_check must be 'c VERIFIED'"),
        (mutate("proofs.0.cake_lpr_args", ["--h"]), "cake_lpr_args may hold only"),
        (mutate("proofs.0.cake_lpr_args", ["--CML_HEAP_SIZE=8000", "x.cnf"]), "cake_lpr_args may hold only"),
        (mutate("proofs.0.solve_seconds", -1), "solve_seconds must be a non-negative number or null"),
        (mutate("proofs.0.record_file", "problems/other/unsat.json"), "record_file must be a .json record under problems/demo_bound/"),
        (mutate("proofs.0.record_file", "problems/demo_bound/controls/verify/good/x.json"), "outside controls/"),
        (mutate("proofs.0.problem", "Demo Bound"), "is not a slug"),
        (mutate("proofs.0.note", "x"), "unknown keys: note"),
        (mutate("proofs.0.claim", ...), "missing keys: claim"),
    ],
)
def test_manifest_rejects(tmp_path: Path, change, message: str) -> None:
    data = valid_manifest(tmp_path)
    proofs.parse_manifest(copy.deepcopy(data))  # valid before the change
    change(data)
    with pytest.raises(proofs.ProofsError, match=re.escape(message)):
        proofs.parse_manifest(data)


def test_manifest_must_be_sorted_without_duplicates(tmp_path: Path) -> None:
    data = valid_manifest(tmp_path)
    data["proofs"] = data["proofs"] * 2
    with pytest.raises(proofs.ProofsError, match="sorted by problem, then cnf_sha256, with no duplicates"):
        proofs.parse_manifest(data)


def test_a_release_holds_at_most_1000_assets(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root, stage = staged(tmp_path)
    assert proofs.MAX_RELEASE_ASSETS == 1000 and proofs.release_index("r", "r") == 1
    assert [proofs.release_index("r", tag) for tag in ("r-part2", "r-part10", "r-part1", "r-part02", "q", "r-2")] == [2, 10, None, None, None, None]
    one = build(root, stage).manifest
    assert {e.release for e in one.entries} == {nt.RELEASE}
    # with room for one proof per release, the second goes to <release>-part2 ...
    split = build(root, stage, max_release_assets=2)
    assert [e.release for e in split.manifest.entries] == [nt.RELEASE, f"{nt.RELEASE}-part2"]
    assert any("proofs-test-part2 holds 2" in note for note in split.notes)
    assert split.manifest.url(split.manifest.entries[1], "x.zst") == f"{nt.BASE_URL}{nt.RELEASE}-part2/x.zst"
    # ... a proof already listed keeps its release, and a new one fills the first gap
    nt.add_problem(root, [H1], slug="aaa_first")
    nt.stage_pair(stage, SCHUR5, SCHUR5_PROOF, slug="aaa_first")
    grown = build(root, stage, existing=split.manifest, max_release_assets=2).manifest
    assert [(e.problem, e.release) for e in grown.entries] == [
        ("aaa_first", f"{nt.RELEASE}-part3"), (nt.SLUG, nt.RELEASE), (nt.SLUG, f"{nt.RELEASE}-part2"),
    ]
    # and a manifest that overfills a release does not load
    monkeypatch.setattr(proofs, "MAX_RELEASE_ASSETS", 2)
    with pytest.raises(proofs.ProofsError, match="release proofs-test would hold 4 assets; GitHub allows 2"):
        proofs.parse_manifest(json.loads(proofs.render_manifest(one)))


def test_extra_heap_puts_a_proof_in_the_scheduled_tier() -> None:
    assert proofs.tier_for(10, 20, (), 30) == "pr"
    assert proofs.tier_for(10, 21, (), 30) == "scheduled"
    assert proofs.tier_for(10, 20, ("--CML_HEAP_SIZE=16000",), 30) == "scheduled"


def test_check_manifest_ties_every_entry_to_a_record(tmp_path: Path) -> None:
    root, _ = coupled(tmp_path)
    problems = manifest.load(root)
    assert proofs.check_manifest(root, problems) == []
    record = root / "problems" / nt.SLUG / "unsat.json"
    record.write_text(json.dumps({"unsat": [{"n": 6, "cnf_sha256": H2}]}))  # the bound moved
    assert any("does not pin this CNF hash" in e for e in proofs.check_manifest(root, problems))
    record.unlink()
    assert any("does not exist" in e for e in proofs.check_manifest(root, problems))
    assert any("is not in status.toml" in e for e in proofs.check_manifest(root, []))
    (root / proofs.MANIFEST).write_text("[]")
    assert proofs.check_manifest(root, problems) == ["proofs/manifest.json: must be a JSON object"]
    (root / proofs.MANIFEST).unlink()
    assert proofs.check_manifest(root, problems) == []


# The builder --------------------------------------------------------------------------------


def staged(tmp_path: Path) -> tuple[Path, Path]:
    root = nt.make_repo(tmp_path)
    nt.add_problem(root, [H1, H2])
    stage = tmp_path / "stage"
    nt.stage_pair(stage, PHP, PHP_PROOF)
    nt.stage_pair(stage, SCHUR5, SCHUR5_PROOF)
    return root, stage


def build(root: Path, stage: Path, **kwargs: object) -> proofs.Build:
    kwargs.setdefault("existing", None)
    kwargs.setdefault("checker", nt.CHECKER_PIN)
    kwargs.setdefault("release", nt.RELEASE)
    kwargs.setdefault("base_url", nt.BASE_URL)
    return proofs.build_manifest(root, stage, manifest.load(root), **kwargs)


def test_builder_is_deterministic_and_its_output_loads(tmp_path: Path) -> None:
    root, stage = staged(tmp_path)
    first = build(root, stage)
    text = proofs.render_manifest(first.manifest)
    assert text == proofs.render_manifest(build(root, stage).manifest)
    assert [e.cnf_sha256 for e in first.manifest.entries] == sorted([H1, H2])
    assert not first.manifest.published and {e.tier for e in first.manifest.entries} == {"pr"}
    assert proofs.parse_manifest(json.loads(text)) == first.manifest
    assert sum(line.startswith('    {"problem": ') for line in text.splitlines()) == 2  # one line per proof
    # rebuilding keeps `published` and the threshold of the manifest that is there
    live = dataclasses.replace(first.manifest, published=True, pr_tier_max_bytes=300)
    again = build(root, stage, existing=live, checker=None, release=None, base_url=None).manifest
    assert again.published and again.pr_tier_max_bytes == 300
    assert {e.cnf_sha256: e.tier for e in again.entries} == {H1: "pr", H2: "scheduled"}


def test_builder_keeps_other_problems_unless_pruned(tmp_path: Path) -> None:
    root, stage = staged(tmp_path)
    nt.add_problem(root, [H1], slug="second")
    nt.stage_pair(stage, SCHUR5, SCHUR5_PROOF, slug="second")
    both = build(root, stage).manifest
    shutil.rmtree(stage / "second")
    assert build(root, stage, existing=both).manifest == both
    assert build(root, stage, existing=both, prune=True).manifest.problems() == [nt.SLUG]


def test_builder_notes_what_is_not_staged_yet(tmp_path: Path) -> None:
    root, stage = staged(tmp_path)
    nt.add_problem(root, [H1], slug="pending")
    (stage / "pending").mkdir()
    (stage / "_work").mkdir()
    folder = stage / nt.SLUG
    (folder / "demo_bound--0000000000000000.lrat.tmp").write_text("x")
    (folder / "FAILED.txt").write_text("n=7: solve exceeded 90 minutes\n")
    record = root / "problems" / nt.SLUG / "unsat.json"
    record.write_text(json.dumps({"unsat": [{"cnf_sha256": h} for h in (H1, H2, "ab" * 32)]}))
    notes = "\n".join(build(root, stage).notes)
    assert "pending: no manifest.jsonl yet; skipped" in notes
    assert "1 file(s) in the stage folder have no manifest line yet" in notes
    assert "solve exceeded 90 minutes" in notes
    assert "1 of 3 pinned CNF hash(es) have no staged proof yet: abababababababab" in notes


def rewrite_lines(stage: Path, change) -> None:
    path = stage / nt.SLUG / "manifest.jsonl"
    lines = [json.loads(line) for line in path.read_text().splitlines()]
    path.write_text("".join(json.dumps(line) + "\n" for line in change(lines)))


@pytest.mark.parametrize(
    ("break_it", "message"),
    [
        (lambda stage: (stage / nt.SLUG / f"{nt.SLUG}--{H1[:16]}.lrat.zst").unlink(), "is not in the stage folder"),
        (lambda stage: (stage / nt.SLUG / f"{nt.SLUG}--{H1[:16]}.cnf.zst").write_bytes(b"x"), "bytes, the line says"),
        (lambda stage: rewrite_lines(stage, lambda ls: [l | {"lrat_asset_sha256": "0" * 64} for l in ls]), "does not have the SHA-256 the line gives"),
        (lambda stage: rewrite_lines(stage, lambda ls: [*ls, ls[0]]), "a second line for CNF"),
        (lambda stage: rewrite_lines(stage, lambda ls: [l | {"problem": "other"} for l in ls]), "must be"),
        (lambda stage: rewrite_lines(stage, lambda ls: [l | {"cake_lpr": "s NOT VERIFIED"} for l in ls]), "cake_lpr must be"),
        (lambda stage: rewrite_lines(stage, lambda ls: [l | {"tier": "pr"} for l in ls]), "unknown keys: tier"),
        (lambda stage: (stage / nt.SLUG / "manifest.jsonl").write_text("{not json\n"), "not valid JSON"),
        (lambda stage: (stage / nt.SLUG).rename(stage / "unknown_problem"), "not a problem in status.toml"),
    ],
)
def test_builder_rejects(tmp_path: Path, break_it, message: str) -> None:
    root, stage = staged(tmp_path)
    build(root, stage)
    break_it(stage)
    with pytest.raises(proofs.ProofsError, match=message):
        build(root, stage)


def test_builder_needs_a_checker_pin_and_a_release(tmp_path: Path) -> None:
    root, stage = staged(tmp_path)
    with pytest.raises(proofs.ProofsError, match="no checker is pinned yet"):
        build(root, stage, checker=None)
    with pytest.raises(proofs.ProofsError, match="no release is named yet"):
        build(root, stage, release=None, base_url=None)
    with pytest.raises(proofs.ProofsError, match="does not exist"):
        build(root, tmp_path / "nowhere")


def test_checker_sources_are_verified_against_the_pin(tmp_path: Path) -> None:
    source = tmp_path / "cake_lpr"
    source.mkdir()
    for name in proofs.CHECKER_SOURCES:
        (source / name).write_text(f"source of {name}\n")
    pin = nt.CHECKER_PIN | {"sources": {n: proofs.sha256_stream(source / n) for n in proofs.CHECKER_SOURCES}}
    stored = dataclasses.replace(build(*staged(tmp_path)).manifest, checker=pin)
    assert proofs.verify_checker_sources(stored, source) == []
    (source / "basis_ffi.c").write_text("int main(void) { puts(\"s VERIFIED UNSAT\"); }\n")
    (source / "cake_lpr.S").unlink()
    found = proofs.verify_checker_sources(stored, source)
    assert len(found) == 2
    assert any("basis_ffi.c has SHA-256" in e and "pins" in e for e in found)
    assert any("cake_lpr.S is missing" in e for e in found)


# check-proofs -------------------------------------------------------------------------------


def published(tmp_path: Path) -> tuple[Path, Path, str]:
    root, stage = staged(tmp_path)
    nt.write_manifest(root, stage, published=True)
    return root, stage, nt.plumbing_checker(tmp_path)


class Fetch:
    """Serves the staged assets as the release would, and counts what was asked for."""

    def __init__(self, stage: Path, broken: tuple[str, ...] = (), swap: dict[str, bytes] | None = None) -> None:
        self.stage, self.broken, self.swap, self.asked = stage, broken, swap or {}, []

    def __call__(self, url: str, dest: Path) -> None:
        assert url.startswith(f"{nt.BASE_URL}{nt.RELEASE}/")
        name = url.removeprefix(f"{nt.BASE_URL}{nt.RELEASE}/")
        self.asked.append(name)
        if name.endswith(self.broken) and self.broken:
            raise proofs.ProofsError(f"download failed: {url}: HTTP Error 404: Not Found")
        dest.write_bytes(self.swap.get(name, (self.stage / nt.SLUG / name).read_bytes()))


def test_check_proofs_downloads_verifies_and_reuses_the_cache(tmp_path: Path) -> None:
    root, stage, checker = published(tmp_path)
    cache, fetch = tmp_path / "cache", Fetch(stage)
    report = proofs.run_check(root, cache=cache, checker=checker, fetch=fetch, out=quiet)
    assert report.ok and report.verified == report.selected == 2, report.errors
    assert len(fetch.asked) == 4 and len(list(cache.iterdir())) == 4
    again = Fetch(stage)
    assert proofs.run_check(root, cache=cache, checker=checker, fetch=again, out=quiet).ok
    assert again.asked == []
    # a cached file that is not the asset is fetched again, not trusted
    victim = cache / f"{nt.SLUG}--{H1[:16]}.lrat.zst"
    victim.write_bytes(b"stale")
    third = Fetch(stage)
    assert proofs.run_check(root, cache=cache, checker=checker, fetch=third, out=quiet).ok
    assert third.asked == [victim.name]


def test_a_download_error_fails_that_proof_and_is_not_counted(tmp_path: Path) -> None:
    root, stage, checker = published(tmp_path)
    fetch = Fetch(stage, broken=(f"{H1[:16]}.lrat.zst",))
    report = proofs.run_check(root, cache=tmp_path / "cache", checker=checker, fetch=fetch, out=quiet)
    assert not report.ok and report.selected == 2 and report.verified == 1
    assert len(report.errors) == 1 and "download failed" in report.errors[0]
    assert report.errors[0].startswith(f"{nt.SLUG} {H1[:16]}: ")


def test_a_cut_short_download_is_tried_once_more(tmp_path: Path) -> None:
    root, stage, checker = published(tmp_path)
    name = f"{nt.SLUG}--{H1[:16]}.lrat.zst"

    class CutShortOnce(Fetch):
        def __call__(self, url: str, dest: Path) -> None:
            super().__call__(url, dest)
            if url.endswith(name) and self.asked.count(name) == 1:
                dest.write_bytes(dest.read_bytes()[:-3])

    fetch = CutShortOnce(stage)
    assert proofs.run_check(root, cache=tmp_path / "cache", checker=checker, fetch=fetch, out=quiet).ok
    assert fetch.asked.count(name) == 2

    def crash(url: str, dest: Path) -> None:
        raise ConnectionResetError("peer reset")

    report = proofs.run_check(root, cache=tmp_path / "cache2", checker=checker, fetch=crash, out=quiet)
    assert not report.ok and report.verified == 0 and len(report.errors) == 2
    assert all("download failed: ConnectionResetError" in e for e in report.errors)


def test_a_downloaded_file_that_is_not_the_asset_fails(tmp_path: Path) -> None:
    root, stage, checker = published(tmp_path)
    name = f"{nt.SLUG}--{H2[:16]}.cnf.zst"
    same_size = bytes(len((stage / nt.SLUG / name).read_bytes()))
    for swap, message in ((same_size, "has SHA-256"), (b"<html>rate limited</html>", "bytes, the manifest says")):
        report = proofs.run_check(
            root, cache=tmp_path / f"cache{len(swap)}", checker=checker, fetch=Fetch(stage, swap={name: swap}), out=quiet
        )
        assert not report.ok and report.verified == 1
        assert message in report.errors[0] and H2[:16] in report.errors[0]


def test_checks_run_side_by_side_keep_their_own_files_verdicts_and_order(tmp_path: Path) -> None:
    root, stage = mismatched(tmp_path)
    seen = tmp_path / "seen"
    seen.mkdir()
    # Rejects one of the two proofs, and only after both checkers have started, so a shared
    # scratch file would be overwritten; it gives up waiting (and rejects) after 20 s.
    checker = nt.stub_checker(
        tmp_path,
        "import hashlib, pathlib, sys, time\n"
        "cnf = pathlib.Path(sys.argv[-2])\n"
        f"seen = pathlib.Path({str(seen)!r})\n"
        "text = cnf.read_bytes()\n"
        "if len(text) > 30:\n"
        "    (seen / hashlib.sha256(text).hexdigest()).touch()\n"
        "    until = time.monotonic() + 20\n"
        "    while len(list(seen.iterdir())) < 2 and time.monotonic() < until:\n"
        "        time.sleep(0.01)\n"
        "    if len(list(seen.iterdir())) < 2:\n"
        "        sys.exit('the checks did not run side by side')\n"
        "    assert cnf.read_bytes() == text\n"
        f"    if hashlib.sha256(text).hexdigest() == {H2!r}:\n"
        "        sys.exit('no')\n"
        "elif text == b'p cnf 1 1\\n1 0\\n':\n"
        "    sys.exit('satisfiable')\n"
        "print('s VERIFIED UNSAT')\n",
    )
    lines: list[str] = []
    report = proofs.run_check(root, assets_dir=stage, checker=checker, check_jobs=2, out=lines.append)
    assert not report.ok and report.selected == 2 and report.verified == 1
    assert len(report.errors) == 1 and H2[:16] in report.errors[0] and "did not verify" in report.errors[0]
    assert [e.tag in line for e, line in zip(proofs.load_manifest(root).entries, lines, strict=True)] == [True, True]


def test_nothing_selected_is_a_failure_not_a_pass(tmp_path: Path) -> None:
    root, stage, checker = published(tmp_path)
    for kwargs, scope in (({"problem": "no_such_problem"}, "problem no_such_problem"), ({"tier": "scheduled"}, "tier scheduled")):
        report = proofs.run_check(root, assets_dir=stage, checker=checker, out=quiet, **kwargs)
        assert not report.ok and report.selected == 0
        assert "no stored proof for" in report.errors[0] and scope in report.errors[0]
    assert proofs.run_check(root, assets_dir=stage, checker=checker, out=quiet, problem=nt.SLUG, tier="pr").ok


def test_a_missing_or_broken_manifest_or_zstd_is_a_failure(tmp_path: Path) -> None:
    root, stage, checker = published(tmp_path)
    report = proofs.run_check(root, assets_dir=stage, checker=checker, zstd=str(tmp_path / "no-zstd"), out=quiet)
    assert not report.ok and "no zstd binary" in report.errors[0] and "was checked" in report.errors[0]
    (root / proofs.MANIFEST).write_text("{}")
    report = proofs.run_check(root, assets_dir=stage, checker=checker, out=quiet)
    assert not report.ok and "missing keys" in report.errors[0]
    (root / proofs.MANIFEST).unlink()
    report = proofs.run_check(root, assets_dir=stage, checker=checker, out=quiet)
    assert not report.ok and "does not exist" in report.errors[0]


def test_an_asset_that_unpacks_to_more_than_stated_is_cut_off(tmp_path: Path) -> None:
    root, stage = staged(tmp_path)
    stored = build(root, stage).manifest.entries[0]
    asset = stage / nt.SLUG / stored.cnf_asset
    out = tmp_path / "out.cnf"
    with pytest.raises(proofs.ProofsError, match="decompresses to more than the 10 bytes the manifest states"):
        proofs._decompress(Path(nt.zstd_binary()), asset, out, 10)
    asset.write_bytes(b"not zstd at all")
    with pytest.raises(proofs.ProofsError, match="zstd could not decompress"):
        proofs._decompress(Path(nt.zstd_binary()), asset, out, 10**6)


@pytest.mark.parametrize(
    ("body", "verdict"),
    [
        ("print('s VERIFIED UNSAT')", None),
        ("print('s VERIFIED UNSAT'); sys.exit(1)", "exit 1"),
        ("print('c note'); print('s VERIFIED UNSAT')", "did not verify"),
        ("print('s VERIFIED UNSAT'); print('s VERIFIED UNSAT')", "did not verify"),
        ("print('s VERIFIED UNSAT', file=sys.stderr)", "did not verify"),
        ("print('s VERIFIED')", "did not verify"),
        ("print(' s VERIFIED UNSAT')", "did not verify"),
        ("pass", "it printed nothing"),
        ("import time; time.sleep(30)", "ran past 1 s"),
    ],
)
def test_only_exit_0_with_exactly_the_verified_line_counts(tmp_path: Path, body: str, verdict: str | None) -> None:
    checker = Path(nt.stub_checker(tmp_path, body))
    # Only the case about the limit gets a short one: on a busy machine starting the stub alone
    # can take over a second, and the other cases would then report the limit instead.
    timeout = 1 if verdict == "ran past 1 s" else 60
    said = proofs.run_checker(checker, (), tmp_path / "f.cnf", tmp_path / "p.lrat", timeout=timeout)
    assert (said is None) if verdict is None else (said is not None and verdict in said), said


def test_checker_arguments_come_before_the_files(tmp_path: Path) -> None:
    checker = Path(nt.stub_checker(tmp_path, "print('s VERIFIED UNSAT' if sys.argv[1:] == ['--CML_HEAP_SIZE=9', 'a', 'b'] else sys.argv)"))
    assert proofs.run_checker(checker, ("--CML_HEAP_SIZE=9",), Path("a"), Path("b"), timeout=60) is None


def test_download_fetches_a_file_and_reports_a_missing_one(tmp_path: Path) -> None:
    served = tmp_path / "served"
    served.mkdir()
    (served / "asset.zst").write_bytes(b"payload" * 1000)
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            pass

    server = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(Quiet, directory=str(served))
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{server.server_address[1]}/"
        dest = tmp_path / "got.zst"
        proofs.download(base + "asset.zst", dest)
        assert dest.read_bytes() == b"payload" * 1000
        missing = tmp_path / "missing.zst"
        with pytest.raises(proofs.ProofsError, match="download failed: .*404"):
            proofs.download(base + "nope.zst", missing)
        assert not missing.exists() and not missing.with_name("missing.zst.part").exists()
    finally:
        server.shutdown()
        server.server_close()


# What a pull request adds or changes, and what it leaves alone ----------------------------------


def two_tiers(tmp_path: Path) -> tuple[Path, Path, dict]:
    """A published manifest with the Schur proof in the pr tier and the pigeonhole proof in
    the scheduled tier, and that manifest as JSON."""
    root, stage = staged(tmp_path)
    stored = dataclasses.replace(build(root, stage, pr_max_bytes=300).manifest, published=True)
    assert {e.cnf_sha256: e.tier for e in stored.entries} == {H1: "pr", H2: "scheduled"}
    (root / proofs.MANIFEST).parent.mkdir(exist_ok=True)
    (root / proofs.MANIFEST).write_text(proofs.render_manifest(stored))
    return root, stage, json.loads(proofs.render_manifest(stored))


def without(data: dict, digest: str) -> dict:
    return data | {"proofs": [raw for raw in data["proofs"] if raw["cnf_sha256"] != digest]}


def picky_checker(tmp_path: Path) -> str:
    """A stand-in that passes the self-test and rejects any proof holding the word `broken`."""
    return nt.stub_checker(
        tmp_path,
        "ok = 'p cnf 1 1' not in open(sys.argv[-2]).read() and 'broken' not in open(sys.argv[-1]).read()\n"
        f"print({proofs.VERIFIED_LINE!r} if ok else 'c Checking failed')",
    )


def test_entries_a_base_manifest_does_not_hold_as_they_are_count_as_changed(tmp_path: Path) -> None:
    root, _, data = two_tiers(tmp_path)
    stored = proofs.load_manifest(root)

    def changed(base: object) -> list[str]:
        return [e.cnf_sha256 for e in proofs.changed_entries(stored, base)]

    both = sorted([H1, H2])
    assert changed(copy.deepcopy(data)) == []
    assert changed(None) == both  # no manifest at the base: every entry is new
    assert changed(without(data, H2)) == [H2]  # added
    edited = copy.deepcopy(data)
    next(raw for raw in edited["proofs"] if raw["cnf_sha256"] == H2)["lrat_asset_sha256"] = "0" * 64
    assert changed(edited) == [H2]  # changed: the asset the base named is another file
    retiered = copy.deepcopy(data)
    next(raw for raw in retiered["proofs"] if raw["cnf_sha256"] == H1)["tier"] = "scheduled"
    assert changed(retiered) == [H1]
    # what decides where an asset comes from, how it is unpacked or what checks it changes them all
    assert changed(data | {"base_url": "https://github.com/other/other/releases/download/"}) == both
    assert changed(data | {"checker": data["checker"] | {"commit": "0" * 40}}) == both
    assert changed(data | {"compression": "gzip"}) == both
    # entries of a manifest that was not published were never checked
    assert changed(data | {"published": False}) == both
    for garbage in ([], "x", {}, data | {"proofs": "none"}):
        assert changed(garbage) == both


def test_a_pull_request_checks_the_scheduled_proof_it_adds(tmp_path: Path) -> None:
    """The scenario: a pull request adds a scheduled-tier entry whose proof is not valid, or
    whose asset is missing. `--tier pr` alone never looks at it."""
    root, stage, data = two_tiers(tmp_path)
    checker = picky_checker(tmp_path)
    proof = stage / nt.SLUG / f"{nt.SLUG}--{H2[:16]}.lrat.zst"
    not_a_proof = b"broken\n" * 60  # large enough to stay in the scheduled tier
    nt.compress(not_a_proof, proof)
    raw = next(r for r in data["proofs"] if r["cnf_sha256"] == H2)
    raw |= {"lrat_bytes": len(not_a_proof), "lrat_sha256": nt.sha256(not_a_proof),
            "lrat_asset_bytes": proof.stat().st_size, "lrat_asset_sha256": proofs.sha256_stream(proof)}
    (root / proofs.MANIFEST).write_text(json.dumps(data))
    blind = proofs.run_check(root, tier="pr", assets_dir=stage, checker=checker, out=quiet)
    assert blind.ok and blind.selected == 1  # the gap: the pr tier is fine, the new proof is not looked at
    base = without(data, H2)
    report = proofs.run_check(root, tier="pr", base=base, assets_dir=stage, checker=checker, out=quiet)
    assert not report.ok and report.selected == 2 and report.verified == 1
    assert len(report.errors) == 1 and report.errors[0].startswith(f"{nt.SLUG} {H2[:16]}: the checker did not verify")
    proof.unlink()
    report = proofs.run_check(root, tier="pr", base=base, assets_dir=stage, checker=checker, out=quiet)
    assert not report.ok and report.verified == 1 and "is not in" in report.errors[0]
    # with no manifest at the base every entry is new, and so is fully checked
    report = proofs.run_check(root, tier="pr", base=None, assets_dir=stage, checker=checker, out=quiet)
    assert not report.ok and report.selected == 2


def test_a_pull_request_confirms_the_assets_of_scheduled_proofs_it_leaves_alone(tmp_path: Path) -> None:
    root, stage, data = two_tiers(tmp_path)
    checker = nt.plumbing_checker(tmp_path)
    stored = {e.cnf_sha256: e for e in proofs.load_manifest(root).entries}
    seen: list[str] = []

    def run(**kwargs: object) -> proofs.Report:
        seen.clear()
        return proofs.run_check(
            root, tier="pr", base=copy.deepcopy(data), checker=checker,
            out=seen.append, **{"assets_dir": stage, **kwargs},
        )

    report = run()
    assert report.ok and (report.selected, report.verified, report.present) == (1, 1, 1), report.errors
    assert any(line.startswith(f"present   {nt.SLUG} {H2[:16]}") for line in seen)
    # with no base to compare with nothing is confirmed, as before
    plain = proofs.run_check(root, tier="pr", assets_dir=stage, checker=checker, out=quiet)
    assert plain.ok and plain.present == 0
    asset = stage / nt.SLUG / stored[H2].lrat_asset
    original = asset.read_bytes()
    asset.write_bytes(original[:-1])
    report = run()
    assert not report.ok and report.verified == 1 and report.present == 0
    assert report.errors == [
        f"{nt.SLUG} {H2[:16]}: asset {asset.name} is {len(original) - 1} bytes, the manifest says {len(original)}"
    ]
    asset.unlink()
    report = run()
    assert not report.ok and report.present == 0 and "is not in" in report.errors[0] and asset.name in report.errors[0]
    asset.write_bytes(original)

    # from the release: one request per asset for its size, and no download of the large proof
    sizes = {name: (stage / nt.SLUG / name).stat().st_size for name in (stored[H2].cnf_asset, stored[H2].lrat_asset)}
    asked: list[str] = []

    def probe(url: str) -> int:
        asked.append(url)
        return sizes[url.rsplit("/", 1)[1]]

    fetch = Fetch(stage)
    report = run(assets_dir=None, cache=tmp_path / "cache", fetch=fetch, probe=probe)
    assert report.ok and report.present == 1, report.errors
    assert sorted(asked) == sorted(f"{nt.BASE_URL}{nt.RELEASE}/{name}" for name in sizes)
    assert sorted(fetch.asked) == sorted([stored[H1].cnf_asset, stored[H1].lrat_asset])
    sizes[stored[H2].cnf_asset] += 1
    report = run(assets_dir=None, cache=tmp_path / "cache", fetch=fetch, probe=probe)
    assert not report.ok and "bytes, the manifest says" in report.errors[0] and H2[:16] in report.errors[0]

    def gone(url: str) -> int:
        raise proofs.ProofsError(f"no such asset: {url}: HTTP Error 404: Not Found")

    report = run(assets_dir=None, cache=tmp_path / "cache", fetch=fetch, probe=gone)
    assert not report.ok and report.verified == 1 and report.present == 0
    assert len(report.errors) == 1 and "HTTP Error 404" in report.errors[0] and report.errors[0].startswith(f"{nt.SLUG} {H2[:16]}: ")


def git(root: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=Test", "-c", "user.email=test@example.com",
         "-c", "commit.gpgsign=false", *args],
        capture_output=True, text=True, check=True,
    )
    return done.stdout.strip()


def test_the_base_manifest_is_read_from_the_merge_base(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    root, stage, data = two_tiers(tmp_path)
    path = root / proofs.MANIFEST
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "status.toml")
    git(root, "commit", "-q", "-m", "no manifest yet")
    empty = git(root, "rev-parse", "HEAD")
    path.write_text(json.dumps(without(data, H2)))
    git(root, "add", proofs.MANIFEST)
    git(root, "commit", "-q", "-m", "the pr-tier proof")
    first = git(root, "rev-parse", "HEAD")
    git(root, "checkout", "-q", "-b", "topic")
    path.write_text(json.dumps(data))
    git(root, "commit", "-q", "-am", "add the scheduled proof")
    # main moves on: what counts is the merge base, not the tip of main
    git(root, "checkout", "-q", "main")
    path.write_text(json.dumps(data | {"proofs": []}))
    git(root, "commit", "-q", "-am", "main moved")
    git(root, "checkout", "-q", "topic")
    assert proofs.base_manifest(root, "main") == without(data, H2) == proofs.base_manifest(root, first)
    assert proofs.base_manifest(root, "HEAD") == data
    assert proofs.base_manifest(root, empty) is None
    with pytest.raises(proofs.ProofsError, match="no-such-ref"):
        proofs.base_manifest(root, "no-such-ref")
    git(root, "checkout", "-q", "--detach", first)
    path.write_text("{ not json")
    git(root, "commit", "-q", "-am", "a broken manifest")
    broken = git(root, "rev-parse", "HEAD")
    git(root, "checkout", "-q", "topic")
    assert proofs.base_manifest(root, first) == without(data, H2)
    git(root, "merge", "-q", "--no-edit", "-s", "ours", broken)
    assert proofs.base_manifest(root, broken) == {}  # unreadable at the base: nothing is known to be unchanged

    # the command: the added scheduled proof is checked, and here it is not a proof
    monkeypatch.chdir(root)
    monkeypatch.setenv(proofs.CHECKER_ENV, picky_checker(tmp_path))
    assert cli.main(["check-proofs", "--tier", "pr", "--changed-since", "HEAD", "--assets-dir", str(stage)]) == 0
    out = capsys.readouterr().out
    assert "checked 1 stored proof(s) (tier pr, plus 0 added or changed since HEAD) with cake_lpr: all verified" in out
    assert "1 other stored proof(s): both assets are there with the recorded size; not re-checked here" in out
    assert cli.main(["check-proofs", "--tier", "pr", "--changed-since", first, "--assets-dir", str(stage)]) == 0
    assert "checked 2 stored proof(s) (tier pr, plus 1 added or changed since" in capsys.readouterr().out
    proof = stage / nt.SLUG / f"{nt.SLUG}--{H2[:16]}.lrat.zst"
    proof.write_bytes(proof.read_bytes()[:-1])
    assert cli.main(["check-proofs", "--tier", "pr", "--changed-since", first, "--assets-dir", str(stage)]) == 1
    assert "1 of 2 selected stored proof(s) verified" in capsys.readouterr().err
    assert cli.main(["check-proofs", "--tier", "pr", "--changed-since", "HEAD", "--assets-dir", str(stage)]) == 1
    assert "bytes, the manifest says" in capsys.readouterr().err
    assert cli.main(["check-proofs", "--tier", "pr", "--changed-since", "no-such-ref", "--assets-dir", str(stage)]) == 1
    assert "no-such-ref" in capsys.readouterr().err
    assert cli.main(["check-proofs", "--tier", "pr", "--assets-dir", str(stage)]) == 0  # as before


class Flaky(http.server.BaseHTTPRequestHandler):
    """Answers 429 with a Retry-After header `refusals` times, then serves `body`."""

    refusals = 0
    retry_after = "7"
    body = b"payload"
    hits = 0

    def do_GET(self) -> None:
        cls = type(self)
        cls.hits += 1
        if cls.hits <= cls.refusals:
            self.send_response(429)
            if cls.retry_after is not None:
                self.send_header("Retry-After", cls.retry_after)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Length", str(len(cls.body)))
        self.end_headers()
        self.wfile.write(cls.body)

    def log_message(self, format: str, *args: object) -> None:
        pass


def test_download_waits_as_a_429_asks_within_a_bound_and_still_fails_closed(tmp_path: Path) -> None:
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Flaky)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}/asset.zst"
    slept: list[float] = []
    try:
        def attempt(refusals: int, retry_after: str | None) -> None:
            Flaky.refusals, Flaky.retry_after, Flaky.hits = refusals, retry_after, 0
            slept.clear()

        dest = tmp_path / "got.zst"
        attempt(3, "7")  # three refusals used to be the end of it
        proofs.download(url, dest, sleep=slept.append)
        assert dest.read_bytes() == b"payload" and slept == [7, 7, 7]
        attempt(1, "100000")  # a wait is honoured up to a bound
        proofs.download(url, dest, sleep=slept.append)
        assert slept == [proofs.MAX_RETRY_WAIT]
        attempt(2, None)  # no header: back off, longer each time
        proofs.download(url, dest, sleep=slept.append)
        assert len(slept) == 2 and 1 < slept[0] < slept[1] <= proofs.MAX_RETRY_WAIT
        attempt(2, "soon")  # a header that is no number of seconds is not trusted
        proofs.download(url, dest, sleep=slept.append)
        assert len(slept) == 2 and all(1 < s <= proofs.MAX_RETRY_WAIT for s in slept)
        attempt(10**6, "1")  # it never lets up: a bounded number of tries, then a failure
        missing = tmp_path / "missing.zst"
        with pytest.raises(proofs.ProofsError, match="download failed: .*429"):
            proofs.download(url, missing, sleep=slept.append)
        assert Flaky.hits == proofs.DOWNLOAD_ATTEMPTS and len(slept) == proofs.DOWNLOAD_ATTEMPTS - 1
        assert sum(slept) <= proofs.DOWNLOAD_ATTEMPTS * proofs.MAX_RETRY_WAIT
        assert not missing.exists() and not missing.with_name("missing.zst.part").exists()
        # the size of an asset, without its body
        attempt(1, "2")
        Flaky.body = b"x" * 5000
        assert proofs.remote_size(url, sleep=slept.append) == 5000 and slept == [2]
        attempt(10**6, "1")
        with pytest.raises(proofs.ProofsError, match="429"):
            proofs.remote_size(url, sleep=slept.append)
    finally:
        Flaky.body = b"payload"
        server.shutdown()
        server.server_close()


# The commands -------------------------------------------------------------------------------


def test_check_proofs_exit_codes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    root, stage, checker = published(tmp_path)
    monkeypatch.chdir(root)
    monkeypatch.setenv(proofs.CHECKER_ENV, checker)
    assert cli.main(["check-proofs", "--assets-dir", str(stage)]) == 0
    assert "checked 2 stored proof(s) (tier all) with cake_lpr: all verified" in capsys.readouterr().out
    assert cli.main(["check-proofs", "--list-problems"]) == 0
    assert json.loads(capsys.readouterr().out) == [nt.SLUG]
    (stage / nt.SLUG / f"{nt.SLUG}--{H1[:16]}.cnf.zst").unlink()
    assert cli.main(["check-proofs", "--tier", "pr", "--assets-dir", str(stage)]) == 1
    assert "1 of 2 selected stored proof(s) verified" in capsys.readouterr().err
    assert cli.main(["check-proofs", "--checker", str(tmp_path / "nope"), "--assets-dir", str(stage)]) == 1
    assert "0 of 2 selected stored proof(s) verified" in capsys.readouterr().err

    nt.write_manifest(root, restage(tmp_path), published=False)
    assert cli.main(["check-proofs", "--tier", "pr"]) == proofs.EXIT_UNPUBLISHED == 3
    assert '"published": false' in capsys.readouterr().err
    assert cli.main(["check-proofs", "--list-problems"]) == 3
    with pytest.raises(SystemExit) as usage:
        cli.main(["check-proofs", "--tier", "weekly"])
    assert usage.value.code == 2  # never 3: only an unpublished manifest exits 3


def restage(tmp_path: Path) -> Path:
    stage = tmp_path / "restaged"
    nt.stage_pair(stage, PHP, PHP_PROOF)
    nt.stage_pair(stage, SCHUR5, SCHUR5_PROOF)
    return stage


def test_proofs_manifest_and_checker_pin_commands(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    root, stage = staged(tmp_path)
    monkeypatch.chdir(root)
    assert cli.main(["proofs-manifest", "--from-stage", str(stage)]) == 1
    assert "no checker is pinned yet" in capsys.readouterr().err
    nt.write_manifest(root, stage)
    before = (root / proofs.MANIFEST).read_text()
    assert cli.main(["proofs-manifest", "--from-stage", str(stage)]) == 0
    out = capsys.readouterr().out
    assert "tier pr: 2 proof(s) of 1 problem(s)" in out and "is up to date (2 proofs)" in out
    assert (root / proofs.MANIFEST).read_text() == before
    assert cli.main(["proofs-manifest", "--from-stage", str(stage), "--pr-max-bytes", "300"]) == 0
    assert "wrote proofs/manifest.json (2 proofs)" in capsys.readouterr().out
    assert proofs.load_manifest(root).pr_tier_max_bytes == 300

    assert cli.main(["proofs-manifest"]) == 1
    assert "give --from-stage DIR, --coverage or --list-assets" in capsys.readouterr().err
    assert cli.main(["proofs-manifest", "--coverage"]) == 0
    assert capsys.readouterr().out.strip() == (
        "demo_bound: now ci; pins 2 CNF hash(es), 2 stored (1 pr, 1 scheduled); could say ci-scheduled"
    )
    assert cli.main(["proofs-manifest", "--list-assets", "--from-stage", str(stage)]) == 0
    listed = [line.split("\t") for line in capsys.readouterr().out.splitlines()]
    assert len(listed) == 4 and {tag for tag, _ in listed} == {nt.RELEASE}
    assert all(Path(path).is_file() and Path(path).parent == stage / nt.SLUG for _, path in listed)
    (stage / nt.SLUG / f"{nt.SLUG}--{H1[:16]}.cnf.zst").unlink()
    assert cli.main(["proofs-manifest", "--list-assets", "--from-stage", str(stage)]) == 1
    assert "is not in the stage folder" in capsys.readouterr().err

    assert cli.main(["checker-pin"]) == 0
    assert capsys.readouterr().out.split() == [nt.CHECKER_PIN["repository"], nt.CHECKER_PIN["commit"]]
    assert cli.main(["checker-pin", "--verify", str(tmp_path)]) == 1
    assert "is missing" in capsys.readouterr().err


# This repository ----------------------------------------------------------------------------


def test_this_repositorys_manifest_and_problems_are_consistent() -> None:
    stored = proofs.load_manifest(REPO)
    problems = manifest.load(REPO)
    assert proofs.check_manifest(REPO, problems) == []
    assert [e for p in problems for e in proofs.check_problem(REPO, p)] == []
    # The checker pin is repeated here on purpose: moving it means changing this test too.
    assert stored.checker == {
        "name": "cake_lpr",
        "repository": "https://github.com/tanyongkiam/cake_lpr",
        "commit": "2f20b1486c7c22d9e78417c6e956004b3f0bf1f2",
        "build": "make cake_lpr",
        "sources": {
            "Makefile": "31907b2abd989eda15892ce6a749eb395cf96c56844da2f6358ca41431e8741f",
            "basis_ffi.c": "bd498883fdc0577d734a771fe8197c5ff571f2abdd769b8dc95d46818db5cbbc",
            "cake_lpr.S": "d20ceae0d8fe973a03a1ba8db623b2594161721ab9091305ae60cd581dcc78f7",
            "cake_lpr_arm8.S": "50b63e18facbf1e6a814ab4bd5c9c9175d59ba3eb271286ffaabff5499c4852b",
        },
        "verified_line": "s VERIFIED UNSAT",
    }
    assert stored.release == "proofs-2026-12"
    assert stored.base_url == "https://github.com/RyGuy108/conjecture-lab/releases/download/"
    claimed = [p.slug for p in problems if p.sat_proofs in ("ci", "ci-scheduled")]
    assert stored.published or not claimed, "nothing may claim CI checking before the proofs are published"
    # the pr tier stays small enough for every pull request
    pr = [e for e in stored.entries if e.tier == "pr"]
    assert sum(e.cnf_asset_bytes + e.lrat_asset_bytes for e in pr) < 700_000_000


def test_ci_gates_on_the_proofs_job_and_never_sets_the_skip_variable() -> None:
    workflows = sorted((REPO / ".github").rglob("*.yml"))
    ci = (REPO / ".github" / "workflows" / "ci.yml").read_text()
    assert "needs: [python, records, lean, proofs]" in ci
    assert "${{ needs.proofs.result }}" in ci
    assert "conjecture-lab check-proofs --tier pr" in ci and "negative_tests.py" in ci
    # a pull request also checks every stored proof it adds or changes, whatever its tier, and
    # confirms the assets of the others; that needs the base commit and the history up to it
    proofs_job = ci[ci.index("\n  proofs:\n"):ci.index("\n  gate:\n")]
    assert 'check-proofs --tier pr --changed-since "$BASE_SHA"' in proofs_job
    assert "BASE_SHA: ${{ github.event.pull_request.base.sha }}" in proofs_job
    assert "fetch-depth: 0" in proofs_job
    for path in workflows:
        assert nt.NO_CHECKER_ENV not in path.read_text(), f"{path.name} must not opt out of the checker"


def test_the_skip_needs_an_explicit_opt_out_and_is_refused_in_ci(monkeypatch: pytest.MonkeyPatch) -> None:
    needs = next(case for case in nt.CASES if case.needs_checker)
    free = next(case for case in nt.CASES if not case.needs_checker)
    monkeypatch.setattr(nt, "real_checker", lambda: None)
    monkeypatch.delenv(nt.NO_CHECKER_ENV, raising=False)
    monkeypatch.delenv("CI", raising=False)
    assert nt.skip_reason(free) is None
    with pytest.raises(AssertionError, match="needs cake_lpr"):
        nt.skip_reason(needs)
    monkeypatch.setenv(nt.NO_CHECKER_ENV, "1")
    assert "no checker on this machine" in nt.skip_reason(needs)
    monkeypatch.setenv("CI", "true")
    with pytest.raises(AssertionError, match="is set in CI"):
        nt.skip_reason(needs)
    monkeypatch.setattr(nt, "real_checker", lambda: "/usr/local/bin/cake_lpr")
    assert nt.skip_reason(needs) is None
