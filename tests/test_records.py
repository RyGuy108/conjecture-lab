from __future__ import annotations

import textwrap
from pathlib import Path

import pytest

from conjecture_lab import records

MODULE = "ConjectureLab.Problems.Demo"
LEAN_FILE = "ConjectureLab/Problems/Demo.lean"
STANDARD = "[propext, Classical.choice, Quot.sound]"


def write_problem(
    root: Path,
    slug: str = "demo",
    metadata: str = 'status = "open"',
    files: dict[str, str] | None = None,
) -> Path:
    path = root / "problems" / slug
    path.mkdir(parents=True)
    (path / "STATEMENT.md").write_text("# Demo\n")
    (path / "RESULT.md").write_text(f"# Result\n\n```toml\n{textwrap.dedent(metadata)}\n```\n")
    for name, text in (files or {}).items():
        target = root / name if "/" in name else path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    return path


def settled(root: Path, extra: str = "", **files: str) -> records.Problem:
    metadata = f"""\
        status = "proved"
        verify = ["verify.py"]
        reviewed_by = "review agent"
        {extra}
    """
    files.setdefault("verify.py", "import itertools\n")
    return records.load_problem(write_problem(root, metadata=metadata, files=files))


def test_load_problem_reads_metadata(repo: Path) -> None:
    problem = settled(repo)
    assert problem.status == "proved"
    assert problem.settled
    assert problem.verify == ("verify.py",)
    assert records.check_problem(repo, problem) == []


@pytest.mark.parametrize(
    ("metadata", "message"),
    [
        ('status = "solved"', "status must be one of"),
        ('status = "open"\nverfiy = []', "unknown RESULT.md metadata keys: verfiy"),
        ('status = "open"\nverify = "verify.py"', "`verify` must be a list of strings"),
        ("status = open", "not valid TOML"),
    ],
)
def test_load_problem_rejects_bad_metadata(repo: Path, metadata: str, message: str) -> None:
    with pytest.raises(records.RecordError, match=message):
        records.load_problem(write_problem(repo, metadata=metadata))


@pytest.mark.parametrize(
    ("body", "found"),
    [
        ("# Result\n\nstatus: proved\n", 0),
        ('```toml\nstatus = "open"\n```\n\n```toml\nstatus = "proved"\n```\n', 2),
        # A block hidden in an HTML comment does not count and cannot override the visible one.
        ('<!--\n```toml\nstatus = "open"\n```\n-->\n', 0),
    ],
)
def test_load_problem_needs_exactly_one_visible_block(repo: Path, body: str, found: int) -> None:
    path = write_problem(repo)
    (path / "RESULT.md").write_text(body)
    with pytest.raises(records.RecordError, match=f"exactly one visible .* found {found}"):
        records.load_problem(path)


def test_load_problem_ignores_commented_out_block(repo: Path) -> None:
    path = write_problem(repo)
    (path / "RESULT.md").write_text(
        '<!--\n```toml\nstatus = "open"\n```\n-->\n```toml\nstatus = "partial"\n```\n'
    )
    assert records.load_problem(path).status == "partial"


def test_settled_claim_needs_a_check_and_a_reviewer(repo: Path) -> None:
    problem = records.load_problem(write_problem(repo, metadata='status = "disproved"'))
    errors = records.check_problem(repo, problem)
    assert any("needs a verify script or Lean theorems" in e for e in errors)
    assert any("needs reviewed_by" in e for e in errors)


def test_open_problem_needs_neither(repo: Path) -> None:
    problem = records.load_problem(write_problem(repo))
    assert records.check_problem(repo, problem) == []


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
    problem = settled(repo, **{"verify.py": source, "search.py": "", "helpers.py": ""})
    (problem.path / "lib").mkdir()
    (problem.path / "lib" / "search2.py").write_text("")
    errors = records.check_problem(repo, problem)
    assert len(errors) == 1, errors
    assert "verify scripts must re-check results without loading other code" in errors[0]


def test_verify_entry_must_exist_in_the_problem_folder(repo: Path) -> None:
    problem = records.load_problem(
        write_problem(
            repo,
            metadata='status = "open"\nverify = ["missing.py", "../escape.py", "data.json"]',
        )
    )
    errors = records.check_problem(repo, problem)
    assert any("missing.py does not exist" in e for e in errors)
    assert any("'../escape.py' must be a .py file in the problem folder" in e for e in errors)
    assert any("'data.json' must be a .py file in the problem folder" in e for e in errors)


def test_lean_module_must_exist_and_live_under_problems(repo: Path) -> None:
    missing = records.load_problem(
        write_problem(repo, "a", 'status = "open"\nlean_module = "ConjectureLab.Problems.A"')
    )
    outside = records.load_problem(write_problem(repo, "b", 'status = "open"\nlean_module = "Other.B"'))
    assert records.check_problem(repo, missing) == [
        "a: Lean module ConjectureLab.Problems.A has no source file"
    ]
    assert records.check_problem(repo, outside) == [
        "b: lean_module must live under ConjectureLab.Problems."
    ]


def test_run_verify_reports_failing_scripts(repo: Path) -> None:
    passing = settled(repo, **{"verify.py": "print('ok')\n"})
    assert records.run_verify(repo, passing) == []
    failing = records.load_problem(
        write_problem(
            repo,
            "broken",
            'status = "proved"\nverify = ["verify.py"]\nreviewed_by = "r"',
            {"verify.py": "import sys\nprint('counterexample is wrong')\nsys.exit(3)\n"},
        )
    )
    [error] = records.run_verify(repo, failing)
    assert error.startswith("broken: verify.py exited 3")
    assert "counterexample is wrong" in error


def fake_lake(root: Path, lines: list[str], returncode: int = 0) -> str:
    """A stand-in for `lake env lean` that prints canned audit lines."""
    script = root / "fake-lake"
    output = "\n".join(lines).replace("\\t", "\t")
    script.write_text(f"#!/bin/sh\ncat <<'EOF'\n{output}\nEOF\nexit {returncode}\n")
    script.chmod(0o755)
    return str(script)


def axioms_line(name: str, axioms: str = STANDARD) -> str:
    return f"conjecture-lab-axioms\\t{MODULE}\\t{MODULE}.{name}\\t{axioms}"


def lean_problem(root: Path, theorems: str = f'["{MODULE}.claim"]') -> records.Problem:
    return settled(
        root,
        extra=f'lean_module = "{MODULE}"\nlean_theorems = {theorems}',
        **{LEAN_FILE: "theorem claim : 1 = 1 := rfl\n"},
    )


def test_audit_lean_accepts_standard_axioms(repo: Path) -> None:
    lake = fake_lake(repo, [axioms_line("claim"), axioms_line("helper", "[]")])
    assert records.audit_lean(repo, [lean_problem(repo)], lake=lake) == []


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        ([axioms_line("claim", "[propext, sorryAx]")], f"{MODULE}.claim depends on sorryAx"),
        # Declarations the record does not list are audited too.
        (
            [axioms_line("claim"), axioms_line("helper", "[Lean.ofReduceBool]")],
            f"{MODULE}.helper depends on Lean.ofReduceBool",
        ),
        (
            [axioms_line("claim"), axioms_line("bad_ax", f"[{MODULE}.bad_ax]")],
            f"{MODULE}.bad_ax depends on {MODULE}.bad_ax",
        ),
        ([axioms_line("other")], f"{MODULE}.claim is not declared in {MODULE}"),
        ([f"conjecture-lab-missing\\t{MODULE}"], f"Lean reported no declarations in {MODULE}"),
    ],
)
def test_audit_lean_rejects_unsound_modules(repo: Path, lines: list[str], message: str) -> None:
    errors = records.audit_lean(repo, [lean_problem(repo)], lake=fake_lake(repo, lines))
    assert len(errors) == 1, errors
    assert message in errors[0]


def test_audit_lean_covers_settled_modules_without_listed_theorems(repo: Path) -> None:
    problem = lean_problem(repo, theorems="[]")
    lake = fake_lake(repo, [axioms_line("claim", "[sorryAx]")])
    assert records.audit_lean(repo, [problem], lake=lake) == [
        f"demo: {MODULE}.claim depends on sorryAx"
    ]


def test_audit_lean_reports_lean_failures(repo: Path) -> None:
    lake = fake_lake(repo, ["unknown module prefix 'ConjectureLab'"], returncode=1)
    [error] = records.audit_lean(repo, [lean_problem(repo)], lake=lake)
    assert "Lean failed on the axiom audit" in error
    assert "unknown module prefix" in error


def test_audit_lean_skips_unsettled_problems(repo: Path) -> None:
    path = write_problem(
        repo,
        metadata=f'status = "open"\nlean_module = "{MODULE}"\nlean_theorems = ["{MODULE}.claim"]',
    )
    lake = fake_lake(repo, ["should not run"], returncode=1)
    assert records.audit_lean(repo, [records.load_problem(path)], lake=lake) == []


def test_find_root_walks_up(repo: Path) -> None:
    nested = repo / "problems" / "x" / "y"
    nested.mkdir(parents=True)
    assert records.find_root(nested) == repo
    with pytest.raises(records.RecordError):
        records.find_root(repo.parent)
