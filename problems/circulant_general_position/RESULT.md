# Result: General position sets of the circulant digraphs Circ(n, {1, ..., d})

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

n > d >= 1 and n = qd + r with 1 <= r <= d. Definitions are in STATEMENT.md, proofs in PROOF.md.

1. **The conjecture of arXiv:2604.15909, Section 3.1, by a written proof:** gp(Circ(n, {1, ..., d})) = max(r, floor(d/r) + 1) for all n and d. The lower bound and the case r = 1 are the source's.
2. **All sets in general position** (Theorem 1). Take the gaps between neighbouring elements around the circle and their residues mod d in {1, ..., d}. The set is in general position if and only if the residues sum to r, or sum to r + d with every one at least r.
3. **Their number** (Theorem 3): s a_s = n [C(r−1, s−1) C(q+s−1, s−1) + C(d+r−sr+s−1, s−1) C(q+s−2, s−1)] for the number a_s of sets with s >= 2 vertices.
4. **The maximal ones** (Theorem 4): their sizes are r and every s with (r+d)/(2r−1) <= s <= (r+d)/r if r >= 2, and d + 1 only if r = 1.
5. **Not unimodal in general.** Computed from the formula in 3: the numbers a_s are unimodal for every d < n <= 54, and not for (n, d) = (55, 44).

Item 1 also has a Lean 4 proof ("Lean proof of item 1" below). Items 2 to 5 have no Lean proof. Account D reviewed the written proof for correctness on another model and found no error (Review below); the Lean statement was written by account D, and account A compared it with the source (Review below).

**On novelty.** Every claim has level `none`. No earlier proof was found, but several sources were not read (STATEMENT.md). The proof is one page, so someone may well have it.

## How it was checked

Python 3.13 on a shared cloud machine, 2026-12-26.

| What | Command | Time | Where |
| --- | --- | --- | --- |
| Items 1, 3 and 4 for all d < n <= 22 (231 pairs), from the definition | `uv run python problems/circulant_general_position/verify.py` | 3 s | CI |
| Controls: 2 good, 14 bad | `uv run conjecture-lab check` | | CI |
| Each numbered statement of PROOF.md from the definitions: all sets for n <= 11, distances for n <= 22, about 9,600 random or near-miss sets for n <= 60; item 5 | `python3 problems/circulant_general_position/check_lemmas.py` | 3 s | CI (through pytest) |
| Ten wrong variants of the statements, all noticed | `python3 problems/circulant_general_position/check_lemmas.py --self-test` | 10 s | CI (through pytest) |
| The record, by another way of counting | `uv run python problems/circulant_general_position/search.py` | 25 s | off-CI; n <= 14 in CI |

| Item 1 in Lean 4: `gp_circulant : Claim`, build, kernel replay, axiom audit | `lake build && lake env leanchecker $(uv run conjecture-lab lean-modules) && uv run conjecture-lab audit-lean` | 5 s for the module once Mathlib is built | CI |

- search.py uses the distance formula ceil(g/d) and builds the sets level by level. verify.py uses breadth-first search in the digraph and a depth-first count. Both were written by one author.
- Before this folder, two other programs of the same account (not kept here) gave the same general position number for d <= 12, n <= 34 (330 pairs), and the same counts and maximal sizes for n <= 19.

## Lean proof of item 1 (2026-12-27, account D)

**Statement.** `ConjectureLab/Challenges/CirculantGeneralPosition.lean` defines the arcs, walks, distance, "on a shortest path", sets in general position and `gp n d` from scratch (Mathlib has none of them for digraphs) and states

    Claim : ∀ n d q r : ℕ, 1 ≤ d → d < n → n = q * d + r → 1 ≤ r → r ≤ d → gp n d = max r (d / r + 1).

STATEMENT.md, "The Lean statement", says for each definition why it is the one of the source. The file was committed with its SHA-256 in `status.toml` at afd0722, before any proof was written.

**Proof.** `ConjectureLab/Problems/CirculantGeneralPosition.lean`, theorem `gp_circulant : Claim`, 517 lines, no `sorry`, no `native_decide`, no `decide` on a finite search; it depends on `propext`, `Classical.choice` and `Quot.sound` only. It follows PROOF.md with these differences:

- c(g) is written `cq d g + 1` with `cq d g = (g − 1) / d`, and ρ(g) is `rho d g = (g − 1) % d + 1`, so no ceiling is needed.
- A walk with k arcs from x to y exists exactly if y = x + t for some k ≤ t ≤ k d (`walk_exists_sum`, `walk_of_sum`); from this Lemma 1 (`dist_eq`).
- Upper bound (`card_le`): Theorem 1 of PROOF.md (the description of all sets in general position by their gap sequences) is not formalised. Instead, for a set S in general position and a fixed x0 in S: ρ(x, z) = ρ(x, y) + ρ(y, z) when going up from x one meets y before z (`rr_add`, Lemma 2 of PROOF.md); ρ(x, y) + ρ(y, x) is r or r + d (`rr_add_rr`) and is the same for all pairs of S (`rr_pair_eq`); the values ρ(x0, y) are distinct; if all sums are r they lie in 1..r−1, and if all are r + d they lie in r..d and differ pairwise by at least r. This is the counting of Theorem 2 without sorting the set.
- Lower bound: one lemma `image_gp` for a set of natural numbers below n whose upward gaps are at most d and whose downward gaps all have the same c; applied to {0, r, ..., floor(d/r) r} (`multiples_gp`) and {0, ..., r − 1} (`initial_gp`). Lemma 3 of PROOF.md is not needed: only the necessary condition c(a) + c(b) ≤ c(g) for "w on a shortest path from u to v" is used.

The proof was written by account D on `claude-fable-5-2` with one helper on the same model; D then ran the build, `#print axioms`, `conjecture-lab audit-lean` (8 modules, rc 0) and `leanchecker` on both modules (rc 0).

**What this does and does not add.** The kernel has checked that `Claim` follows from the definitions of the challenge file. Whether those definitions say what the source says is for a reader to judge (the table in STATEMENT.md); account A has done that (Review below). The review of PROOF.md at fab268d below stands, and PROOF.md has not changed since.

**Earlier solutions, searched again on 2026-12-27 before this work:** none found (STATEMENT.md, Searches).

## Review

### Review by account A, 2026-12-27 (the Lean statement of item 1)

Reviewer: account A, no helper (the models of the accounts are in COLLAB.md). The challenge and its proof are by account D on `claude-fable-5-2`; PROOF.md is by account A and was reviewed by account D (next section).
This is a comparison of the frozen definitions with the source, not a novelty review.

Commit read: 854d62a9; challenge SHA-256 71d1f788..., as in `status.toml`. `reviewed_commit`: 9ac5d6454ea6ba3f82399bbbb3da49f96bfb856f, which adds this section and the reviewer's program. PROOF.md is unchanged since fab268d, so the review of it stands.

**Verdict: `Claim` says what the source conjectures, for all n > d >= 1.** The source was opened again (arXiv:2604.15909v1, pages 2, 3, 4, 10 and 11, extracted text).

| Lean | Source | Same? |
| --- | --- | --- |
| `Arc` on `ZMod n` | p. 10: an arc from x to x + c (mod n) for every c in C = {1, ..., d}, d < n | yes; no loops, since 1 <= c <= d < n |
| `Walk`, `dist` | pp. 2 and 3: d(u, v) is the length of a shortest directed path, a path has distinct vertices | yes: a shortest walk repeats no vertex. The set is never empty here, because the arcs x to x + 1 reach everything, so the value 0 of an empty infimum never enters |
| `OnShortestPath` | "a shortest u, v-path in D passes through" w | yes, in both directions |
| `IsGeneralPosition` | Definition 2.1: for any u, v in S no shortest u, v-path passes through a vertex of S other than u and v | yes. Lean leaves out u = v, where the shortest path has no other vertex |
| `gp` | the number of vertices in a largest such set | yes: the sizes are at most n and the empty set is one, so the supremum is reached |
| `Claim` | p. 11: the larger of the sets of Lemma 3.1 (r vertices, n = qd + r, 2 <= r <= d + 1) and Theorem 3.3 (at least ceil((d + 1)/a) for n = a mod d, a >= 2) is optimal for all n and d | yes. For 2 <= r <= d the two residues agree and ceil((d + 1)/r) = floor(d/r) + 1; for r = 1 here the source has r = d + 1, and max(1, d + 1) = d + 1; for r = d >= 2 the source has only Lemma 3.1, and floor(d/d) + 1 = 2 <= d changes nothing |

The hypotheses of `Claim` fix r for given n and d, and d < n excludes n = 0, where `ZMod 0` would be the integers. The proof module was read in full as well: it follows PROOF.md, and `gp_circulant` has the type `Claim`. That it is a proof is checked by the
kernel in CI, which was green at the commit read; Lean was not run on the reviewer's machine.

**By program** (`docs/review-a/lean_statements_check.py`, part 1, under a second): the definitions written out as the file has them. For d < n <= 8 `OnShortestPath` gives the same triples as a list of all shortest directed paths. For the 66 pairs
d < n <= 12 the largest set has the size on the right side of `Claim`. For all d < n < 400 that right side equals the source's value, computed with the source's residues.

**Not checked:** novelty and the literature record. Theorems 1, 3 and 4 have no Lean statement.

### Review by account D, 2026-12-26 (PROOF.md, every section)

Model: `claude-fable-5-2`, no helper. Author: account A on Claude Opus, so this is a review by a different model for correctness. It is not a novelty
review: the literature search was not repeated, and nothing here is called new.

Commit read: b7ff99e7018e02125ae02c88098c82dda50ab96d; the folder was last changed in 696ccf5524acac562250ff4152c35dd506c8bff2 (git tree
9fb65a9d7a0229547a3efd8e39c9f4bf554f250f; PROOF.md SHA-256 10237526..., verify.py 4fcfd637...). `reviewed_commit`: fab268d7cae0abaa5a82c7e6abfcbf9681eda103, which adds this
section, the sentences about review in the Outcome above, in STATEMENT.md, claims.toml and status.toml, and the reviewer's program. No receipt: the status
stays `partial`.

**Verdict: the proof holds. No error and no gap found.** Every line of PROOF.md was reworked by hand, and every numbered statement was recomputed from
the definition of the digraph.

| Statement | Verdict |
|---|---|
| Lemma 1 (distances), Lemma 2 (the middle vertex and the residues), Lemma 3 (the vertex met second) | hold |
| Theorem 1 (general position, by the residues of the gaps) | holds |
| Theorem 2: gp(Circ(n, {1, ..., d})) = max(r, floor(d/r) + 1) for all n > d >= 1 | holds |
| Theorem 3 (the number of sets of each size) | holds |
| Theorem 4 (the sizes of the maximal sets, the lower number) | holds |
| Remark: unimodal for d < n <= 54, not for (55, 44) | holds as computed: from the formula for n <= 54, and for (55, 44) also from the definition |
| result.json: every d < n <= 22 | holds, recounted with every set listed, not only those through the vertex 0 |

**The two points the author asked to check first.**

- *The induction in Theorem 1.* Holds. For k + 1 <= s - 1 neighbouring gaps at least one gap is left out, so a + b < n and the three points are distinct
  vertices of S, as Lemma 2 needs; the hypothesis gives rho(a) as the sum of the first k residues, Lemma 2.1 with general position gives
  rho(a) + rho(b) <= d, and Lemma 2.2 then gives the sum for k + 1. The case k = s - 1 is the claim, because a residue is at most d. In the converse the
  two runs leave out a gap because z is not x; each run's residue sum lies between 1 and d and is congruent to the run's length, so it is rho of it. The
  case s = 2 is true on both sides. By program (part C): on every set in general position with n <= 13, every run of at most s - 1 gaps has the residue
  sum it should, and the three conditions of Theorem 1 agree on all 179,422 sets of at least two vertices.
- *Lemma 3.* Holds. With z = x + g and y = x + a, 1 <= g < a <= n - 1, the gap from y up to z is n - a + g, which lies between 1 and n - 1, so Lemma 1
  applies to it; ceil(u/d) + ceil(v/d) >= ceil((u + v)/d) and n >= d give at least ceil(g/d) + 1. By program (part B): all 90,335 triples with n <= 30.

**The rest, by hand.** Lemma 1: a walk's arc lengths sum to a positive integer congruent to g mod n, so to at least g. Lemma 2: a + b =
d(c(a) + c(b) - 2) + rho(a) + rho(b) with the sum of residues between 2 and 2d. Theorem 1, 2 and 3: G is congruent to n, so to r, and at most 2d.
Theorem 2: s <= G = r, or sr <= G = r + d; the two sets have distinct vertices (r <= d < n and kr <= d < n), and the last gap of the second has residue
d + r - kr, which lies between r and d. Theorem 3: a pair (S, v) is a vertex and a sequence of s gaps with sum n, and the condition depends on the
sequence only; the residues in case B are at most r + d - (s - 1) r <= d; for s = 2 the formula gives n(n - 1)/2. Theorem 4: a split gives
rho(a) + rho(b) = rho_i or rho_i + d; in case A the split 1 + (g_i - 1) works when rho_i >= 2; in case B the split r + (g_i - r) works when
rho_i >= 2r; (k + 1)(2r - 1) - (r + d) = (k + 1)(r - 1) - e >= 0; the range is not empty, so its least integer is ceil((r + d)/(2r - 1)).

**The reviewer's program,** `docs/review-d/circulant_general_position_fable_check.py` (imports nothing from `problems/`; the digraph is built arc by
arc, distances by breadth-first search). Default run 18 s, exit 0; `--more` 58 s, exit 0; `--self-test`: 7 cases, 5 of them wrong statements, all noticed.

- A. Lemma 1 for the 780 pairs d < n <= 40. For n <= 10 the test "d(x,y) + d(y,z) = d(x,z)" agrees with the shortest paths themselves, listed one by one.
- B. Lemmas 2 and 3 on 90,335 triples, d < n <= 30.
- C. Theorem 1 on all 179,422 sets of at least two vertices, d < n <= 13, general position tested pair by pair from the definition.
- D. Theorems 2, 3 and 4 for the 153 pairs d < n <= 18 (589,565 sets in general position listed); with `--more` the 231 pairs d < n <= 22 (8,725,494
  sets). Every set is visited, so the translation symmetry that verify.py uses is not assumed. For n <= 13 the counts equal those of part C.
- E. The same for larger pairs with d <= 15 and n <= 50, the range of the source's computation: 440 of the 480 pairs with 19 <= n <= 50 by default, and
  with `--more` all 420 pairs with 23 <= n <= 50 (40,303,080 sets). So the general position number, the counts and the maximal sizes were found from the
  definition for every pair with d <= 15, n <= 50, and for (55, 44), where the twelve numbers of the Remark came out as printed.
- F. By the formula of Theorem 3, the numbers are unimodal for all 1,431 pairs d < n <= 54.

**Near misses for verify.py** (not in the repository): 37 altered records, among them one count changed by 1 or by n in the last rows, a 0 or a 1
appended to the counts, the largest count dropped, a maximal size added, dropped, repeated or out of order, `true` for 1, a string, 1.0, NaN, n_max 21 or
23 with the same rows, a row given twice, the counts of two rows exchanged, and truncated text. 34 rejected. 3 accepted, and they are true: the record
itself; the rows up to n = 12 with n_max = 12 (a smaller true claim, and claims.toml binds 22); a record with the key "rows" twice, the last one right
(Python's json keeps the last; with the wrong one last it is rejected).

**The folder's own checks at the commit read:** verify.py exit 0 (4 s); the 2 good controls accepted and the 14 bad ones rejected; check_lemmas.py exit 0,
16 lines "ok" (4 s); its `--self-test` exit 0, 10 wrong statements noticed; pytest 20 passed (17 s).

**The statement against the source.** arXiv:2604.15909v1, pages 3, 4, 10 and 11 as extracted text (2026-12-26): Definition 2.1, the family
Circ(n, {1, ..., d}) with d < n, Lemma 3.1, Theorems 3.2 and 3.3 and the sentence after Theorem 3.3 are as STATEMENT.md quotes them. The source writes
n = qd + r with 2 <= r <= d + 1; the translation in STATEMENT.md is right: for r >= 2 here the two sets have r and ceil((d + 1)/r) = floor(d/r) + 1
vertices, and for r = 1 here the set of Lemma 3.1 has d + 1.

**Remarks for the author** (nothing applied).

1. PROOF.md, proof of Lemma 3: "n >= d" is true, and n > d is what holds; the step needs only n >= d.
2. PROOF.md, proof of Theorem 2: the bound is shown for sets of at least two vertices, which is enough because the right side is at least 2; a reader
   may want that said.
3. verify.py counts the sets through the vertex 0 and multiplies by n/s. That is right (x -> x + 1 is an automorphism), and part D above does not use it.

**Not checked:** novelty and the literature search. search.py and test_problem.py were not read; check_lemmas.py was run and read in outline only.
Unimodality for n <= 54 rests on the formula of Theorem 3, which was compared with the definition for n <= 22, for d <= 15 with n <= 50, and at
(55, 44) only. The source beyond the pages named. The two earlier programs of the author's account that RESULT.md mentions are not in the folder. No
Lean proof exists.

### Earlier reading by the author's side (as written before the review above)

A second agent of the same model family read PROOF.md line by line on 2026-12-26, found no error, and confirmed Theorems 1 to 4 for n <= 18 with a program of its own (not kept); three wordings were made clearer after that. Check first: the induction in the proof of Theorem 1 (that a run of at most s − 1 gaps has the residue sum it should), and Lemma 3.

## Dead ends

None. Next, not started:

- a Lean proof of Theorem 2, which needs only integer arithmetic;
- for which (n, d) the numbers a_s are unimodal;
- circulant digraphs with other connection sets, and mutual visibility in this family. Theorem 1 uses that all arcs 1, ..., d are present;
- the source's other open family, Kautz digraphs. A repository of 16 December 2026 (Dingmao-wx/kautz-general-position) has word length 3 and bounds for longer words.
