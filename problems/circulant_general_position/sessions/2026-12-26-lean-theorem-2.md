# Session: lean-theorem-2 (2026-12-26)

Problem: [General position sets of the circulant digraphs Circ(n, {1, ..., d})](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** a Lean 4 proof of `Claim` in `ConjectureLab/Challenges/CirculantGeneralPosition.lean`, that is of Theorem 2 of PROOF.md: gp(Circ(n, {1, ..., d})) = max(r, floor(d/r) + 1).
- **Hypotheses:** for all natural numbers n, d, q, r with 1 <= d, d < n, n = q d + r, 1 <= r <= d. The statement was frozen before the first proof attempt.
- **Why it matters:** the written proof of Theorem 2 would be checked by Lean's kernel, with the definitions of the challenge.
- **First experiment:** `Walk n d k x y` holds if and only if y = x + t for some natural number t with k <= t <= k d; from it the distance ceil(g/d) of Lemma 1.
- **Falsified if:** a step of PROOF.md that does not hold for the definitions of the challenge, or a pair (n, d) where `Claim` fails.
- **Stop when:** `Claim` is proved with no `sorry`, no `native_decide` and standard axioms only; or a needed fact is missing from Mathlib and would take long, which is then reported.
- **Changed since earlier attempts:** first attempt. The upper bound is planned without sorting the set: for a fixed x0 the residues of the gaps from x0 are distinct, and add up along the cycle.

## Outcome

`gp_circulant : Claim` is proved in `ConjectureLab/Problems/CirculantGeneralPosition.lean` (517 lines), with no `sorry` and standard axioms only. Reproduce: `lake build ConjectureLab.Problems.CirculantGeneralPosition`, `uv run conjecture-lab audit-lean`, `lake env leanchecker $(uv run conjecture-lab lean-modules)`. The route of the contract worked at the first attempt; no fact was missing from Mathlib. Differences from PROOF.md are listed in RESULT.md, "Lean proof of item 1".

## Next question

Does Theorem 1 of PROOF.md (all sets in general position, by their gap sequences) have a short Lean proof on top of `rr_add` and `rr_pair_eq`? Not needed for `Claim`.
