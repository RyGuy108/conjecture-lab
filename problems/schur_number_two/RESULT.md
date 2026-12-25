# Result: Schur number S(2) = 4

Status, claim, checks, and review live in `status.toml` at the repo root.

**Status: partial** (since 2026-12-23). The Lean proof of the frozen `Claim` checks and `verify.py`
passes; only the review is missing. A reproduction of a classical result; nothing new is claimed.
The work's model was never recorded, so no review can yet show that its reviewer used a different
model, and the repository requires that (or a person's review). Account D's review of 2026-12-22
and its receipt `reviews/schur_number_two/proved.toml` are kept for the record, but `status.toml`
no longer points to the receipt and it does not count. `proved` needs a review by a person, or by
a model confirmed to differ from the author's. The owner decided this on 2026-12-23. The 2026-12-03
review below was done before receipts existed and recorded neither a commit nor the models
involved, which is why the status was `open` between 2026-12-12 and 2026-12-22.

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

No review that counts yet (see the status note above). The two earlier reviews, kept for the
record:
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

### Review by account D, 2026-12-22

Reviewer: account D, model `claude-fable-5-2`. Commit reviewed:
`34a5006ac9f73f7a8d3bfbfa8f3566a817bd4b71`. Author: the pre-account pipeline work of 2026-12-03
to 2026-12-12; its model was not recorded, so I could not confirm from the record that it differs
from mine. That is the one thing in this review I could not check.

**Verdict: HOLDS.** S(2) = 4 as stated in the frozen `Claim`.

- **Statement against the challenge.** `SchurFree` quantifies over all x, y, z in `Fin n` with
  (x+1) + (y+1) = (z+1), so x = y is allowed, as in STATEMENT.md. Index i stands for the integer
  i + 1. `IsGreatest {n | ...} 4` says 4 is in the set and every member is at most 4, which is
  "the largest n". n = 0 is in the set (empty colouring) and does no harm. The witness
  `![0, 1, 1, 0]` is {1, 4}, {2, 3}, the colouring of `witness.json`.
- **Proof, step by step.** `schurFree_restrict`: `Fin.castLE` keeps the value of each index, so a
  monochromatic triple of the restriction is one of the original. `schurFree_witness` and
  `not_schurFree_five` are kernel `decide` over 4 and 5 indices. `schurNumber_two`: membership is
  the witness; for the bound, n > 4 gives 5 <= n and the restriction to `Fin 5` contradicts
  `not_schurFree_five`. No gap.
- **By hand.** Let 1 be red. 1 + 1 = 2 makes 2 blue, 2 + 2 = 4 makes 4 red, 1 + 4 = 5 makes 5
  blue, 1 + 3 = 4 makes 3 blue, and then 2 + 3 = 5 is all blue. For n = 4: red {1, 4} has sums
  2, 5, 8 and blue {2, 3} has sums 4, 5, 6, none in its own class.
- **Re-run at that commit.** `lake build` and `lake build ConjectureLabControls` (ok);
  `lake env leanchecker` on `ConjectureLab.Challenges.SchurNumberTwo` and
  `ConjectureLab.Problems.SchurNumberTwo` (exit 0 each, with the stack raised as CI does; the
  default macOS stack makes it crash); `conjecture-lab audit-lean` (4 modules, standard axioms
  only) and `audit-controls` (ok); `#print axioms schurNumber_two` gives `propext`,
  `Classical.choice`, `Quot.sound`; `verify.py` exits 0, accepts both good controls and rejects
  all seven bad ones; `pytest problems/schur_number_two`: 17 passed.
- **Separate checks.** `docs/review-d/schur_number_two_restated.lean` proves, from the repo's
  theorem, a restatement over the integers: for every n >= 5 every colouring c : N -> Bool has
  x, y >= 1 and z <= n with x + y = z in one colour, and a colouring exists with none for z <= 4
  (same three axioms). `docs/review-d/schur_number_two_check.py` works with colour classes as
  sets: exactly two Schur-free 2-colourings of {1..4} (the witness and its swap), none of {1..n}
  for n = 5..12.
- **Near misses of mine, all rejected by `verify.py`:** a colouring with 2 + 2 = 4 in one class,
  booleans as colours, n given as a string, a five-entry colouring with n = 4, a record with
  n = 5, nested lists, a bare list, a truncated file. The swapped witness is accepted, as it
  should be.
- **Prior art.** OEIS A045652 read on 2026-12-22: data 1, 4, 13, 44, 160, "largest number such
  that there is an n-coloring of the integers 1, ..., a(n) such that each color is sum-free",
  triples "perhaps not all distinct". Same value and convention. Nothing is claimed new.
- **Not checked.** The author's model (above). `make check` was not run as one command: the
  repo-wide `conjecture-lab check`, the full test suite and leanchecker on the other modules are
  left to CI on the pull request. Schur 1916 was not opened.

## Dead ends

None. Kernel `decide` handled the 32-coloring enumeration quickly (the whole file builds in
about 30 seconds, most of it loading Mathlib), so `native_decide` was never needed.

2026-12-12: the new known-bad control `float_colors.json` showed that `verify.py` accepted
the colors 0.0 and 1.0, because `0.0 in range(2)` is true in Python. It now requires each
color to be an `int`. The recorded witness was never affected.
