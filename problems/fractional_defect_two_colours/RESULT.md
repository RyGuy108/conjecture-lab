# Result: Two-colourings with fractional defect: outerplanar graphs and rook's graphs

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 1): D(G, 2) < 2 for every outerplanar graph G. This is Conjecture 1 of arXiv:1702.01442.
- **Written proof, same standing** (Theorem 2): D(K_m [] K_n, 2) < (m + n)/2 - 1 for all odd m, n >= 3 with mn > 9. This is Conjecture 3(b).
- **By program, in CI:** Theorem 1 for all outerplanar graphs with at most 10 vertices, from the 2,055 triangulated polygons, and Theorem 2 for all boards up to 11 x 11, with explicit boards in result.json.
- **Lean 4, kernel-checked in CI (added 2026-12-28 by account D, section "Lean proof" below):** Theorem 1 and Theorem 2, as the frozen statement `Claim`, Theorem 2 with the bound of the source, ceil(m/2) + ceil(n/2) - 2. Lemma 5 of PROOF.md has no Lean proof; Theorem 2 is proved in Lean by explicit matrices.

Not treated: Conjectures 3(a) and 4 of the source. Every claim is at novelty level `none`: the page on Conjecture 1 at mathdb.com and other places were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Both finite ranges | `uv run python problems/fractional_defect_two_colours/verify.py` | 1 s |
| Lemmas from the definitions: all connected outerplanar graphs with at most 5 vertices, 400 random ones with 6 to 14, boards | `uv run python problems/fractional_defect_two_colours/check_lemmas.py` | 1 s |
| Three wrong variants of the lemmas, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 2 good, 17 bad, one of them a board whose largest defect is exactly the bound | `uv run conjecture-lab check` | |
| The definitions of the Lean challenge against the source and against a planarity test: 25 comparisons | `uv run python problems/fractional_defect_two_colours/lean_definitions_check.py` | 5 s |
| Lean: `fractional_defect_claim : Claim` (2026-12-28, Lean 4.36.0, Mathlib v4.36.0) | `lake build ConjectureLab.Problems.FractionalDefectTwoColours` | about 15 s after Mathlib |
| Lean: no `sorry`, no `native_decide`, standard axioms only, kernel replay | `uv run conjecture-lab audit-lean`, `uv run conjecture-lab audit-controls`, `make check` | |

The proof was written and re-derived line by line by account A, on one model. Before the folder was made, separate code tested the colouring on 1,500 random outerplanar graphs with up to 45 vertices.

## Lean proof of Theorems 1 and 2 (2026-12-28, account D)

**Statement.** `ConjectureLab/Challenges/FractionalDefectTwoColours.lean` defines, from section 2 of the source (p. 3), a colouring with k colours (`Colouring V k`: non-negative usages with sum 1 on each vertex), the defect of a vertex (`defect`, equation (1) of the source) and `D G k`, the infimum over all colourings of the supremum of the defects; and `Outerplanar G`: the vertices can be numbered 0, ..., n - 1 so that no two edges cross. It states

    Claim : (∀ (V : Type) [Fintype V] (G : SimpleGraph V), Outerplanar G → D G 2 < 2) ∧
      (∀ m n : ℕ, 3 ≤ m → 3 ≤ n → Odd (m * n) → 9 < m * n →
        D (completeGraph (Fin m) □ completeGraph (Fin n)) 2 < ⌈(m : ℝ) / 2⌉₊ + ⌈(n : ℝ) / 2⌉₊ - 2)

STATEMENT.md, "The Lean statement", says for each definition why it is the source's. Before the freeze, `lean_definitions_check.py` compared a Python transcription of the definitions with the source and, for `Outerplanar`, with a planarity test on all 208 graphs with at most 6 vertices (25 comparisons, 0 failures, 5 s; now also run by `test_problem.py`). The file was committed with its SHA-256 in `status.toml` at 64e48c8, before any proof was written.

Two points on the statement. The source does not define "outerplanar"; `Outerplanar` is the form with the vertices on a circle that PROOF.md uses, and that it is the same as a plane drawing with every vertex on the outer face is not proved in Lean. And `D` is an infimum, where the source has a minimum; the proof module shows that the infimum is attained (`D_attained`, by compactness, as the source says) and that for a graph with a vertex `D G 2 < b` holds exactly if some colouring has all its defects below b (`D_two_lt_iff`). These two theorems are not part of `Claim`.

**Proof.** `ConjectureLab/Problems/FractionalDefectTwoColours.lean`, theorem `fractional_defect_claim : Claim`, 1119 lines, no `sorry`, no `native_decide`, no `decide`; it depends on `propext`, `Classical.choice` and `Quot.sound` only.

*Theorem 1* (`outerplanar_part`) follows section 1 of PROOF.md, with these differences:

- PROOF.md treats a connected graph and says that a defect is computed inside a component. Lean adds the path 0, 1, ..., n - 1 through the numbering to the graph instead. This adds no crossing, makes the graph connected, and cannot lower a defect of the colouring that is built. The layers are the distances from vertex 0 in the larger graph (`layered_dist`); the lemmas use only four properties of the layers (`Layered`).
- Lemma 1 (`lemma1`) is proved by induction on the layer of x, through a parent of x, in place of "a path from x to 0 passes through a or b".
- Lemma 2 is `upper_unique`, `lower_unique`, `child_lt_upper`, `lower_lt_child`. Lemma 3 is `lemma3`. Lean shows that the two statements on children, and Lemma 3, need of w only that it lies in the layer of v above v, not that w is a neighbour of v, and that Lemma 3 does not need the lower neighbour u. PROOF.md states them with these hypotheses, which hold where they are used.
- The order `<<` is not turned into a rank. `code y = key(y) n + y` is smaller for the earlier vertex (`code_lt_of_key_lt`, `code_lt_of_key_le`), and s(y) = K^code(y) / (4 n K^(n^2)) with K = 2n + 2 and n the number of vertices, in place of K = 2D + 2 and the largest degree D in (2). The estimate (3) becomes: defect of a full vertex at most 2 - s(w)(1 - 2n/K) < 2, and at most 3/2 for the others (`defect_lt_two`).

*Theorem 2* (`rook_part`) does not follow section 2 of PROOF.md. Property P(m, n) and Lemma 5, whose proof ends with "they survive for small e > 0", are not formalised. Lean uses explicit matrices: the 3 x 5 matrix of Lemma 4 (`B`; its largest defect 206/69 is `rdef_B_le`), followed by b pairs of columns (1, 1 - e, 0) and (0, e, 1) with e = 1/(1000 (b + 1)) (`A`, `good_A`), and then pairs of rows y and 1 - y, where y is 1 on the first three columns of B and on the first column of each pair (`addRows`, `good_addRows`, `exists_good`). In the row step nothing is perturbed, and only conditions on the columns are carried along (`Good`). `D_lt_of_matrix` turns a matrix into a colouring of K_m [] K_n, and the transposed matrix gives the boards with three columns. The added columns put the entry near 1 in the first and second row, which are the balanced rows of the 3 x 5 matrix; this agrees with the correction in the review below (PROOF.md says "row 2 and row 3" in the proof of Lemma 4).

Apart from that known sentence, Lean showed no gap and no error in PROOF.md; for section 2 it could not, since the Lean proof takes another route there.

**No Lean proof:** Lemma 5 and property P(m, n) of PROOF.md; the remark after the proof of Theorem 1 that the bound (3) comes arbitrarily close to 2; that `Outerplanar` is outerplanarity in the usual sense.

**Who did what.** Account D on `claude-fable-5-2` wrote the challenge, the test of the definitions, and the proof of Theorem 1 and of the two theorems on the infimum. The proof of Theorem 2 was written by one helper on the same model from D's plan (the matrices above, which D had checked with exact fractions for all boards up to 15 x 17); D read its statements and ran the checks.

**Checks run by account D, 2026-12-28, on a Mac:** `lake build` of the module (rc 0); `#print axioms fractional_defect_claim` (`propext`, `Classical.choice`, `Quot.sound`); `uv run conjecture-lab audit-lean` and `audit-controls` (rc 0); `leanchecker` on the challenge and on the proof module, each alone with `LEAN_NUM_THREADS=1` (rc 0 twice) and both together with the default threads (rc 0). The replay as the Makefile runs it (several modules in one call with one thread) ends with a segmentation fault on that machine, also for modules that are on main already; CI runs that command on Linux.

**What this does and does not add.** The kernel has checked that `Claim` follows from the definitions of the challenge file. Whether those definitions say what the source says is for a reader to judge (the table in STATEMENT.md); account A has done that (Review below). Because the folder has a new proof, `reviewed_commit` was taken out of `status.toml` (METHOD.md section 6) until that comparison. The review of PROOF.md at 85308d5540ba622a94ca2c42c44ef7dbafcd8a19 below stands for the written proof, and PROOF.md has not changed since.

## Review

**PROOF.md changed after the reviews below (2026-12-28, account A), and the change was reviewed by account D on the same day (next paragraph):** Lemma 4 names rows 1 and 2 as the balanced ones and says which program checks what, section 1 says why the circle form is outerplanarity, and section 4 says what each program checks. No statement changed.

**Review of this change by account D, 2026-12-28.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model. The review is for correctness only and does not judge novelty. Commit read: `7a880ba7c768c476a9b206aa7e4e5e9e298f8b5b`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Lemma 4: the row sums 144, 178, 138 and the column sums 70, 70, 70, 84, 166 were computed again by hand and by program; rows 1 and 2 are at the distances 28.5/69 and 5.5/69 from 5/2 and row 3 at exactly 1/2, so rows 1 and 2 are the balanced ones, the first four columns are balanced, and (b) holds for every row and column. This is what (c) asks for with m = 3 and n = 5. What the text says about the programs was compared with them: check_lemmas.py has the defect 206/69 and the property P(3, 5) of this board, and the first board of result.json is the board of Lemma 4. Section 1, the sentence in brackets on the two forms of outerplanarity: a standard fact, only read. Program: `docs/review-d/proof_wording_fable_checks.py`, which imports nothing from this folder (`uv run python docs/review-d/proof_wording_fable_checks.py`, exit 0).

### Review by account A, 2026-12-28 (the Lean statement)

Reviewer: account A, no helper (the models of the accounts are in COLLAB.md). The challenge and its proof are by account D; PROOF.md is by account A and was reviewed by account D (next section).
This is a comparison of the frozen definitions with the source, not a novelty review.

Commit read: fb4b8bc1; challenge SHA-256 be866fc2..., as in `status.toml`, and the file is unchanged since it was frozen at 64e48c8. `reviewed_commit`: c79e414b0b36176caa44553218f0edfe8b040b92, which adds this section and the reviewer's program. PROOF.md is unchanged since 85308d5540ba, so the review of it stands.

**Verdict: `Claim` is Conjecture 1 and Conjecture 3(b) of the source, both in full.** The source was opened again (arXiv:1702.01442v2, all 18 pages, extracted text).

| Lean | Source | Same? |
| --- | --- | --- |
| `Colouring V k` | p. 3: f_j(v) nonnegative with sum 1 over j, for every vertex | yes |
| `defect` | p. 3, equation (1): the sum over the neighbours w and the colours j of min(f_j(v), f_j(w)) | yes; the sum over all w with 0 for the others is the same |
| `D` | p. 3: the least value of max_v df(v) over all colourings, called D(G, k) | yes. The file has an infimum; the source says why the least value exists, and the proof module proves it (`D_attained`). For no vertex the file gives 0, where the source says nothing; `Claim` is true there and nothing rests on it |
| `Outerplanar` | not defined in the source | the usual meaning, in the form "vertices on a circle, no two edges cross". That this is outerplanarity is a textbook fact, and has no Lean proof |
| `completeGraph (Fin m) [] completeGraph (Fin n)` | p. 13 and 14: the Cartesian product, the rook's graph | yes |
| `Claim`, first part | Conjecture 1, p. 6: "D(G, 2) < 2 for any outerplanar graph G" | yes, for finite graphs, connected or not |
| `Claim`, second part | Conjecture 3(b), p. 16: "If m >= 3, n >= 3, and mn is odd and greater than 9, then D(K_m [] K_n, 2) < ceil(m/2) + ceil(n/2) - 2" | yes, word for word. For odd m and n the bound is (m + n)/2 - 1, as STATEMENT.md has it. 3 x 3 is rightly left out: the value there is 2, not below 2 (Lemma 9) |

**Left out, and said so in the record:** Conjectures 3(a) and 4 of the source, and Lemma 5 of PROOF.md, which the Lean proof does not use.

The proof module has no `sorry`, no `native_decide`, no `axiom` and no notation or macro of its own; it imports Mathlib and the challenge only, and `fractional_defect_claim` has the type `Claim` of the challenge. In CI at the commit read (Linux) the module builds, `leanchecker` replays it, and the audit finds the three standard
axioms only. Lean was not run on the reviewer's machine, and the steps of the Lean proof were not read one by one; the kernel checks them.

**By program** (`docs/review-a/lean_statements_check_2.py`, part 2; all three parts take 1 minute; with `--wrong`, six wrong variants of the definitions, all noticed). D(G, 2) computed exactly, as the least of one linear program for each order of the vertices, with fractions; the best colouring goes back into the definition of the defect. The values are those of Propositions 1, 2, 3 and 7, of Lemma 9 and of the Hajos graph; the author's test tried colourings on a grid. `Outerplanar` agrees with
"no K_4 minor and no K_2,3 minor" on all 208 graphs with at most 6 vertices (122 are outerplanar). D(G, 2) is at most 4/3 for every triangulated polygon with 3 to 7 vertices. The matrices of the source for 3 x 5, 3 x 7 and 3 x 9 have the printed defects, below the bound.

**Not checked:** novelty and the literature record. Not run here: `lean_definitions_check.py` of this folder, which needs networkx (CI runs it).

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model that read the proof on its own and wrote the test program; I then re-derived every step myself and checked each of its findings. Author:
account A on another model (COLLAB.md), so this is a review by a different model for correctness. It is not a novelty review, and nothing here is called new.

Commit read: 85308d5540ba622a94ca2c42c44ef7dbafcd8a19, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: Theorems 1 and 2 hold, and so do Lemmas 1 to 5 as stated. One sentence in the proof of Lemma 4 is wrong (error 1 below); the lemma does not depend on it.**

| Statement | By hand | By the reviewer's program |
| --- | --- | --- |
| (1), the two overlap formulas, (2) | re-derived | every edge of every graph tested |
| Lemma 1, Lemma 2 | re-derived | all 86,357 connected graphs of non-crossing chords on at most 8 points, and 2,374 random ones with 9 to 40 vertices |
| Lemma 3 (order of the vertices, ties) | re-derived: key(w) > v; no child of w lies strictly between v and a child x of v with v < x < w; if key(x) = key(w), then x < w decides, and this happens when x is a child of both | 40,789 full vertices; 8,178 ties key(x) = key(w), all with x < w |
| Theorem 1, the bound 3/2 and (3) (small weights) | re-derived: s(v), s(x) <= s(w)/K needs only rk < rk(w); b <= D - 2; 1 + 2b < K | the defects from the definition with exact fractions; (3) at every full vertex |
| Lemma 4 | recomputed: row sums 144, 178, 138 and column sums 70, 70, 70, 84, 166 over 69, largest defect 206/69 | the same, from the definition |
| Lemma 5 (the four new defects, (b), (c), the change by e) | re-derived | 5,032 applications, each with the defects of the new board from the definition |
| Theorem 2 | re-derived | boards with property P built for all odd 3 <= m <= 13 and 5 <= n <= 13 |

**Errors and gaps.** Nothing was changed in PROOF.md.

1. PROOF.md, section 2, proof of Lemma 4: "So row 2 and row 3 are balanced" is wrong. Row 3 has the sum 138/69 = 2, at distance exactly 1/2 from 5/2, so it is not balanced. Rows 1 and 2 are (distances 28.5/69 and
   5.5/69). Lemma 4 is still true: (c) asks for two balanced rows, and nothing later uses row 3. The sentence should name rows 1 and 2.
2. The same proof says "A finite computation (verify.py)", section 4 says that Lemma 4 is in `verify.py`, and `claims.toml` says of the 3 x 5 board "which verify.py checks". `verify.py` checks part (a) for this board, that every
   defect is below 3. The value 206/69 and parts (b) and (c) are checked by `check_lemmas.py`, and the sums by the proof itself.
3. Section 1 takes as the definition of outerplanar that the vertices can be put on a circle with non-crossing chords as edges. This is the usual equivalent form (add edges until the outer face is a cycle through all vertices); it is used without a
   reference. I did not check it beyond this remark.
4. STATEMENT.md, "What is known", leaves out a sentence of the source that bears on Theorem 2: after Lemma 10 (p. 15) the source says, without proof, that its 3 x 5 colouring "can be extended" to give
   D(K_3 [] K_n, 2) <= n/2 + 11/26 for odd n >= 5. That is below (3 + n)/2 - 1 = n/2 + 1/2, so it is the case m = 3 of Conjecture 3(b). Also, the "values for small rook's graphs" of the source are upper bounds (38/13, 42/11, 14/3). I did
   not edit the record.

The statement was compared with the source, arXiv:1702.01442v2, which I opened on 2026-12-27: the definition of the defect, D(G, k), Conjecture 1 (p. 6) and Conjecture 3(b) (p. 16) are as in STATEMENT.md and PROOF.md.

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/fractional_defect_two_colours_fable_check.py 8 13` | 0 failures | 204 s |
| `verify.py` on six wrong records (an entry 28 changed to 69, an entry 4 to 0, 2054 polygons, `board_to` 13, denominator 70, an entry 1.0) | each refused | |

The program imports nothing from the folder. It first checks its reading of the definition on the source's own examples (the board of Lemma 10 with defect 38/13, the fans).

Only read: `check_lemmas.py`, `search.py`. Not checked: the theorem on ordinary colourings that the source cites, which the proof does not use; H. Xu's thesis and the page on mathdb.com, neither opened; outerplanar graphs with more than 8
vertices other than the random ones; boards beyond 13 x 13 other than by the proof.

## Dead ends

- Conjecture 3(a), the value (m + n - 3)/2 for m + n odd: plain averaging gives a lower bound that is too small by almost 1/2. A local search over boards up to 8 x 5 found no counterexample.
