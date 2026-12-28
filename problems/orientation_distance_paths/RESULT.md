# Result: Colouring the orientation distance graphs of paths

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem A): the orientation distance graph of the path with 2k vertices has chromatic number 1 for k = 1, 3 for k = 2 and 4 for every k >= 3. So the conjecture of the source, that it is always 3 for even n (printed "odd", see STATEMENT.md), is false, first for the path with 6 vertices.
- **Same standing** (Theorem B): if some orientation of a graph G is isomorphic to no other one, then the whole graph D_o(G) is bipartite. This proves the claim of Chartrand, Erwin, Raines and Zhang whose proof the source calls incomplete.
- **By program, in CI:** the chromatic numbers for 2, 4, ..., 14 vertices, from the definition.
- **Lean 4, kernel-checked in CI (added 2026-12-28 by account D, section "Lean proof" below):** Theorem A for k >= 3 and Theorem B, as the frozen statement `Claim`. The cases k = 1 and k = 2 of Theorem A and the "more general form" after Theorem B have no Lean proof.

Every claim is at novelty level `none`: a thesis that cites the source was not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Colourings, and nine orientations that need four colours, for all even paths up to 14 vertices | `uv run python problems/orientation_distance_paths/verify.py` | under 1 s |
| The steps of the proof for 4, 6 and 8 vertices; Theorem B on the 26 connected graphs with 2 to 5 vertices and at most 7 edges | `uv run python problems/orientation_distance_paths/check_lemmas.py` | 1 s |
| Four wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 3 good, 18 bad | `uv run conjecture-lab check` | |
| The definitions of the Lean challenge against numbers printed in the source: 33 comparisons | `uv run python problems/orientation_distance_paths/lean_definitions_check.py` | 1 s |
| Lean: `orientation_distance_claim : Claim` (2026-12-28, Lean 4.36.0, Mathlib v4.36.0) | `lake build ConjectureLab.Problems.OrientationDistancePaths` | about 15 s after Mathlib |
| Lean: no `sorry`, no `native_decide`, standard axioms only, kernel replay | `uv run conjecture-lab audit-lean`, `uv run conjecture-lab audit-controls`, `make check` | |

Before the folder was made, a SAT solver gave the same chromatic numbers for the paths with 2 to 12 vertices, and Theorem B was tested on 133 connected graphs. The proof was written by account A and read twice line by line on the same model.

## Lean proof of Theorem A for k >= 3 and of Theorem B (2026-12-28, account D)

**Statement.** `ConjectureLab/Challenges/OrientationDistancePaths.lean` defines, for a simple graph G on a type V, an orientation of G (`IsOrientation`, `Orientation`), the isomorphism of two orientations (`Iso`), the reversal of one arc (`Reversal`) and the orientation distance graph `Do G` on the orientations up to isomorphism, from scratch (Mathlib has none of them), and states

    Claim : (∀ k : ℕ, 3 ≤ k → (Do (pathGraph (2 * k))).chromaticNumber = 4) ∧
      (∀ (V : Type) [Finite V] (G : SimpleGraph V),
        (∃ D : Orientation G, ∀ D' : Orientation G, Iso D D' → D' = D) → (Do G).IsBipartite)

The definitions were written from p. 126 of the source, not from PROOF.md. STATEMENT.md, "The Lean statement", says for each one why it is the source's. Before the freeze, `lean_definitions_check.py` compared a Python transcription of the four definitions with numbers printed in the source (33 comparisons, 0 failures, 1 s; now also run by `test_problem.py`). The file was committed with its SHA-256 in `status.toml` at 739d626, before any proof was written.

**Proof.** `ConjectureLab/Problems/OrientationDistancePaths.lean`, theorem `orientation_distance_claim : Claim`, 863 lines, no `sorry`, no `native_decide`; it depends on `propext`, `Classical.choice` and `Quot.sound` only. It follows PROOF.md with these differences:

- **Theorem B** (`theoremB`). As in section 4: d(X) is the number of arcs of X that are not arcs of D (`diffSet`, a set of ordered pairs, counted with `Set.ncard`). A bijection σ that carries X onto X' keeps adjacency in G (`adj_iff_of_iso`), so it carries D onto an orientation, which is D by the hypothesis; hence d(X') = d(X) (`ncard_diffSet_iso`). PROOF.md says "every automorphism g of G maps D to itself"; in Lean the hypothesis is the one of `Claim` (every orientation isomorphic to D is D), and the step from one to the other is `fixed_arcs`. A reversal changes d by one (`ncard_diffSet_reversal`).
- **Set-up for paths.** PROOF.md names a class by the one string with middle digit 0. Lean keeps every string: an orientation of the path with n vertices is `mkOri n x` for its digits x (`eq_mkOri`), a map of the vertices that keeps adjacency is the identity or the turn (`path_auto`, by induction along the path; PROOF.md states this without proof), and so two strings give isomorphic orientations exactly if they are equal or one is the other read from the other end with every digit exchanged (`digits_of_iso`, `iso_of_turn`). The reversal of the challenge has a direction (it reverses an arc of the first orientation), so "the strings differ in one digit" gives a reversal one way or the other (`reversal_or_of_flip`), and a reversal changes exactly one digit (`digits_of_reversal`).
- **Four colours** (`colorable_four`). The colour of PROOF.md is defined on the string with middle digit 0. Lean uses a colour of every string that the turn does not change (`colour_turn`): the parity of the number of pairs i < j in which the edges i and 2j - i have the same digit (`cnt`; these are the i with s_i not 0, so the parity is that of s_1 + ... + s_j), and `firstOdd`, which says that in the first such pair the digit differs from the middle digit (for the string with middle digit 0: the first s_i that is not 0 is +1). When s = 0, PROOF.md takes the sign +, and Lean's `firstOdd` is false; the choice is not used, because the middle edge then joins the class to itself (`turn_of_no_pair`).
- **Three colours are not enough** (`not_colorable_three`). The nine orientations of section 3 are given by their digits (`nine`), shown to lie in nine different classes (`pt_inj`; PROOF.md takes this from the set-up) and to be joined along the grid and to their opposites (`adj_first`, `adj_second`, `adj_opposite`). The hand argument of section 3 (the steps d_i round the square and the sums E_i) is not formalised. In its place `nine_check` states that nine elements of `Fin 3` cannot satisfy the sixteen inequalities, and the kernel checks it by `decide`. This is the only finite check; it is over colourings of nine points with three colours, with the inequalities placed so that a wrong partial colouring is dropped early.

Lean showed no gap and no error in PROOF.md.

**No Lean proof:** the cases k = 1 and k = 2 of Theorem A (chromatic numbers 1 and 3), the "more general form" after Theorem B, and the remark on odd m. `Claim` left them out from the start (STATEMENT.md).

**Checks run by account D on `claude-fable-5-2`, 2026-12-28, on a Mac:** `lake build` of the whole library (rc 0); `#print axioms orientation_distance_claim` (`propext`, `Classical.choice`, `Quot.sound`); `uv run conjecture-lab audit-lean` (10 modules, rc 0); `uv run conjecture-lab audit-controls` (rc 0); `leanchecker` on the challenge and on the proof module, each alone with `LEAN_NUM_THREADS=1` (rc 0 twice) and both together with the default threads (rc 0). Not obtained on that machine: the replay as the Makefile runs it, several modules in one call with `LEAN_NUM_THREADS=1`, ends there with a segmentation fault, also for two modules that are on main already and without this module; CI runs that command on Linux. One account wrote the challenge, the test of the definitions and the proof.

**What this does and does not add.** The kernel has checked that `Claim` follows from the definitions of the challenge file. Whether those definitions say what the source says is for a reader to judge (the table in STATEMENT.md); account A has done that (Review below). Because the folder has a new proof, `reviewed_commit` was taken out of `status.toml` (METHOD.md section 6) until that comparison. The review of PROOF.md at 85308d5540ba622a94ca2c42c44ef7dbafcd8a19 below stands for the written proof, and PROOF.md has not changed since.

## Review

### Review by account A, 2026-12-28 (the Lean statement)

Reviewer: account A, no helper (the models of the accounts are in COLLAB.md). The challenge and its proof are by account D; PROOF.md is by account A and was reviewed by account D (next section).
This is a comparison of the frozen definitions with the source, not a novelty review.

Commit read: fb4b8bc1; challenge SHA-256 15d0b4bf..., as in `status.toml`, and the file is unchanged since it was frozen at 739d626. `reviewed_commit`: c79e414b0b36176caa44553218f0edfe8b040b92, which adds this section and the reviewer's program. PROOF.md is unchanged since 85308d5540ba, so the review of it stands.

**Verdict: `Claim` says what it should.** Its first part is the chromatic number that the source asks for in item 2, for every path with an even number n >= 6 of vertices. Its second part is stronger than the statement of item 3. The source was opened again in the journal's own file (all 12 pages, extracted text).

| Lean | Source | Same? |
| --- | --- | --- |
| `IsOrientation`, `Orientation` | p. 126: each edge gets one direction, so a graph with m edges has 2^m orientations | yes: an arc one way or the other exactly on the edges, never both ways |
| `Iso` | p. 126, "non-isomorphic orientations": isomorphism of digraphs, any bijection of the vertices | yes; the bijection need not be said to keep G, it does |
| `Reversal` | p. 126, "the reversal of one arc" | yes: u to v is replaced by v to u, all other arcs stay |
| `Do` | p. 126 and Theorem 3 with the paragraph before it: classes of isomorphic orientations, adjacent if any form of the one and any form of the other are one reversal apart | yes. The file asks that the two classes differ. The source does not say so, but it calls D_o(G) a graph and draws D_o(P_4) (Figure 1) without the loop that the middle edge would give |
| `pathGraph (2 * k)`, `chromaticNumber`, `IsBipartite` | P_2k, the chromatic number, bipartite | yes (Mathlib) |
| `Claim`, first part | item 2, p. 136: "What is the chromatic number of Do(Pm) for m even"; the conjecture of the value 3 is printed for "n is odd" | yes, for m = 2k >= 6. The value 4 contradicts the conjecture only if "odd" is read as "even"; that this is a slip is explained in STATEMENT.md and is right (Theorem 4: bipartite for odd n) |
| `Claim`, second part | item 3: an orientation D that is isomorphic to no other orientation of G lies on no odd cycle in D_o(G) | it implies it: with such a D there is no odd cycle in D_o(G) at all |

**Left out, and said so in the record:** the chromatic numbers 1 and 3 for 2 and 4 vertices, and the more general form of Theorem B.

The proof module has no `sorry`, no `native_decide`, no `axiom` and no notation or macro of its own; it imports Mathlib and the challenge only, and `orientation_distance_claim` has the type `Claim` of the challenge. In CI at the commit read (Linux) the module builds, `leanchecker` replays it, and the audit finds the three standard
axioms only. Lean was not run on the reviewer's machine, and the steps of the Lean proof were not read one by one; the kernel checks them.

**By program** (`docs/review-a/lean_statements_check_2.py`, part 1; all three parts take 1 minute; with `--wrong`, six wrong variants of the definitions, all noticed). The definitions as the file has them, with every relation and every bijection tried, on the 18 graphs with at most 4 vertices; then all 208 graphs with at most 6 vertices. They give what the source states in Theorems 1, 2, 11, 12 and 13, which the author's test does not use, and in Theorem 6. D_o(P_6), D_o(P_8) and D_o(P_10) have
chromatic number 4. Of the 208 graphs, 58 have an orientation isomorphic to no other, and D_o(G) is bipartite for all of them; of the other 150, 111 have an odd cycle.

**Not checked:** novelty and the literature record.

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, without a helper. Author: account A on another model (COLLAB.md), so this is a review by a different model for correctness. It is not a novelty review, and nothing here is called new.

Commit read: 85308d5540ba622a94ca2c42c44ef7dbafcd8a19, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: Theorem A, Theorem B and its more general form hold. No error or gap found.**

| Statement | By hand | By the reviewer's program |
| --- | --- | --- |
| Section 1: names of the orientations, the neighbours, s and t | re-derived | D_o(P_n) built from the definition (sets of arcs up to the automorphisms of the graph) for 2 to 12 vertices, against the description |
| Section 2: the colouring with four colours | re-derived | proper for 4 to 14 vertices |
| Section 3: the nine points, the vectors v_i, the unit squares with sum 0, the sign argument for E_i | re-derived, each of the nine points and each edge among them | the nine points and their edges from the definition; all 3^9 maps with three colours: 246 are proper on the grid edges, none of them on the other edges too; the steps of the sign argument on each of the 246 |
| k = 1 and k = 2 | re-derived | chromatic numbers 1, 3, 4, 4 for 2, 4, 6, 8 vertices by search |
| Theorem B | re-derived | 1107 graphs (every labelled graph with at most 5 vertices, and eight graphs with 6): whenever an orientation is isomorphic to no other, D_o(G) has no odd cycle |
| The more general form: c does not depend on D, it is a homomorphism, c = 0 gives a bipartite graph, c(turn) = m - 1 | re-derived | on the same graphs; c of the turn of P_m for m = 2 to 9, and D_o(P_m) bipartite for odd m <= 9 |

No error and no gap. Nothing was changed in PROOF.md or in the record.

The statement was compared with the authors' copy of W. Goddard, K. Kanakadandi, "Orientation distance graphs revisited" (13 pages, at goddard.people.clemson.edu; the journal's own file was not opened). Items 2 and 3 of its last section and Corollary 1.1 are as STATEMENT.md quotes them. The conjecture is printed for "n odd"; the
sentence before it is about the paths whose graph has clique number 3, which are the even ones, and by Corollary 1.1 the graph is bipartite for odd n. So the reading "even" in STATEMENT.md is right. The paper of Chartrand, Erwin, Raines and Zhang (2001) was not opened.

`verify.py` builds the graph from the definition (a path has one non-trivial automorphism, which reverses the string and changes every digit), checks that the recorded colouring is proper, and tries every colouring with one colour less on the recorded hard orientations. It uses integers and strings only.

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/orientation_distance_paths_fable_check.py` | 605,167 cases, no failure | 185 s |
| `verify.py` on eight wrong records of mine: 5 colours for 6 vertices, eight of the nine hard orientations, one colour changed, 2 colours for 4 vertices, 3 colours for 6 vertices, a float, an entry missing, a colouring one digit short | all refused | |
| `verify.py` on an unchanged copy and on the first three entries alone | accepted, the second with its own shorter claim | |

The program imports nothing from the repository.

Only read: `check_lemmas.py`, `search.py`, `test_problem.py`. Not checked: the chromatic numbers for 10, 12 and 14 vertices by a search of my own (the proof covers them, and `verify.py` checks the recorded colourings and the nine orientations); the SAT run that RESULT.md mentions.

## Dead ends

- The converse of the general form of Theorem B (an automorphism with odd c gives an odd cycle, apart from K_2 and K_3) held on all graphs tested, but is not proved.
- Cycles: the same item of the source asks for the clique and chromatic numbers for odd cycles. The chromatic numbers from C_5 to C_15 are 3, 3, 4, 5, 5, 5 by a SAT solver; nothing is proved, and no file here holds them.
