from __future__ import annotations

from conjecture_lab import lean

M = "ConjectureLab.Problems.Demo"
CLAIM = "ConjectureLab.Challenges.Demo.Claim"
STANDARD = frozenset(lean.STANDARD_AXIOMS)


def test_audit_source_imports_each_module_and_lists_it() -> None:
    source = lean.audit_source(
        ["ConjectureLab.Problems.A", "ConjectureLab.Problems.B"], [f"{M}.claim"], [CLAIM]
    )
    assert source.startswith(
        "import ConjectureLab.Problems.A\nimport ConjectureLab.Problems.B\nimport Lean\n"
    )
    assert "([`ConjectureLab.Problems.A, `ConjectureLab.Problems.B] : List Lean.Name)" in source
    assert f"([`{M}.claim] : List Lean.Name)" in source
    assert f"([`{CLAIM}] : List Lean.Name)" in source
    assert "collectAxioms name" in source
    assert "MODULES" not in source and "THEOREMS" not in source and "CLAIMS" not in source


def test_audit_source_with_no_theorems() -> None:
    assert "([] : List Lean.Name)" in lean.audit_source([M])


def test_parse_audit() -> None:
    output = (
        "conjecture-lab-axioms\tM\tM.main\t[propext, Classical.choice, Quot.sound]\n"
        "conjecture-lab-axioms\tM\t_private.M.0.M.helper._proof_1\t[]\n"
        "AxiomAudit.lean:5:0: info: conjecture-lab-axioms\tM\tM.bad'\t[sorryAx]\n"
        "conjecture-lab-missing\tN\n"
        "conjecture-lab-type\tM.main\ttheorem\tC.Claim\n"
        "conjecture-lab-type\tM.other\tnot-a-theorem\t-\n"
        "conjecture-lab-claim\tC.Claim\tprop\n"
    )
    report = lean.parse_audit(output)
    assert report.axioms == {
        "M": {
            "M.main": frozenset({"propext", "Classical.choice", "Quot.sound"}),
            "_private.M.0.M.helper._proof_1": frozenset(),
            "M.bad'": frozenset({"sorryAx"}),
        }
    }
    assert report.types == {"M.main": ("theorem", "C.Claim"), "M.other": ("not-a-theorem", "-")}
    assert report.claims == {"C.Claim": "prop"}


def report(axioms: dict[str, frozenset[str]], ty: str = CLAIM, kind: str = "theorem") -> lean.Report:
    return lean.Report(
        axioms={M: axioms}, types={f"{M}.claim": (kind, ty)}, claims={CLAIM: "prop"}
    )


TARGET = lean.Target(label="demo", module=M, theorems=(f"{M}.claim",), claim=CLAIM)


def test_check_targets_accepts_a_clean_proof_of_the_claim() -> None:
    assert lean.check_targets(report({f"{M}.claim": STANDARD}), [TARGET]) == []


def test_check_targets_rejects_sorry_unless_allowed() -> None:
    r = report({f"{M}.claim": STANDARD | {"sorryAx"}})
    assert lean.check_targets(r, [TARGET]) == [f"demo: {M}.claim depends on sorryAx"]
    draft = lean.Target(label="demo", module=M, allow_sorry=True, claim=CLAIM)
    assert lean.check_targets(r, [draft]) == []


def test_a_listed_theorem_never_depends_on_sorry() -> None:
    r = report({f"{M}.claim": STANDARD | {"sorryAx"}, f"{M}.draft": STANDARD | {"sorryAx"}})
    listed = lean.Target(label="demo", module=M, allow_sorry=True, theorems=TARGET.theorems, claim=CLAIM)
    assert lean.check_targets(r, [listed]) == [
        f"demo: {M}.claim is listed in lean_theorems but depends on sorryAx"
    ]


def test_check_targets_never_allows_other_axioms() -> None:
    draft = lean.Target(label="demo", module=M, allow_sorry=True)
    r = report({f"{M}.x": frozenset({"Lean.ofReduceBool"}), f"{M}.y": frozenset({f"{M}.ax"})})
    assert lean.check_targets(r, [draft]) == [
        f"demo: {M}.x depends on Lean.ofReduceBool",
        f"demo: {M}.y depends on {M}.ax",
    ]


def test_check_targets_rejects_a_different_statement() -> None:
    errors = lean.check_targets(report({f"{M}.claim": STANDARD}, ty="-"), [TARGET])
    assert errors == [
        f"demo: {M}.claim states a statement other than a bare constant, not the frozen {CLAIM}"
    ]
    errors = lean.check_targets(report({f"{M}.claim": STANDARD}, ty="Other.Claim"), [TARGET])
    assert errors == [f"demo: {M}.claim states Other.Claim, not the frozen {CLAIM}"]


def test_check_targets_needs_a_theorem() -> None:
    errors = lean.check_targets(report({f"{M}.claim": STANDARD}, kind="not-a-theorem"), [TARGET])
    assert errors == [f"demo: {M}.claim is not a theorem (not-a-theorem)"]


def test_check_targets_reports_missing_declarations_and_modules() -> None:
    assert lean.check_targets(report({f"{M}.other": STANDARD}), [TARGET]) == [
        f"demo: {M}.claim is not declared in {M}"
    ]
    assert lean.check_targets(lean.Report(), [TARGET]) == [
        f"demo: Lean reported no declarations in {M}"
    ]


def test_check_targets_checks_the_claim_is_a_prop() -> None:
    challenge = lean.Target(label="c", module=M, claim=CLAIM, check_claim=True)
    r = report({CLAIM: STANDARD})
    assert lean.check_targets(r, [challenge]) == []
    r.claims[CLAIM] = "not-prop"
    assert lean.check_targets(r, [challenge]) == [f"c: {CLAIM} must be a definition of a Prop (not-prop)"]
