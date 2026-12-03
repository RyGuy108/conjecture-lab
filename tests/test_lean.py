from __future__ import annotations

from conjecture_lab import lean


def test_audit_source_imports_each_module_and_lists_it() -> None:
    source = lean.audit_source(["ConjectureLab.Problems.A", "ConjectureLab.Problems.B"])
    assert source.startswith(
        "import ConjectureLab.Problems.A\nimport ConjectureLab.Problems.B\nimport Lean\n"
    )
    assert "[`ConjectureLab.Problems.A, `ConjectureLab.Problems.B]" in source
    assert "collectAxioms name" in source


def test_parse_audit() -> None:
    output = (
        "conjecture-lab-axioms\tM\tM.main\t[propext, Classical.choice, Quot.sound]\n"
        "conjecture-lab-axioms\tM\t_private.M.0.M.helper._proof_1\t[]\n"
        "AxiomAudit.lean:5:0: info: conjecture-lab-axioms\tM\tM.bad'\t[sorryAx]\n"
        "conjecture-lab-missing\tN\n"
    )
    assert lean.parse_audit(output) == {
        "M": {
            "M.main": frozenset({"propext", "Classical.choice", "Quot.sound"}),
            "_private.M.0.M.helper._proof_1": frozenset(),
            "M.bad'": frozenset({"sorryAx"}),
        }
    }
