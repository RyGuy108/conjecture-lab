# Result: Boxes tiled by integer cubes of side at least 2

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Written `h × y × z`, with h the thickness, "tileable" meaning tiled by integer cubes of side at least 2.

**By written proof (PROOF.md), reviewed for correctness by account D on another model (Review below):**

1. Thickness 2 and 4: tileable exactly when y and z are even. Thickness 3: exactly when 3 divides both.
2. Thickness 5, 6, 8: tileable exactly when the face y × z is tiled by squares of sides 5 and 6; 2 and 3; 2 and 15. In numbers: for sides p, q this means p | y, z, or q | y, z, or pq divides one side and the other is pa + qb.
3. If 2 ∤ x, 3 ∤ y and 5 ∤ z, every tiling has a cube of side at least 7. So cubes of sides 2, 3 and 5 miss boxes of any size, which is different from rectangles.

**By written proof and a finite construction that CI checks:**

4. Every box with all three sides at least 38 is tileable, and with all three sides at least 40 it is tiled by cubes of sides 2, 3, 5 and 7.
5. For a thickness h ≥ 2, all large enough faces work exactly when h = 7 or h ≥ 9. The bounds N_h are in `result.json`; N_7 = 100.

**By computer, for every length z:**

6. The exact lists of z for 80 cross-sections h × y (`result.json`, "strips"), among them thickness 7 for 7 ≤ y ≤ 36. `strip.cpp` found them, and CI proves all 80 with a separate program (`verify_strips.py` with `strip_check.cpp`, added on 2026-12-26 and reviewed in the second part of the Review below). `verify.py`
   proves 29 of them once more with code of its own ("ci": true in the record: thickness 7 for 7 ≤ y ≤ 22, and some of thickness 9, 10 and 11), and the reviewer's programs found all 80 again (62 in the first part of the Review, all 80 in the second).

The table gives the least generators of the possible z: z is possible exactly when it is a sum of them. Entries in *italics* are proved in CI by `verify_strips.py` only, the others by `verify.py` as well.

| h | y: generators of z |
| --- | --- |
| 7 | 7: 7; 8: none; 9: none; 10: 10; 11: none; 12: 6; 13: 30, 42; 14: 7; 15: none; 16: 30; 17: 70; 18: 6; 19: 30, 42; 20: 10, 42; 21: 7; 22: 30; *23: 30*; *24: 6, 70*; *25: 30, 42*; *26: 30, 34, 42*; *27: 42, 70, 72, 80, 110, 146, 176, 178*; *28: 7, 30*; *29: 30*; *30: 6, 10, 13*; *31: 30, 42, 70*; *32: 30, 42, 58*; *33: 30, 42, 94, 98, 110, 118*; *34: 26, 30, 38, 42, 70*; *35: 7, 30*; *36: 6, 110, 160* |
| 9 | 9: 3; 10: 10; 11: none; 12: 3; 13: 30; 14: 14; *15: 3*; *16: 30*; 17: 42; *18: 3*; *19: 30, 70*; *20: 10, 42*; *21: 3*; *22: 30* |
| 10 | 10: 2, 5; 11: 10; 12: 2; 13: 10; *14: 2*; *15: 5*; *16: 2*; *17: 10*; *18: 2*; *19: 10*; *20: 2, 5*; *21: 10, 21* |
| 11 | *11: 11, 30*; *12: 6*; 13: 30, 42; 14: 14, 30; *15: 15*; *16: 30, 156, 282, 408, 534*; *17: 30, 42, 66*; *18: 6*; *19: 30, 42*; *20: 10, 42, 73* |
| 12 | *12: 2, 3*; *13: 6*; *14: 2*; *15: 3*; *16: 2*; *17: 6* |
| 13 | *13: 13, 30, 42*; *14: 14, 30*; *15: 15*; *17: 30, 42, 105, 110, 160* |
| 14 | *14: 2, 7*; *15: 14, 15*; *16: 2* |
| 15 | *15: 3, 5* |

A consequence: 14 × 15 × 181 is not tileable (181 is the largest number that is no sum of 14 and 15), so the least n in item 4 lies between 15 and 38. The lower end rests on the list for 14 × 15, which `strip.cpp` and `strip_check.cpp` give and which the reviewer recomputed in the second part of the Review.

**Left open:** thickness 7 with 37 ≤ y ≤ 99 (the construction gives many boxes there, but nothing shows that the others fail); the same for each h ≥ 9; the least n in item 4.

## How it was checked

```sh
uv run python problems/boxes_by_cubes/verify.py          # about 12 seconds: items 4 and 5, and the 29 lists marked "ci"
uv run python problems/boxes_by_cubes/verify_strips.py   # about 30 seconds on 4 cores, needs g++: all 80 lists
uv run python problems/boxes_by_cubes/check_lemmas.py    # about 30 seconds: the lemmas of PROOF.md on small boxes
uv run python problems/boxes_by_cubes/search.py closure  # about 15 seconds: finds the bounds and the pinwheels again
uv run python problems/boxes_by_cubes/search.py strips 7 13 9 19   # exact lists for 7 x 13 and 9 x 19
```

- `verify.py` builds the boxes again from the cubes alone, by gluing and the recorded pinwheels, and checks each pinwheel's geometry. It explores the slice graph with code of its own, without the symmetries that `strip.cpp` uses.
- `verify_strips.py` compiles `strip_check.cpp`, which proves each list for every z: it builds the slice graph up to the symmetries of the cross-section, shows with a label on each node that all lengths are multiples of the gcd of the
  generators, and compares the lengths below the conductor of the semigroup one by one. Every number of states equals the one that `strip.cpp` gave. The 72 lists with at most 700,000 states were also proved without the symmetries (`--plain`, off CI; the tests repeat this up to 40,000 states).
- `check_lemmas.py` compares Theorem 1 with a SAT solver on 278 boxes, reads the regions and row counts of the proof off tilings that the solver found, and compares the slice graph with the solver on 111 boxes. The solver's "no tiling" answers have no certificate; they are tests and no part of a claim.
- The search with `strip.cpp` (off CI, gcc, 4 cores, 26 Dec 2026; repeated the same day for the 51 lists that `verify.py` does not prove, with the same answers): the largest graphs were 7 × 36 (6.2 million slices up to symmetry), 14 × 16 (5.4 million) and 14 × 15 (4.3 million), about one to three minutes each. 13 × 16 and 11 × 21 passed the limit of 9 million slices and gave no result.

## Review

### Review by account D, 2026-12-26 (PROOF.md, every section, and verify.py)

Model: `claude-fable-5-2`, no helper. Author: account A on Claude Opus, so this is a review by a different model for correctness. It is not a novelty
review: the literature search was not repeated, and nothing here is called new.

Commit read: 079479c82654080d23cfd9b41d7cbcc4b7594281; the folder was last changed in c49d6a9025ee263013adfea492bc7ba95d711967 (git tree
487ddfa5f6bd09cbbbea9ead19a0964caed5c5da; PROOF.md SHA-256 1522ac97..., verify.py 640c345f..., result.json c0671c4c...). `reviewed_commit`:
4edd0a3a77bd0a5e2577f4cf726b40ad7a1b5d8d, which adds this section, the sentences about review in the Outcome above, in claims.toml and in status.toml, and
the reviewer's two programs. No receipt: the status stays `partial`.

**Verdict: the proof holds. No error and no gap found.** Every line of PROOF.md was reworked by hand, and every numbered statement was recomputed from
the definition of a tiling. The lists that CI does not prove (item 6 above) are a separate matter: 33 of the 51 were recomputed here (14 in the default run of my
program, 19 more with `--more`), the other 18 were not.

| Statement | By hand | By the reviewer's program |
|---|---|---|
| Lemma 1 (prime sides) | holds | 1,075 boxes of volume up to 600: the search with every side at least 2 and the search with prime sides agree |
| Lemma 2 (roots of unity) | holds | used in Theorem 1 and Theorem 2, tested there |
| Theorem 1, sufficiency | holds: the six tilings are valid | tilings painted cell by cell |
| Theorem 1, h = 2, 3, 4 | holds | the table equals the set of closed walks, for every z, for y up to 20, 20 and 18 |
| Theorem 1, h = 5 and h = 6 | holds, the count in the border row included | the same for y up to 18 and 16; kinds of lines, regions and row counts on painted tilings |
| Theorem 1, h = 8 | holds: the six kinds of lines, each of the eleven entries of (*), the step u = −1, the four cases, the row count | the same for y up to 17; all six kinds occur; six tilings with an odd side |
| Theorem 2 | holds | 5,008 cases of volume up to 350 |
| Gluing, the pinwheel | holds | every recorded pinwheel painted cell by cell |
| Theorem 3 (38; 40 with cubes of sides 2, 3, 5, 7) | holds, given the finite construction | all 9,880 boxes with sides 38 to 75 and all 11,480 with sides 40 to 79 rebuilt |
| Theorem 4 | holds, given the finite construction | for h = 7 and 9 to 37, every face with sides N_h to 2N_h − 1 rebuilt |
| Lemma 3 (slices and walks) | holds | walks against the search from the definition on the same 1,075 boxes |
| The 29 lists marked "ci" | (computation) | all 29 found again, for every z, by another method |
| The 51 other lists | (computation) | 33 found again, for every z: 7 × 23 to 31; 9 × 15, 16 and 18 to 22; 10 × 14 to 19; 11 × 11, 12, 15, 19; 12 × 12 to 15; 13 × 13, 14, 15. The other 18 were not recomputed |

**The three places the author named.**

1. *PROOF.md, section 2, thickness 8.* The sums of primes that give 8 are 2+2+2+2, the three orders of 2+3+3 and the two orders of 3+5; a cube of
   side 7 would leave a gap of 1. I rebuilt the table (*) from this list: sides 2 at heights 0, 2, 3, 4, 6 lie over A ∪ N, N, B, N, C ∪ N; sides 3 at
   heights 0, 2, 3, 5 lie over B ∪ C ∪ D, A, C, A ∪ B ∪ E; sides 5 at heights 0 and 3 lie over E and D. All eleven entries agree with PROOF.md. At
   u = −1 the first row gives P_N = P_B = 0 and, by subtraction, P_A = P_C = 0 for every v; at v = ζ_3 the second row then gives P_D = P_E = 0, and at
   v = ζ_5 the third row does. So the polynomial of the face vanishes at (−1, ζ_3) and (−1, ζ_5), which is "2 | y or 15 | z", and the four cases follow.
   In the border row, n, b, a + n, c + n are even and 3 divides a, c, b + c + d and a + b + e, so for odd z the sum d + e is odd and d ≡ e (mod 3);
   with d = 5d′ and e = 5e′ this forces |d′ − e′| ≥ 3 and z ≥ 15. Each step holds. The program checks the same facts on tilings: for each of the eleven
   entries, the cubes of that side and height lie exactly over the named kinds of lines and that region is a union of squares of that side, and each
   border row has the stated congruences, an odd row has d + e odd, d ≠ e and length at least 15.
2. *Lemma 3.* The proof holds: after a cover every value is positive, so every edge has weight at least 1; squares are placed only on cells with
   value 0, so the cubes of a walk do not overlap; a walk that ends at node 0 leaves no cube beyond z; the values stay below min(h, y). The statement
   uses Lemma 1, as it says.
3. *verify.py* (read in full). `build` handles the triples in an order in which every part of a cut or pinwheel comes earlier, checks each pinwheel's
   five rectangles by area and pairwise disjointness, and stops if a part is missing. The slice graph is the one of Lemma 3. `check_lengths` follows
   pairs (node, class of the length) with the exact length below a bound and the residue above it, which covers every z; an empty list of generators
   is handled. It is exact integer arithmetic throughout and imports nothing from the folder. One limit, which RESULT.md states: strips not marked
   "ci" are checked for form only (see the near misses).

**The reviewer's programs** (`docs/review-d/boxes_by_cubes_fable_check.py` and `boxes_by_cubes_fable_build.c`; nothing imported from `problems/`,
only result.json is read):

```sh
uv run python docs/review-d/boxes_by_cubes_fable_check.py              # exit 0, about 45 seconds
uv run python docs/review-d/boxes_by_cubes_fable_check.py --more       # exit 0, about 11 minutes
uv run python docs/review-d/boxes_by_cubes_fable_check.py --self-test  # 14 cases
```

- A. From the definition alone: a search that fills the first empty cell with a cube of any side at least 2 decides all 1,075 boxes with sides from 2
  and volume up to 600. It agrees with the same search restricted to prime sides (Lemma 1), with the closed walks (Lemma 3), and with the table of
  Theorem 1 in 1,926 cases (box and thickness).
- B and C. My own slice graph, and another way to cover every z than the one in verify.py: every closed walk at node 0 has a length divisible by g
  (found from labels on the nodes), the gcd of the generators divides g, and the lengths below the conductor of the semigroup are listed. For
  h = 2, 3, 4, 5, 6, 8 and y up to 20, 20, 18, 18, 16, 17 (103 slices, 4,246 nodes) the set of lengths equals the set that Theorem 1 gives, for
  every z. 393 tilings drawn from the walks were painted cell by cell; all eleven kinds of lines for h = 5, 6, 8 occur in them.
- D. Theorem 2: 5,008 cases (box and three primes) of volume up to 350.
- E. The C program builds boxes from cubes of prime side, cuts, and the recorded pinwheels, each pinwheel painted cell by cell: 1,865,600 boxes with
  sides up to 230 (21 cubes, 1,864,940 by a cut, 639 by a pinwheel) and 115,456 boxes with sides up to 100 from cubes of sides 2, 3, 5, 7 (136
  pinwheels). Every box asked for by Theorems 3 and 4 is among them. The 163 built boxes of volume up to 400 have a tiling by part A. The program
  can say no: sides 37 to 73, sides 39 to 77 with the four small cubes, and sides 38 to 75 without the pinwheels are each reported as not all built.
- F. The recorded generators give L(h, y) for every z in 43 of the 80 cross-sections (83,198 nodes): the 29 marked "ci" and 14 others.
- With `--more`: part A for the 2,100 boxes of volume up to 1,000 (Theorem 1 in 3,473 cases); parts B and C for y up to 30, 30, 24, 24, 20, 20
  (142 slices, 41,263 nodes, 541 tilings painted, eight of thickness 8 with an odd side); part D in 9,727 cases of volume up to 600; part F for 62
  of the 80 cross-sections (1,476,750 nodes): the 29 marked "ci" and the 33 named in the table.
- Self-test: 14 cases, among them S(2, 5) in place of S(2, 15) for h = 8, a wrong entry in (*), five wrong lists of generators, cubes that overlap
  and cubes that leave a gap. Each wrong statement is noticed.

**Near misses for verify.py** (68 altered copies of result.json, kept outside the repo): 61 rejected, 7 accepted. Rejected among others: a pinwheel
removed or with one number changed (five places), no pinwheels, `all_sides` 37 and 39, the small-cube bound 39, a face bound one lower for h = 7, 10
and 30, a float and `true` for an integer, a thickness left out or 8 added, and for 7 × 13 the lists 30; 42; 30, 42, 72; 30, 42, 44; 6; 42, 30;
none. The seven accepted:

- the unchanged record; an extra key; `all_sides` written twice with 38 last (the last of two equal keys is taken, as in other folders);
- `largest_cube` 1000 and the small-cube bound 41 in place of 40: both records still say something true;
- the last small-cube pinwheel removed: true as well, since the boxes with sides 40 to 79 are still all built (my builder agrees; 17 of the 136
  small-cube pinwheels are needed one by one for that range);
- **7 × 23, which is not marked "ci", with the wrong generator 31: accepted.** verify.py checks such entries for form only. This is what RESULT.md,
  item 6, and the claim `off_ci_strips` say, so it is no error, but a wrong list among the 51 would pass CI.

**The folder's own checks at this commit:** `verify.py` exit 0 in 14 seconds; the good control accepted and all 15 bad controls rejected;
`check_lemmas.py` exit 0 in 29 seconds; `pytest problems/boxes_by_cubes` 19 passed. The table of generators in the Outcome agrees with result.json in
all 80 entries, marks included.

**Statement and source.** arXiv:2308.15317v1, pages 1 to 4, read through a page-reading tool: the question is on page 4 as quoted (the quotation
leaves out the reference marks "[BM06, LA10]" after "sufficiently large"), and results (I) and (II) of the source for rectangles are as STATEMENT.md
says. STATEMENT.md's definition of a tiling is the one used in PROOF.md, in verify.py and in my programs.

**Remarks for the author (nothing was changed):**

1. check_lemmas.py prints the kinds of lines it saw: "222 2222 23 233 32 323 33 35 5 53". The kind 3, 3, 2 (C, for h = 8) is not among them, so
   its entries of (*) were tested there only with C empty. C is the mirror image of A, and my tilings contain all six kinds.
2. A wrong list in a strip that is not marked "ci" passes verify.py (above).
3. claims.toml, `off_ci_strips`, says of the lists outside CI that all but eight have "no second program". After this review 33 of the 51 have one
   (the table above). The sentence was left as it is.
4. Dead ends, second point: with the recorded pinwheels alone my builder misses ten boxes with sides 37 to 73, not nine: 37 × 37 × 39, 41, 48;
   37 × 38 × 39, 43; 37 × 39 × 40, 41, 43; 37 × 41 × 43; 37 × 43 × 47. The record keeps only the pinwheels that the bounds need, so one of the ten
   may be built by a pinwheel that is not recorded; the largest box agrees. Dead ends, first point: confirmed (without pinwheels all boxes with sides
   51 to 101 are built, and one box with sides 50 to 99 is not).

**Not checked:**

- Novelty. The literature search was not repeated; Labrousse and Ramírez Alfonsín and Bower and Michael were not read, and the bound 383 in
  STATEMENT.md was not recomputed.
- 18 of the 51 lists outside CI: 7 × 32 to 36; 10 × 20, 21; 11 × 16, 17, 18, 20; 12 × 16, 17; 13 × 17; 14 × 14, 15, 16; 15 × 15. So
  "14 × 15 × 181 is not tileable" was not checked.
- Whether 38, 40 and the N_h are least. PROOF.md does not claim it.
- The numbers of "states" in result.json (they count slices up to symmetry; my graphs do not use symmetry).
- `strip.cpp`, `closure.cpp`, `search.py` and `test_problem.py` were not read; `check_lemmas.py` was run and read in outline only.
- Dead ends, the third and fourth points (7 × 33 × 94, signed tilings).
- No Lean statement exists for this folder.

### Review by account D, 2026-12-26, second part (strip_check.cpp and verify_strips.py)

Model: `claude-fable-5-2`, no helper. Author: account A on Claude Opus. Correctness only, not novelty. Commit read:
2a1af023b66efc0a13a2975072c62184b58725e4 (main); the two programs and their controls were added in 43f4c0f, after the first part of this review.
PROOF.md, verify.py and result.json are unchanged. `reviewed_commit`: c7dfe87de2a71d69b66ec3daaf610d2c79f5e395, which adds this section, the sentences about this review in
the Outcome above, in claims.toml and in status.toml, and the reviewer's two new programs. Nothing in the author's programs was edited. This part
covers what the author's note below calls not reviewed.

**Verdict: holds. The argument that the two programs rely on is right, and the code does what it says. No error found.** All 80 lists were found
again with a program of my own, the 18 that the first part left out among them, with and without the symmetries.

**1. The two programs, read in full** (strip_check.cpp, 240 lines; verify_strips.py, 77 lines).

- *The graph.* It is the one of Lemma 3: a node gives for each cell the length by which its cube reaches beyond the plane; a step covers the cells
  of value 0 with squares of prime side and moves the plane by the least value. `cover` always fills the first free cell, and the square that
  covers it must have it as its least cell, so every cover is found once. Squares with the same corner are nested, so leaving the loop at the
  first clash loses nothing. After a clash the values of the smaller square stay in `value`, which is harmless: every cell outside `filled` is
  written again before a cover is complete. The primes up to 13 are all primes up to 16, the largest thickness allowed, and a value fits into
  four bits. Nodes are compared by their full key, so a collision of hashes cannot merge two nodes.
- *Symmetry.* The three reflections, and for h = y the eight maps of the square, form a group, map steps to steps of the same length and fix node
  0. Taking the least image is therefore a choice of one node from each class, and a walk between classes from node 0 lifts to a walk between
  nodes of the same length; only node 0 lies in its class. So the lengths of closed walks at node 0 are the same in both graphs.
- *Step 1* (nodes that lead back to node 0) is a search in the reversed graph. With no generator the program asks whether any edge enters node
  0; every node was reached from node 0, so this is "some tiling exists".
- *Step 2.* If d divides dist(a) + w − dist(b) for every edge a → b between nodes that lie on closed walks at node 0, the sum over a closed walk
  is its length and is a multiple of d. The test runs over every such edge. It is sufficient and need not be necessary; a failure only rejects.
- *Step 3.* c is found from gens[0]/d successive multiples of d that are sums of generators, so every multiple of d from c on is a sum. The
  lengths up to max(c − 1, largest generator) are listed exactly, node by node, and compared with the sums one by one. The set of lengths is
  closed under addition and contains every generator (each is at most that bound and was compared), so it contains every sum; a length above
  the bound is a multiple of d and at least c, so it is a sum. Hence "PROVED" is printed only when the two sets are equal for every z. The
  program also refuses a generator that is a sum of smaller ones, so the list must be the least one.
- *verify_strips.py* checks the form of the record (integers that are not booleans, y ≥ h, no cross-section twice), runs strip_check once for
  each entry and accepts only exit 0 with the exact line "PROVED h y states". Bad arguments (exit 2: h above 16, more than 256 cells, a generator
  above 5000 or out of order) are rejected as well.

**2. One generator too many or too few.** Both are rejected, by the argument above and in every case tried: 44 altered records (kept outside the
repository), 42 rejected and 2 accepted, each as expected. Rejected among others: for 7 × 13 the lists 30; 42; 36, 42; 30, 42, 71; 30, 42, 72
(a sum of smaller ones); 30, 42, 78 and 30, 42, 108 (multiples of 6 that are no sums); 42, 30; 30, 30, 42. For 7 × 27 the list without its
first, a middle or its last generator, with 178 replaced by 180, and with 180 or 4998 added. For 11 × 11 the lists 11; 30; 11, 19, 30; 11, 30,
41. For 14 × 14 the lists 2 and 2, 7, 9; 12 × 16 with 2, 3; 10 × 20 with 2 alone; 7 × 8 with 56; `states` one too small or one too large; h and y
exchanged; a boolean, a string, 1 or 5001 as a generator; a missing key. Accepted: seven of the recorded lists alone, and the same with one
cross-section left out. A record with fewer cross-sections is accepted because the program proves what the record lists, and its last line
names the number ("6 lists proved"); the claim `strips` names 80.

**3. The wrong list of the first part.** 7 × 23 with the generator 31 is rejected, as the single generator ("some length is not a multiple of
31") and next to the right one (30, 31: "the length 31 is a sum of the generators and does not occur").

**4. The 18 lists that the first part left out.** Until today these rested on strip.cpp and strip_check.cpp only, both by account A: 7 × 32 to
36; 10 × 20, 21; 11 × 16, 17, 18, 20; 12 × 16, 17; 13 × 17; 14 × 14, 15, 16; 15 × 15. All 18 were found again here, each twice, with and without
the symmetries (the largest without them: 7 × 36 with 24,638,939 profiles, 14 × 16 with 21,480,567, 15 × 15 with 18,873,799). So no list rests
on account A's programs alone any more, and "14 × 15 × 181 is not tileable" follows from a list that I recomputed.

**The reviewer's program** (`docs/review-d/boxes_by_cubes_fable_strips.c` with the driver `boxes_by_cubes_fable_strips.py`; no code from the
problem folder, only result.json is read):

```sh
uv run python docs/review-d/boxes_by_cubes_fable_strips.py              # exit 0, about one minute on 8 cores: all 80 lists
uv run python docs/review-d/boxes_by_cubes_fable_strips.py --plain      # exit 0, about 5 minutes, about 10 GB: the same without the symmetries
uv run python docs/review-d/boxes_by_cubes_fable_strips.py --self-test  # 20 lists in three ways, 14 of them wrong, each noticed
```

- It builds the same kind of graph with code of its own and covers every length in a third way, different from verify.py and strip_check.cpp:
  for each profile and each class modulo the least generator m it finds the least length of a walk from the profile 0 (shortest paths on pairs),
  then the least positive length P[r] of a closed walk in each class. The lengths are the sums of the generators exactly when P[0] = m and each
  P[r] is the least sum of generators in its class. No gcd and no bound on the lengths is needed.
- Default run: 80 lists, 0 wrong, 27,659,194 profiles up to symmetry in all, and for every list the number of profiles equals `states` in
  result.json (the first part had not checked these numbers).
- With `-a` the program allows cubes of every side from 2 to h, so that Lemma 1 is not used: run by hand for the 53 lists
  with at most 20,000 states, with the symmetries, all 53 are right in that graph too. The self-test uses this mode as well.
- The folder's own checks at this commit: `verify_strips.py` exit 0 in 27 seconds on 8 cores (102 seconds of processor time); its good control
  accepted and its 15 bad controls rejected, each for the reason its name gives; `pytest problems/boxes_by_cubes` 37 passed.

**Remarks for the author (nothing was changed).**

1. verify_strips.py accepts a record with fewer cross-sections and then prints a claim for fewer (point 2). CI runs it on result.json, so the
   claim for 80 stands; a test that the record has 80 entries would pin it.
2. The key "ci" must be present and is not used by verify_strips.py.
3. "How it was checked" says about 30 seconds on 4 cores for verify_strips.py; the processor time here was 102 seconds.
4. Two sentences now out of date, left as they are: PROOF.md, section 5 ("computed by `strip.cpp` only") and section 6 ("(off CI)"), which the
   author's note below already names.

**Not checked.** Novelty. strip.cpp, closure.cpp and search.py were not read; the new tests in test_problem.py were run, not read. Whether the
80 cross-sections are the right ones to list is not a claim. Thickness 7 with y from 37 on, and 13 × 16 and 11 × 21, which gave the author no
result, were not tried. No Lean statement exists for this folder.

### After the review (the author's note, 2026-12-26)

The first part led to `verify_strips.py`, `strip_check.cpp`, their controls and three kinds of tests in test_problem.py, which the second part reviewed: a wrong list in any of the 80 entries of result.json fails CI, and 7 × 23 with the generator 31 is one of the bad controls.
`verify.py` alone still accepts it. The claim `off_ci_strips` of remark 3 is now `strips`. On remark 4, see Dead ends, second point: nine is right, and the tenth box needs a pinwheel that the record did not name.

After the second part: a test in test_problem.py pins the 80 cross-sections (its remark 1), and two sentences of PROOF.md that were out of date are corrected (its remark 4): section 5, "Results", names the programs that prove the lists, and section 6 says y ≤ 36 without "off CI". No statement or proof changed.
Because PROOF.md is not the text that was read any more, `reviewed_commit` is out of status.toml until a reviewer has read these two sentences and names the new commit. On its remark 3: the 30 seconds are elapsed time on 4 cores, and the 102 seconds processor time.

### Second reading by account D, 2026-12-26 (the changes of pull request 216 only)

Model: `claude-fable-5-2`, no helper. Correctness only. Commit read: c82e0f6221677fc5cd3564a5c4eb159b3d77150c (main); read was the diff from 0b5d85b for this folder.
`reviewed_commit`: c82e0f6221677fc5cd3564a5c4eb159b3d77150c. Nothing was edited.

- **PROOF.md.** The two edited sentences are right. Section 5, "Results": `strip.cpp` found the lists, `verify_strips.py` with `strip_check.cpp`
  proves all 80 with separate code, and `verify.py` proves the 29 marked "ci" once more; this is what the second part of the review found. Section
  6: the exact set for thickness 7 is known for y ≤ 36 with every z, since result.json lists 7 × y for every y from 7 to 36. No statement, proof or
  program changed.
- The new test `test_the_record_names_all_80_cross_sections` settles remark 1 of the second part; `pytest problems/boxes_by_cubes` passes.

### Before this review (the author's note)

Not reviewed by a person or by a different model. The first drafts of the proofs for thickness 5 and 6 came from an earlier session of the same family of model. A reviewer should start with PROOF.md, section 2, thickness 8, then Lemma 3 and `verify.py`.

## Dead ends

- Gluing alone, without pinwheels, reaches only "all sides at least 51" from the same cubes.
- With gluing and pinwheels, 37 is not reached: of the boxes with sides 37 to 73, `closure.cpp` leaves nine unbuilt, all with smallest side 37: 37 × 37 × 39 and 41; 37 × 38 × 39 and 43; 37 × 39 × 40, 41 and 43; 37 × 41 × 43; 37 × 43 × 47. They may be tileable in another way.
  With the pinwheels of result.json alone there is a tenth, 37 × 37 × 48, because the record keeps only the pinwheels that the bounds need. That box is 37 × 37 × 14 and 37 × 37 × 34 glued, and 34 × 37 × 37 is the pinwheel [34, 37, 37, 7, 26, 11, 26] (order h, y, z, a, b, c, d as in the record). test_problem.py checks both counts.
- For thickness 7, tilings of the face by squares of sides 6, 7 and 10 and 13 × 30 rectangles do not explain everything by gluing: 7 × 26 × 34 is a pinwheel, and 7 × 33 × 94 is neither glued nor a pinwheel of smaller boxes.
- Signed tilings (points of the complex torus where all cubes vanish) give no condition at all for h = 7 and h ≥ 9 when both other sides vary. For fixed cross-sections they are weaker than the truth: 7 × 12 × z needs 6 | z, and signed tilings do not show it (a calculation modulo 2^61 − 1 that was not kept).
