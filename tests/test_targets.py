from __future__ import annotations

import datetime as dt
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest

from conjecture_lab import cli, manifest, records, review, scaffold, targets

ROOT = Path(__file__).resolve().parents[1]
ARGS = ["--title", "T", "--no-fetch"]
CLOSED = """\
[[target]]
id = "old_one"
source = "arXiv:2412.14933"
statement = "Conjecture 8.1"
what = "all of it."
closed_by = "Someone (2026)."
added = 2026-12-25
record = "first"
"""


@pytest.mark.parametrize(
    ("text", "wanted"),
    [
        ("arXiv:2412.14933v2", "arXiv:2412.14933"),
        ("https://arxiv.org/abs/2412.14933", "arXiv:2412.14933"),
        ("doi:10.48550/arXiv.2412.14933", "arXiv:2412.14933"),
        ("arXiv:cond-mat/9805146", "arXiv:cond-mat/9805146"),
        ("https://zenodo.org/records/25259903", "doi:10.5281/zenodo.25259903"),
        ("https://doi.org/10.5281/Zenodo.25259903.", "doi:10.5281/zenodo.25259903"),
        ("OEIS A108301", "OEIS:A108301"),
        ("https://oeis.org/A108301", "OEIS:A108301"),
        ("https://www.erdosproblems.com/629", "erdos:629"),
        ("https://www.example.org/list.html", "https://example.org/list.html"),
    ],
)
def test_one_source_has_one_form(text: str, wanted: str) -> None:
    assert targets.source_id(text) == wanted


@pytest.mark.parametrize("text", ["", "a paper by Smith", "arXiv:2412.14933 and arXiv:2412.14934"])
def test_a_source_that_cannot_be_compared_is_refused(text: str) -> None:
    with pytest.raises(targets.TargetError, match="cannot compare"):
        targets.source_id(text)


def test_statement_numbers_are_compared_whole() -> None:
    assert targets.same_statement("Conj. 3.10", "Conjecture 3.10")
    assert not targets.same_statement("Conjecture 3.1", "Conjecture 3.10")
    assert not targets.same_statement("Theorem 3.1", "Conjecture 3.1")


@pytest.fixture
def lab(repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A checkout with one folder from arXiv:2412.14933, made by `new`."""
    monkeypatch.chdir(repo)
    assert cli.main(["new", "first", *ARGS, "--source", "arXiv:2412.14933", "--statement", "Conjecture 8.1"]) == 0
    return repo


def new(slug: str, source: str, statement: str, *more: str) -> int:
    return cli.main(["new", slug, *ARGS, "--source", source, "--statement", statement, *more])


def test_the_same_circuit_problem_is_not_started_twice(lab: Path, capsys) -> None:
    """2026-12-13: small_arithmetic_circuits and small_arith_circuits, one paper, four minutes apart."""
    assert new("frist", "https://arxiv.org/abs/2412.14933v3", "Conj. 8.1") == 1
    assert "first is about Conjecture 8.1 of arXiv:2412.14933 too" in capsys.readouterr().err
    assert new("other", "arXiv:2412.14933", "Table 4") == 1
    assert '--differs first="why"' in capsys.readouterr().err
    assert not (lab / "problems/other").exists()
    assert new("other", "arXiv:2412.14933", "Table 4", "--differs", "first=sizes, not depth") == 0
    assert "- **Not the same as first:** sizes, not depth\n" in (lab / "problems/other/STATEMENT.md").read_text()
    assert new("third", "arXiv:2501.00001", "Table 4", "--differs", "first=x") == 1  # nothing in common
    assert new("third", "arXiv:2501.00001", "Table 4") == 0


def test_a_folder_made_before_there_were_sources_is_found_by_its_source_entry(lab: Path, capsys) -> None:
    path = lab / "problems/first/STATEMENT.md"
    problems = [replace(p, source=(), statement="") for p in manifest.load(lab)]
    manifest.write(lab, problems)
    path.write_text("# T\n\n- **Source:** Someone,\n  arXiv:2412.14933v1, p. 3\n- **Added:** x\n\nSee arXiv:2501.00001.\n")
    assert new("again", "arXiv:2412.14933", "Conjecture 8.1") == 1
    assert "first is from arXiv:2412.14933 too" in capsys.readouterr().err
    assert new("again", "arXiv:2501.00001", "Conjecture 8.1") == 0  # cited there, but not its source


def test_a_closed_target_is_only_reproduced_on_purpose(lab: Path, capsys) -> None:
    (lab / "excluded.toml").write_text(CLOSED.replace("2412.14933", "2501.00001"))
    assert new("closed", "arXiv:2501.00001", "Conjecture 8.1") == 1
    assert "closed (excluded.toml, old_one): all of it. Closed by Someone (2026)." in capsys.readouterr().err
    assert new("closed", "arXiv:2501.00001", "Conjecture 8.1", "--differs", "old_one=it is not") == 1
    assert new("near", "arXiv:2501.00001", "Conjecture 8.2") == 1
    assert new("near", "arXiv:2501.00001", "Conjecture 8.2", "--differs", "old_one=l = 5 only") == 0
    assert new("closed", "arXiv:2501.00001", "Conjecture 8.1", "--reproduces", "nope", "--differs", "near=x") == 1
    # `near` is now a folder from the same source too
    assert new("closed", "arXiv:2501.00001", "Conjecture 8.1", "--reproduces", "old_one", "--differs", "near=l = 6") == 0
    assert "a reproduction, on purpose" in (lab / "problems/closed/STATEMENT.md").read_text()


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (("added = 2026-12-25\n", ""), "`added` must be a non-empty date"),
        (("arXiv:2412.14933", "a paper"), "cannot compare the source"),
        (('"first"', '"gone"'), "names 'gone', which is no problem folder"),
        (("what", "why"), "unknown key `why`"),
        (("[[target]]", "[[targets]]"), "must hold [[target]] tables"),
        (("id =", "id"), "is not valid TOML"),
    ],
)
def test_a_broken_list_fails_the_check(lab: Path, change: tuple[str, str], message: str) -> None:
    (lab / "excluded.toml").write_text(CLOSED)
    problems = manifest.load(lab)
    assert targets.check(lab, problems) == []
    (lab / "excluded.toml").write_text(CLOSED.replace(*change))
    assert message in "\n".join(targets.check(lab, problems))
    (lab / "excluded.toml").write_text(CLOSED + CLOSED)
    assert "used twice" in "\n".join(targets.check(lab, problems))


def test_a_folder_on_another_branch_counts(lab: Path, capsys, tmp_path_factory) -> None:
    def git(*args: str, cwd: Path = lab) -> None:
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=cwd, check=True, capture_output=True)

    remote = tmp_path_factory.mktemp("remote")
    git("init", "-q", "--bare", "-b", "main", cwd=remote)
    git("init", "-q", "-b", "main")
    git("add", "-A")
    git("commit", "-qm", "main")
    git("remote", "add", "origin", str(remote))
    git("push", "-q", "origin", "main")
    git("checkout", "-qb", "fm/b-work")
    assert new("theirs", "arXiv:2501.00001", "Table 1") == 0
    git("add", "-A")
    git("commit", "-qm", "work")
    git("push", "-q", "origin", "fm/b-work")
    git("checkout", "-q", "main")
    capsys.readouterr()
    fetched = ["new", "mine", "--title", "T", "--source", "arXiv:2501.00001", "--statement", "Table 1"]
    assert cli.main(fetched) == 1
    assert "theirs (origin/fm/b-work) is from arXiv:2501.00001 too" in capsys.readouterr().err


# The limit on folders that wait for a review ------------------------------------------------


def waiting_folder(repo: Path, slug: str, file: str = "PROOF.md") -> None:
    scaffold.new_problem(repo, slug, slug)
    (repo / "problems" / slug / file).write_text("x")
    manifest.write(repo, [replace(p, status="partial") if p.slug == slug else p for p in manifest.load(repo)])


def test_no_new_folder_while_too_many_wait(repo: Path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(repo)
    for i in range(review.REVIEW_LIMIT):
        waiting_folder(repo, f"p{i}", "PROOF.md" if i % 2 else "novelty.toml")
    assert new("allowed", "arXiv:2501.00001", "Table 1") == 0
    waiting_folder(repo, "one_more")
    assert new("refused", "arXiv:2501.00002", "Table 1") == 1
    assert "11 folder(s) wait for a review by a different model (limit 10)" in capsys.readouterr().err
    assert not (repo / "problems/refused").exists()
    manifest.write(repo, [replace(p, reviewed_commit="0" * 40) if p.slug == "p0" else p for p in manifest.load(repo)])
    assert new("refused", "arXiv:2501.00002", "Table 1") == 0


def test_a_proof_names_its_lemma_check_and_a_review_its_commit(repo: Path) -> None:
    waiting_folder(repo, "demo")
    [problem] = manifest.load(repo)
    folder, commit = problem.path, "a" * 40

    def found(**fields: str) -> str:
        return "\n".join(records.check_proof_review(replace(problem, **fields)))

    assert "needs `lemma_check`" in found()
    assert found(lemma_check="pending") == ""
    assert "cannot count as reviewed yet" in found(lemma_check="pending", reviewed_commit=commit)
    assert "is not a script in the problem folder" in found(lemma_check="check_lemmas.py")
    assert "is not a script in the problem folder" in found(lemma_check="../demo/verify.py")
    (folder / "check_lemmas.py").write_text("")
    assert "is not run in CI" in found(lemma_check="check_lemmas.py")
    assert "is not run in CI" not in "\n".join(
        records.check_proof_review(replace(problem, lemma_check="check_lemmas.py", verify=("check_lemmas.py",)))
    )
    (folder / "test_problem.py").write_text("# check_lemmas is not run here\n")
    assert "is not run in CI" in found(lemma_check="check_lemmas.py")
    (folder / "test_problem.py").write_text("import check_lemmas\n")
    assert found(lemma_check="check_lemmas.py") == ""
    done = {"lemma_check": "check_lemmas.py", "reviewed_commit": commit}
    assert "does not name the reviewed_commit" in found(**done)
    assert "full 40-character" in found(**{**done, "reviewed_commit": "abc"})
    (folder / "RESULT.md").write_text(f"# R\n\n## Review\n\nBy D, at {commit}.\n\n## Dead ends\n")
    assert found(**done) == ""
    (folder / "PROOF.md").unlink()
    assert "has no PROOF.md, so drop `lemma_check`" in found(lemma_check="pending")


def test_a_reviewed_commit_is_a_commit_before_head_and_the_proof_is_the_one_read(repo: Path) -> None:
    waiting_folder(repo, "demo")

    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()

    def found(commit: str) -> str:
        [problem] = manifest.load(repo)
        return "\n".join(records.check_reviewed_commit(repo, replace(problem, reviewed_commit=commit)))

    assert found("") == ""
    assert "needs a git checkout" in found("0" * 40)
    git("init", "-q")
    git("config", "user.email", "t@example.com")
    git("config", "user.name", "t")
    git("commit", "-q", "--allow-empty", "-m", "before the proof")
    before = git("rev-parse", "HEAD")
    git("add", "-A")
    git("commit", "-qm", "a proof")
    read = git("rev-parse", "HEAD")
    assert found(read) == ""
    assert "is not in the reviewed commit" in found(before)
    assert "is not a commit of this checkout" in found("0" * 40)
    git("checkout", "-q", "-b", "side")
    git("commit", "-q", "--allow-empty", "-m", "elsewhere")
    side = git("rev-parse", "HEAD")
    git("checkout", "-q", "-")
    assert "is not an ancestor of HEAD" in found(side)
    proof = repo / "problems/demo/PROOF.md"
    proof.write_text("x\n\nA lemma added after the review.\n")
    assert "PROOF.md changed since the reviewed commit" in found(read)
    git("commit", "-qam", "a longer proof")
    assert "PROOF.md changed since the reviewed commit" in found(read)
    assert found(git("rev-parse", "HEAD")) == ""


def test_a_folder_set_back_to_open_still_waits(repo: Path) -> None:
    waiting_folder(repo, "demo")
    assert review.waiting(manifest.load(repo)) == ["demo"]
    manifest.write(repo, [replace(p, status="open") for p in manifest.load(repo)])
    assert review.waiting(manifest.load(repo)) == ["demo"]


def test_a_place_on_a_page_is_that_page() -> None:
    assert targets.source_id("https://example.org/list#thm3") == targets.source_id("http://www.example.org/list/")
    assert targets.source_id("https://Example.ORG/list") == "https://example.org/list"
    assert targets.source_id("https://example.org/List") != "https://example.org/list"


def test_the_repository_list_is_sound() -> None:
    problems = manifest.load(ROOT)
    assert targets.check(ROOT, problems) == []
    assert all(isinstance(c.added, dt.date) for c in targets.load_excluded(ROOT))
