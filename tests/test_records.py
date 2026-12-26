from __future__ import annotations

import gzip
import json
import re
import textwrap
from pathlib import Path

import pytest

from conjecture_lab import cli, manifest, proofs, records
from conjecture_lab.manifest import Problem

MODULE = "ConjectureLab.Problems.Demo"
CHALLENGE = "ConjectureLab/Challenges/Demo.lean"
CLAIM = "ConjectureLab.Challenges.Demo.Claim"
STANDARD = "[propext, Classical.choice, Quot.sound]"
LITERATURE = (
    "# Demo\n\n## Literature check\n\nKnown since 1916 (Schur).\n\n"
    "## Target screen\n\nA reproduction for practice.\n\n## Plan\n\nx\n"
)
GOOD_VERIFY = "import sys\nsys.exit(1 if 'bad' in ' '.join(sys.argv[1:]) else 0)\n"


def write_problem(root: Path, slug: str = "demo", files: dict[str, str] | None = None, **fields) -> Problem:
    """A problem folder plus its status.toml table (fields default to an open problem)."""
    path = root / "problems" / slug
    path.mkdir(parents=True)
    (path / "STATEMENT.md").write_text(LITERATURE)
    (path / "RESULT.md").write_text("# Result\n")
    for name, text in (files or {}).items():
        target = root / name if name.startswith(("ConjectureLab/", "reviews/")) else path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    fields.setdefault("title", "Demo")
    fields.setdefault("status", "open")
    if fields["status"] in ("partial", "proved", "disproved") and "claims.toml" not in (files or {}):
        fields.setdefault("claims", "pending")
    problem = Problem(slug=slug, path=path, **fields)
    manifest.write(root, [*manifest.load(root), problem])
    return next(p for p in manifest.load(root) if p.slug == slug)


def settled(root: Path, **fields) -> Problem:
    files = {
        "verify.py": GOOD_VERIFY,
        "controls/verify/good/ok.json": "{}",
        "controls/verify/bad/bad.json": "{}",
        **fields.pop("files", {}),
    }
    fields = {"status": "proved", "claim": "it holds", "verify": ("verify.py",), **fields}
    return write_problem(root, files=files, **fields)


# status.toml ------------------------------------------------------------------------------


def test_manifest_round_trips(repo: Path) -> None:
    problem = settled(repo, review="reviews/demo/proved.toml")
    assert problem.status == "proved" and problem.settled
    assert problem.verify == ("verify.py",)
    assert manifest.render(manifest.load(repo)) == (repo / "status.toml").read_text()


@pytest.mark.parametrize(
    ("table", "message"),
    [
        ('title = "T"\nstatus = "solved"', "status must be one of"),
        ('title = "T"\nstatus = "open"\nverfiy = []', "unknown keys: verfiy"),
        ('title = "T"\nstatus = "open"\nverify = "verify.py"', "`verify` must be a list of strings"),
        ('status = "open"', "`title` is required"),
        ("status = open", "not valid TOML"),
    ],
)
def test_manifest_rejects_bad_tables(repo: Path, table: str, message: str) -> None:
    (repo / "status.toml").write_text(f"[problems.demo]\n{table}\n")
    with pytest.raises(manifest.ManifestError, match=message):
        manifest.load(repo)


def test_folders_and_manifest_match_one_to_one(repo: Path) -> None:
    write_problem(repo, "listed")
    (repo / "problems" / "unlisted").mkdir()
    manifest.write(repo, [*manifest.load(repo), Problem("ghost", repo / "problems" / "ghost", "G", "open")])
    assert records.check_layout(repo, manifest.load(repo)) == [
        "unlisted: folder problems/unlisted has no table in status.toml",
        "ghost: listed in status.toml but problems/ghost does not exist",
    ]


def test_result_md_holds_no_metadata(repo: Path) -> None:
    problem = write_problem(repo)
    (problem.path / "RESULT.md").write_text('```toml\nstatus = "proved"\n```\n')
    assert records.check_problem(repo, problem) == [
        "demo: RESULT.md has a ```toml block; status metadata lives only in status.toml"
    ]


# Claims -----------------------------------------------------------------------------------


def test_settled_claim_passes_when_complete(repo: Path) -> None:
    assert records.check_problem(repo, settled(repo)) == []


def test_open_problem_needs_nothing(repo: Path) -> None:
    assert records.check_problem(repo, write_problem(repo)) == []


def test_status_change_needs_claim_literature_and_a_check(repo: Path) -> None:
    problem = write_problem(repo, status="disproved")
    (problem.path / "STATEMENT.md").write_text(
        (repo / "templates/problem/STATEMENT.md.tmpl").read_text()
    )
    errors = records.check_problem(repo, problem)
    assert any("needs `claim`" in e for e in errors)
    assert any("needs a filled-in Literature check" in e for e in errors)
    assert any("needs a filled-in Target screen" in e for e in errors)
    assert any("needs a verify script or Lean theorems" in e for e in errors)


def test_withdrawn_needs_a_claim_but_no_check_or_receipt(repo: Path) -> None:
    problem = write_problem(repo, status="withdrawn", claim="already proved by Smith (2019)")
    assert not problem.settled
    assert records.check_problem(repo, problem) == []
    assert records.check_receipts(repo, [problem]) == []
    bare = write_problem(repo, "bare", status="withdrawn")
    assert any("needs `claim`" in e for e in records.check_problem(repo, bare))


def test_partial_needs_a_claim_but_not_a_check(repo: Path) -> None:
    problem = write_problem(repo, status="partial", claim="no counterexample for n <= 10^6")
    assert records.check_problem(repo, problem) == []


def test_settled_verify_needs_known_good_and_known_bad_controls(repo: Path) -> None:
    problem = write_problem(repo, status="proved", claim="c", verify=("verify.py",), files={"verify.py": "x = 1\n"})
    assert records.check_problem(repo, problem) == [
        "demo: verify.py needs a known-good input in controls/verify/good/",
        "demo: verify.py needs a known-bad input in controls/verify/bad/ that it rejects",
    ]


# verify scripts ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "source",
    [
        "import search\n",
        "from search import find\n",
        "from . import search\n",
        "from problems.other import verify\n",
        "import helpers\n",
        "from lib.search2 import find\n",
        "import importlib\nimportlib.import_module('search')\n",
        "import runpy\nrunpy.run_path('search.py')\n",
    ],
)
def test_verify_must_not_import_problem_code(repo: Path, source: str) -> None:
    problem = settled(repo, files={"verify.py": source, "search.py": "", "helpers.py": "", "lib/search2.py": ""})
    errors = records.check_problem(repo, problem)
    assert len(errors) == 1, errors
    assert "verify scripts must re-check results without loading other code" in errors[0]


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("x = 0.5\n", "float literal 0.5"),
        ("x = 1e3\n", "float literal 1000.0"),
        ("x = float('3')\n", "uses float"),
        ("x = 3 / 2\n", "true division"),
        ("x = 3\nx /= 2\n", "true division"),
        ("x = 2 ** -1\n", "negative power"),
        ("import numpy as np\n", "imports numpy"),
        ("from decimal import Decimal\n", "imports from decimal"),
        ("import math\nx = math.sqrt(2)\n", "math.sqrt is not exact"),
        ("from math import log\n", "`from math import log` is not exact"),
    ],
)
def test_verify_must_use_exact_arithmetic(repo: Path, source: str, message: str) -> None:
    errors = records.check_problem(repo, settled(repo, files={"verify.py": source}))
    assert len(errors) == 1, errors
    assert "no floating point in verify scripts" in errors[0]
    assert message in errors[0]


def test_exact_arithmetic_allows_integers_and_fractions(repo: Path) -> None:
    source = textwrap.dedent(
        """\
        import math
        from fractions import Fraction
        from math import isqrt
        x = Fraction(3, 2) + 7 // 2 + math.isqrt(10) + isqrt(9) + math.comb(5, 2) + 2 ** 10
        """
    )
    assert records.check_problem(repo, settled(repo, files={"verify.py": source})) == []


def test_recorded_data_and_good_controls_hold_no_floats(repo: Path) -> None:
    problem = settled(
        repo,
        files={
            "result.json": '{"x": 0.1}',
            "controls/verify/good/g.json": '[1.5]',
            "controls/verify/bad/b.json": '[2.5]',  # exempt: verify must reject it
        },
    )
    assert records.check_problem(repo, problem) == [
        "demo: controls/verify/good/g.json holds the float 1.5; record exact values",
        "demo: result.json holds the float 0.1; record exact values",
    ]


def test_gzipped_data_is_held_to_the_same_rules(repo: Path) -> None:
    problem = settled(repo)
    (problem.path / "data.json.gz").write_bytes(gzip.compress(b'{"x": 0.1}'))
    (problem.path / "hash.json.gz").write_bytes(gzip.compress(json.dumps({"cnf_sha256": "ab" * 32}).encode()))
    (problem.path / "torn.json.gz").write_bytes(gzip.compress(b"[1, 2]")[:-9])
    found = "\n".join(records.check_problem(repo, problem))
    assert "data.json.gz holds the float 0.1" in found and "torn.json.gz is not valid JSON: not gzip data" in found
    pinned = proofs.pinned_hashes(problem.path)
    assert pinned.cnf == {"ab" * 32: ["hash.json.gz: cnf_sha256"]} and pinned.unreadable == ["torn.json.gz"]


def test_run_verify_runs_the_recorded_result_and_every_control(repo: Path) -> None:
    assert records.run_verify(repo, settled(repo)) == []


def test_run_verify_catches_a_verify_that_accepts_everything(repo: Path) -> None:
    problem = settled(repo, files={"verify.py": "print('looks fine')\n"})
    assert records.run_verify(repo, problem) == [
        "demo: verify.py accepted known-bad controls/verify/bad/bad.json"
    ]


def test_run_verify_reports_failures(repo: Path) -> None:
    problem = settled(
        repo,
        files={"verify.py": "import sys\nprint('counterexample is wrong')\nsys.exit(3)\n"},
    )
    errors = records.run_verify(repo, problem)
    assert errors[0].startswith("demo: verify.py exited 3")
    assert "counterexample is wrong" in errors[0]
    assert errors[1].startswith("demo: verify.py rejected known-good controls/verify/good/ok.json")


def test_verify_entry_must_exist_in_the_problem_folder(repo: Path) -> None:
    problem = write_problem(repo, verify=("missing.py", "../escape.py", "data.json"))
    errors = records.check_problem(repo, problem)
    assert any("missing.py does not exist" in e for e in errors)
    assert any("'../escape.py' must be a .py file in the problem folder" in e for e in errors)
    assert any("'data.json' must be a .py file in the problem folder" in e for e in errors)


# Lean fields and challenges ----------------------------------------------------------------


def lean_problem(root: Path, status: str = "open", **fields) -> Problem:
    files = {
        "ConjectureLab/Problems/Demo.lean": "theorem claim : Claim := sorry\n",
        CHALLENGE: "def Claim : Prop := True\n",
    }
    base = {
        "lean_module": MODULE,
        "lean_theorems": (f"{MODULE}.claim",),
        "challenge": CHALLENGE,
    }
    if status != "open":
        return settled(root, status=status, files=files, **{**base, **fields})
    return write_problem(root, status=status, files=files, **{**base, **fields})


def test_lean_module_must_exist_and_live_under_problems(repo: Path) -> None:
    missing = write_problem(repo, "a", lean_module="ConjectureLab.Problems.A")
    outside = write_problem(repo, "b", lean_module="Other.B")
    assert records.check_problem(repo, missing) == ["a: Lean module ConjectureLab.Problems.A has no source file"]
    assert records.check_problem(repo, outside) == ["b: lean_module must live under ConjectureLab.Problems."]


def test_lean_theorems_need_a_challenge(repo: Path) -> None:
    problem = lean_problem(repo, challenge="")
    assert records.check_problem(repo, problem) == [
        "demo: lean_theorems need a `challenge`, the frozen statement they must prove"
    ]


def test_settled_claim_needs_a_frozen_challenge(repo: Path) -> None:
    errors = records.check_problem(repo, lean_problem(repo, status="proved"))
    assert errors == ["demo: status proved needs a frozen challenge (`conjecture-lab freeze demo`)"]


def test_frozen_challenge_must_not_change(repo: Path) -> None:
    problem = lean_problem(repo)
    digest = manifest.sha256_file(repo / CHALLENGE)
    problem = Problem(**{**problem.__dict__, "challenge_sha256": digest})
    assert records.check_problem(repo, problem) == []
    (repo / CHALLENGE).write_text("def Claim : Prop := False\n")
    [error] = records.check_problem(repo, problem)
    assert "ConjectureLab/Challenges/Demo.lean changed after it was frozen" in error


def test_challenge_must_live_under_challenges(repo: Path) -> None:
    problem = write_problem(repo, challenge="ConjectureLab/Problems/Demo.lean")
    assert records.check_problem(repo, problem) == [
        "demo: challenge must be a .lean file under ConjectureLab/Challenges/"
    ]


def test_lean_targets_cover_every_module(repo: Path) -> None:
    lean_problem(repo)
    (repo / "ConjectureLab" / "Shared.lean").write_text("")
    targets = {t.module: t for t in records.lean_targets(repo, manifest.load(repo))}
    assert set(targets) == {MODULE, "ConjectureLab.Challenges.Demo", "ConjectureLab.Shared"}
    assert targets[MODULE].allow_sorry and targets[MODULE].claim == CLAIM
    assert targets[MODULE].theorems == (f"{MODULE}.claim",)
    challenge = targets["ConjectureLab.Challenges.Demo"]
    assert challenge.check_claim and challenge.allow_sorry  # a draft: open and not frozen
    assert not targets["ConjectureLab.Shared"].allow_sorry


def test_settled_and_frozen_modules_allow_no_sorry(repo: Path) -> None:
    problem = lean_problem(repo, status="proved")
    digest = manifest.sha256_file(repo / CHALLENGE)
    manifest.write(repo, [Problem(**{**problem.__dict__, "challenge_sha256": digest})])
    targets = {t.module: t for t in records.lean_targets(repo, manifest.load(repo))}
    assert not targets[MODULE].allow_sorry
    assert not targets["ConjectureLab.Challenges.Demo"].allow_sorry


def fake_lake(root: Path, lines: list[str], returncode: int = 0) -> str:
    """A stand-in for `lake env lean` that prints canned audit lines."""
    script = root / "fake-lake"
    output = "\n".join(lines).replace("\\t", "\t")
    script.write_text(f"#!/bin/sh\ncat <<'EOF'\n{output}\nEOF\nexit {returncode}\n")
    script.chmod(0o755)
    return str(script)


def test_audit_lean_end_to_end(repo: Path) -> None:
    lean_problem(repo)
    lines = [
        f"conjecture-lab-axioms\\t{MODULE}\\t{MODULE}.claim\\t[propext]",
        f"conjecture-lab-axioms\\t{MODULE}\\t{MODULE}.draft\\t[sorryAx]",
        f"conjecture-lab-axioms\\tConjectureLab.Challenges.Demo\\t{CLAIM}\\t[]",
        f"conjecture-lab-type\\t{MODULE}.claim\\ttheorem\\t{CLAIM}",
        f"conjecture-lab-claim\\t{CLAIM}\\tprop",
    ]
    assert records.audit_lean(repo, manifest.load(repo), lake=fake_lake(repo, lines)) == []


def test_audit_lean_reports_lean_failures(repo: Path) -> None:
    lean_problem(repo)
    lake = fake_lake(repo, ["unknown module prefix 'ConjectureLab'"], returncode=1)
    [error] = records.audit_lean(repo, manifest.load(repo), lake=lake)
    assert "Lean failed on the audit" in error and "unknown module prefix" in error


# README -----------------------------------------------------------------------------------


def test_generated_pages_must_match_the_manifest(repo: Path) -> None:
    write_problem(repo, claim="")
    problems = manifest.load(repo)
    assert records.check_readme(repo, problems) == [
        f"{name} is out of date with status.toml; run `conjecture-lab status --write`"
        for name in ("README.md", "docs/results.md")
    ]
    assert records.write_readme(repo, problems) == ["README.md", "docs/results.md"]
    assert records.check_readme(repo, problems) == [] and records.write_readme(repo, problems) == []
    assert "| ⬜ | [Demo](problems/demo/) | *Open.* No result yet. |" in (repo / "README.md").read_text()
    assert "### demo\n" in (repo / "docs/results.md").read_text()
    (repo / "README.md").write_text("# Demo\n")
    assert "README.md needs the lines" in records.check_readme(repo, problems)[0]


def test_find_root_walks_up(repo: Path) -> None:
    nested = repo / "problems" / "x" / "y"
    nested.mkdir(parents=True)
    assert records.find_root(nested) == repo
    with pytest.raises(records.RecordError):
        records.find_root(repo.parent)


def test_the_parts_ci_runs_cover_every_verify_script_once(monkeypatch, capsys) -> None:
    repo = Path(__file__).resolve().parents[1]
    workflow = (repo / ".github/workflows/ci.yml").read_text()
    parts = re.findall(r'"(\d+/\d+)"', re.search(r"^ +part: \[(.*)\]$", workflow, re.M)[1])
    assert "conjecture-lab check --part ${{ matrix.part }}\n" in workflow
    ran: list[str] = []
    monkeypatch.setattr(records, "run_verify", lambda root, problem: ran.append(problem.slug) or [])
    monkeypatch.chdir(repo)
    for part in parts:
        assert cli.main(["check", "--part", part]) == 0, capsys.readouterr().err
    assert len(parts) > 1 and sorted(ran) == sorted(p.slug for p in manifest.load(repo) if p.verify)


def test_the_pytest_jobs_ci_runs_cover_every_test_file_once() -> None:
    repo = Path(__file__).resolve().parents[1]
    workflow = (repo / ".github/workflows/ci.yml").read_text()
    jobs = re.findall(r'"([^"]+)"', re.search(r"^ +paths: \[(.*)\]$", workflow, re.M)[1])
    assert "uv run pytest ${{ matrix.paths }}\n" in workflow
    folders = [folder for job in jobs for pattern in job.split() for folder in repo.glob(pattern)]
    ran = sorted(path for folder in folders for path in folder.rglob("test_*.py"))
    assert ran == sorted(path for name in ("tests", "problems") for path in (repo / name).rglob("test_*.py"))


@pytest.mark.parametrize("part", ["0/3", "4/3", "1", "1/0", "a/3", "-1/3", "1/3/5"])
def test_a_part_that_does_not_exist_is_refused(part) -> None:
    with pytest.raises(SystemExit):
        cli.main(["check", "--part", part])
