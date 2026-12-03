# Result: Schur number S(2) = 4

```toml
status = "proved"
verify = ["verify.py"]
lean_module = "ConjectureLab.Problems.SchurNumberTwo"
lean_theorems = ["ConjectureLab.Problems.SchurNumberTwo.schurNumber_two"]
reviewed_by = "independent-reviewer agent (Claude Code), 2026-12-03"
```

## Outcome

S(2) = 4. The coloring {1, 4} ↦ 0, {2, 3} ↦ 1 (`witness.json`) is Schur-free on {1, …, 4},
and every 2-coloring of {1, …, 5} has a monochromatic solution of x + y = z.

## How it was checked

Three independent checks, all run from the repo root:

1. **Search** (python-sat 1.9.dev25, CaDiCaL 1.5.3):
   `uv run python problems/schur_number_two/search.py --write` finds the witness for n = 4,
   reports n = 5 UNSAT, and writes `witness.json`.
2. **Independent re-check** (stdlib only, no solver):
   `uv run python problems/schur_number_two/verify.py` re-checks the recorded witness and
   enumerates all 32 colorings of {1, …, 5}. It exits 0.
3. **Lean** (Lean v4.36.0, Mathlib v4.36.0): `lake build` checks
   `ConjectureLab.Problems.SchurNumberTwo.schurNumber_two`. Both finite facts are proved
   by kernel `decide`, with no `native_decide`. `uv run conjecture-lab audit-lean` confirms
   that every declaration in the module uses only `propext`, `Classical.choice`, and
   `Quot.sound`, and `lake env leanchecker ConjectureLab` replays the module in the kernel.

`uv run pytest problems/schur_number_two` cross-checks the SAT search against brute force for
n ≤ 7 and reproduces S(1) = 1 and S(3) = 13 from OEIS A045652.

## Review

Reviewed on 2026-12-03 by a separate `independent-reviewer` agent that did none of the work.
Its verdict was **approve**:

- The Lean statement matches STATEMENT.md. `SchurFree` ranges over all x, y, z, so x = y
  is allowed. The `+1` shift encodes {1, …, n}. `IsGreatest` is exactly "largest n".
- The reviewer re-ran the checks and saw the expected output: `verify.py` exits 0,
  16 problem tests pass, `lake build` and leanchecker pass, and the axioms are
  `[propext, Classical.choice, Quot.sound]`.
- `verify.py` is independent: stdlib brute force over ordered pairs, with no solver and no
  shared code.
- The cited values are consistent. The reviewer pointed out that the literature check named
  the sites but not how they were found; STATEMENT.md now says the pages were opened
  directly.

The review also found ways the repo's gates could be bypassed: the Lean text scan, dynamic
or subfolder imports in `verify.py`, and a metadata block hidden in an HTML comment. Those
were fixed in the tooling before this status was recorded.

## Dead ends

None. Kernel `decide` handled the 32-coloring enumeration quickly (the whole file builds in
about 30 seconds, most of it loading Mathlib), so `native_decide` was never needed.
