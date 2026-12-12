# Result: Schur number S(2) = 4

Status, claim, checks, and review live in `status.toml` at the repo root.

**Status: open, pending a review receipt.** Every check below passes, but the 2026-12-03
review was done before review receipts existed, and it did not record a commit or the
models involved. Under the receipt rule (AGENTS.md) a reviewer on a different model than the
author, or a person, must re-review at a specific commit before this goes back to `proved`.
The claim to approve is "S(2) = 4: some 2-coloring of {1, …, 4} has no monochromatic
x + y = z, and no 2-coloring of {1, …, 5} does".

## Outcome

S(2) = 4. The coloring {1, 4} ↦ 0, {2, 3} ↦ 1 (`witness.json`) is Schur-free on {1, …, 4},
and every 2-coloring of {1, …, 5} has a monochromatic solution of x + y = z.

## How it was checked

Three independent checks, all run from the repo root:

1. **Search** (python-sat 1.9.dev25, CaDiCaL 1.5.3):
   `uv run python problems/schur_number_two/search.py --write` finds the witness for n = 4,
   reports n = 5 UNSAT, and writes `witness.json`.
2. **Independent re-check** (stdlib only, no solver, integers only):
   `uv run python problems/schur_number_two/verify.py` re-checks the recorded witness and
   enumerates all 32 colorings of {1, …, 5}. It exits 0. `uv run conjecture-lab check` also
   runs it on the controls in `controls/verify/`: two known-good records it must accept and
   seven known-bad ones it must reject (a monochromatic triple, a wrong value, a third color,
   float colors, a short coloring).
3. **Lean** (Lean v4.36.0, Mathlib v4.36.0): the statement is frozen as `Claim` in
   `ConjectureLab/Challenges/SchurNumberTwo.lean` (SHA-256 pinned in `status.toml`).
   `lake build` checks `ConjectureLab.Problems.SchurNumberTwo.schurNumber_two : Claim`, and
   the audit confirms its type is exactly that constant. Both finite facts are proved
   by kernel `decide`, with no `native_decide`. `uv run conjecture-lab audit-lean` confirms
   that every declaration in the module uses only `propext`, `Classical.choice`, and
   `Quot.sound`, and `lake env leanchecker ConjectureLab` replays the module in the kernel.

`uv run pytest problems/schur_number_two` cross-checks the SAT search against brute force for
n ≤ 7 and reproduces S(1) = 1 and S(3) = 13 from OEIS A045652.

## Review

No receipt yet (see the status note above). The earlier review, kept for the record:
reviewed on 2026-12-03 by a separate `independent-reviewer` agent that did none of the work.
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

2026-12-12: the new known-bad control `float_colors.json` showed that `verify.py` accepted
the colors 0.0 and 1.0, because `0.0 in range(2)` is true in Python. It now requires each
color to be an `int`. The recorded witness was never affected.
