from __future__ import annotations

from pathlib import Path

from conjecture_lab import controls, lean

REPO = Path(__file__).resolve().parents[1]
CLAIM = "ConjectureLabControls.Challenge.Claim"
STANDARD = frozenset(lean.STANDARD_AXIOMS)


def test_repo_expectations_load() -> None:
    loaded, errors = controls.load_controls(REPO)
    assert errors == []
    modules = {t.module for t, _, _ in loaded}
    assert "ConjectureLabControls.Good" in modules
    for target, _, _ in loaded:
        path = REPO / "controls" / "lean" / Path(*target.module.split(".")).with_suffix(".lean")
        assert path.is_file(), path


def good_report() -> lean.Report:
    """What Lean reports for the real controls when the audit works."""
    m = "ConjectureLabControls"
    return lean.Report(
        axioms={
            f"{m}.Challenge": {CLAIM: frozenset()},
            f"{m}.Good": {f"{m}.Good.claim": STANDARD},
            f"{m}.UsesSorry": {f"{m}.UsesSorry.claim": frozenset({"sorryAx"})},
            f"{m}.HelperSorry": {
                f"{m}.HelperSorry.helper": frozenset({"sorryAx"}),
                f"{m}.HelperSorry.claim": frozenset({"sorryAx"}),
            },
            f"{m}.CustomAxiom": {
                f"{m}.CustomAxiom.cheat": frozenset({f"{m}.CustomAxiom.cheat"}),
                f"{m}.CustomAxiom.claim": frozenset({f"{m}.CustomAxiom.cheat"}),
            },
            f"{m}.NativeDecide": {f"{m}.NativeDecide.claim": frozenset({"Lean.ofReduceBool"})},
            f"{m}.WrongStatement": {f"{m}.WrongStatement.claim": STANDARD},
            f"{m}.ClaimNotProp": {f"{m}.ClaimNotProp.Claim": frozenset()},
        },
        types={
            f"{m}.{name}.claim": ("theorem", CLAIM)
            for name in ("Good", "UsesSorry", "HelperSorry", "CustomAxiom", "NativeDecide")
        }
        | {f"{m}.WrongStatement.claim": ("theorem", "-")},
        claims={CLAIM: "prop", f"{m}.ClaimNotProp.Claim": "not-prop"},
    )


def test_a_working_audit_passes_its_controls() -> None:
    loaded, _ = controls.load_controls(REPO)
    assert controls.judge(good_report(), loaded) == []


def test_a_broken_audit_fails_its_controls() -> None:
    loaded, _ = controls.load_controls(REPO)
    report = good_report()
    # An auditor that missed sorry in helpers and ignored statements would look like this.
    report.axioms["ConjectureLabControls.HelperSorry"]["ConjectureLabControls.HelperSorry.helper"] = STANDARD
    report.axioms["ConjectureLabControls.HelperSorry"]["ConjectureLabControls.HelperSorry.claim"] = STANDARD
    report.types["ConjectureLabControls.WrongStatement.claim"] = ("theorem", CLAIM)
    errors = controls.judge(report, loaded)
    assert len(errors) == 2
    assert all(e.startswith("negative control") for e in errors)


def test_expectations_need_both_kinds(tmp_path: Path) -> None:
    path = tmp_path / controls.EXPECTATIONS
    path.parent.mkdir(parents=True)
    path.write_text('[[control]]\nmodule = "A"\nexpect = "pass"\n')
    _, errors = controls.load_controls(tmp_path)
    assert errors == [f"{controls.EXPECTATIONS} needs at least one pass and one fail control"]


def test_control_modules_cover_every_expectation() -> None:
    from conjecture_lab import records

    listed = set(records.control_modules(REPO))
    loaded, _ = controls.load_controls(REPO)
    assert {t.module for t, _, _ in loaded} <= listed
    assert all(name.startswith("ConjectureLabControls.") for name in listed)
