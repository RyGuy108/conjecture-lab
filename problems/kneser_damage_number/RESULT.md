# Result: Damage number of Kneser graphs KG(n, k)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, not reviewed by a different model or a person** (PROOF.md, Theorem A): dmg(KG(n, k)) = 2 C(n-2, k-1) for all k >= 2 and n >= 2k+2. The signs of some polynomials in the proof are checked by computer algebra (`certificate.py`).
- **Written proof, same standing** (Theorem B): C(2k+1, k)/2 <= dmg(KG(2k+1, k)) <= 2 C(2k-1, k-1) for all k >= 2.
- **By program, in CI, from the definition of the game:** 5, 8, 10, ..., 24 for k = 2, n = 5..14, and 20, 30, 42, 56 for k = 3, n = 7..10.
- **Open here:** n = 2k+1 for k >= 4. For k = 2 the value is 5, one less than the upper bound; for k = 3 it is the upper bound 20; for k = 4 see "Off-CI".

If Theorem A holds, it answers the question of arXiv:2608.15226 for all n except n = 2k+1. It was not found in the places listed in STATEMENT.md. Those do not include Google Scholar, MathSciNet, zbMATH, Zenodo and the trackers, so every claim is at level `none`.

## How it was checked

Python 3.13, sympy, numpy as locked in `uv.lock`; all times on one cloud machine with 4 cores.

- `uv run python problems/kneser_damage_number/verify.py` (3 s): the values above. It rules out smaller closed families by a complete search, plays the cop's strategy against every move, and solves the Petersen graph through all damaged sets.
- `uv run python problems/kneser_damage_number/certificate.py` (8 s): 20 statements, all pass. They cover all k and n through free variables a, b, e >= 0.
- `uv run python problems/kneser_damage_number/check_lemmas.py` (6 s): 31 groups of tests from the definitions, all pass; the list is in PROOF.md, section 9.
- `uv run pytest problems/kneser_damage_number` (about 20 s): also 3 good and 18 bad controls, a comparison of the search with a run through all vertex sets of the Petersen graph, and a test that a weaker bound for β_i is noticed.
- One other agent of the same model read PROOF.md line by line, rederived the displayed formulas and tested them with its own scripts (all blocks for k <= 20, d <= 41 in exact arithmetic). It found no error in the results; its remarks, one missing sentence in Lemma 2 and some wording, are worked in.

## Off-CI

`offci/closed_family.cpp` (g++ -O3) searches for a closed family with at most B members in the case n < 3k.

| n, k | B | answer | nodes | time |
| --- | --- | --- | --- | --- |
| 7, 3 | 19 | none | 12324 | under 1 s |
| 8, 3 | 29 | none | 1662 | under 1 s |
| 9, 4 | 70 | exists | 16358 | under 1 s |
| 9, 4 | 69 | not finished | | stopped after about 25 CPU minutes |

An older version of this program, run by another session on 2026-12-26, reported that no family with 69 members exists for (9, 4), which would give dmg(KG(9, 4)) = 70. That run was not repeated here, so the value is not claimed.

## Review

Not reviewed by a different model. Steps to attack first: Lemma 2 (the cop position C and the two types), the images (5.4) to (5.7), the expansion (5.9) for i = k, and whether the cases in `certificate.py` cover all k and n.

## Dead ends

- One kernel term, M(j) = 0 except j = k-1, works for k <= 12 but fails on the component i = 3 for k >= 13 and n near 2k. Hence the kernel with the weights (4.3).
- For n = 2k+1 the semidefinite bound is weaker than the target: about 5.0, 17.97, 64.9 and 237.7 for k = 2, 3, 4, 5 against 6, 20, 70 and 252 (floating point, not certified).
- For n = 2k+1, let δ_F be the number of damaged neighbours of an undamaged vertex F. If Σ δ_F (δ_F - 2) >= 0, the target follows from the eigenvalues. We could not show the condition, and it fails for the Petersen graph.
- Also for n = 2k+1, the sets forced after one deviation of the cop do not reach the target (tried for k = 3..7).

## Next question

Is dmg(KG(2k+1, k)) = 2 C(2k-1, k-1) for all k >= 3?
