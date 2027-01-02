# Result: Hexagonal knot mosaics with few interior tiles: Conjecture 2 of Howards, Li and Liu holds, Conjecture 3 fails

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model** (PROOF.md), on Conjectures 2 and 3 of Howards, Li, Liu, arXiv:2410.19570, Section 6, p. 23:
  - **Theorem B (Conjecture 2 holds):** every knot is a standard hexagonal r-mosaic, for some r, whose interior tiles are only the 3-crossing tiles and the two crossing-free tiles with three arcs (N1, N2), with one 3-crossing tile for each letter of a braid word of the knot. The closed braid is drawn on the lattice with 120-degree turns (Lemma B1), the rest of the interior is filled with N tiles, components are merged by re-pairing two arcs of an N tile (Lemma B2, with a short proof by a second reader on the same model), and the knot type is kept by the subcurve lemma of Even-Zohar, Hass, Linial and Nowik (arXiv:1804.09860, p. 5), with every filler strand under the drawing.
  - **Theorem A (Conjecture 3 fails):** for r >= 3 every hexagonal r-mosaic whose interior tiles are all 3-crossing tiles has at least ceil(r/2) components, whatever its boundary tiles (crossings allowed); so only the unknot and the trefoils have such a mosaic. In the standard and semi-enhanced settings this is already the source's Lemma 4.3 (p. 11); only the enhanced setting without a saturated boundary is argued here. With the source's semi-enhanced mosaic L̂_r the least number is exactly ceil(r/2).
- **By program, in CI (verify.py):**
  - mosaics of 3_1, 4_1, 5_1, 5_2, 6_3 and 7_7 (braid words in result.json; r = 45, 60, 63, 78, 78, 93; 3, 4, 5, 6, 6, 7 three-crossing tiles), rebuilt from their words: each is a suitably connected standard mosaic with interior tiles T3, N1, N2 only, its 3-crossing tiles are exactly the crossings of the drawn closed braid, it has one component, and its Alexander polynomial and determinant, computed from its crossings, equal those of the braid closure from the reduced Burau representation and the knot table's;
  - m(r), the least number of components with an all-3-crossing interior over every boundary: 2, 2, 3 for r = 3, 4, 5; with the source's counts reproduced (standard r - 1 = 2, 3, 4; semi-enhanced ceil(r/2) = 2, 2, 3).
- **Lemmas on small cases (check_lemmas.py):** PROOF.md, section 4, lists what is tested and what is not.

Every claim is at novelty level `none` (STATEMENT.md): Google Scholar, MathSciNet, zbMATH, Zenodo, the published Kobe J. Math. version, Paulec's 2026 thesis and Bush et al. (JKTR 2020) were not read.

## How it was checked

Python 3.13 on a cloud machine, 2026-12-31, in a scratch copy of the repository (commit 4e51985 of main with this folder added).

| What | Command | Time |
| --- | --- | --- |
| Six mosaics and the minima for r = 3, 4, 5, from the definitions, against the record | `uv run python problems/hexagonal_mosaic_three_crossing_tiles/verify.py` | 9 s (6.7 s in `time-checks`) |
| Lemmas of PROOF.md on small cases | `uv run python problems/hexagonal_mosaic_three_crossing_tiles/check_lemmas.py` | 8 s |
| Nine wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Rebuild the record | `uv run python problems/hexagonal_mosaic_three_crossing_tiles/search.py` | 8 s |
| Tests: record, 3 good and 36 bad controls, search.py rewrites the record, the two drawings, three Burau computations and two minima searches agree, random crossings change the invariants | `uv run pytest problems/hexagonal_mosaic_three_crossing_tiles -q` | 31 s, 47 passed |

search.py draws each closed braid as a turtle path, fills, merges in a fixed order and sets the crossings (letter's sign for D, filler under D); it computes the Alexander polynomial with sympy from the reduced Burau representation and the minima by its own enumeration. verify.py imports nothing from the folder: it draws the closed braid again from its corner points, finds the admissible ring patterns by a walk round the ring, computes the Alexander polynomial of the mosaic from its Alexander matrix (evaluated at integers and interpolated exactly) and the determinant from its colouring matrix, and the Burau polynomial with its own Laurent-polynomial arithmetic. The knot table values written in verify.py (3_1: 1 - t + t^2, 4_1: 1 - 3t + t^2, 5_1: 1 - t + t^2 - t^3 + t^4, 5_2: 2 - 3t + 2t^2, 6_3: 1 - 3t + 5t^2 - 3t^3 + t^4, 7_7: 1 - 5t + 9t^2 - 5t^3 + t^4) agree with both computations; they were written from the standard tables, not compared with a table in this session.

Before this folder, separate programs of the earlier work in this repository and of a second reader on the same model (not in the repository) found the same minima, the same board sizes and merge counts, and the same invariants; search.py follows the second reader's drawing and crossing rule, and verify.py and check_lemmas.py were written anew.

## Scratch-copy run

In a scratch worktree, a detached copy of main at 4e51985, with this folder in problems/ and its entry appended to status.toml, on 2026-12-31:

- `uv run conjecture-lab status --write`: README tables, docs/results.md and the COLLAB.md board updated.
- `uv run pytest problems/hexagonal_mosaic_three_crossing_tiles -q`: 47 passed in 31 s.
- `uv run python problems/hexagonal_mosaic_three_crossing_tiles/check_lemmas.py --self-test`: all nine wrong variants noticed.
- `uv run conjecture-lab time-checks hexagonal_mosaic_three_crossing_tiles`: verify.py 6.7 s (papers/runs.json).
- `uv run conjecture-lab check --part 139/139` (all structural, claim-file, probe and control checks for every problem; the verify scripts of this problem only, which is the 139th): "checked 139 problem(s), 0 settled: ok". The full `check` was not run.
- A first run of the check refused the record because rows of the letters a to f read as hashes of refuted CNFs; the legend now uses no hex digits. It also asked for a shorter summary and the source written as arXiv:2410.19570.

## Review

### Review by account D, 2027-01-01 (correctness only; no judgment of novelty)

**Reviewer's model:** claude-fable-5-2 (the proofs were written on Claude Opus). No sub-agents were used.

**Commit read:** PROOF.md as of 0aba650b0eb5f40e791fd7f1b4939349255070fa. In the checkout (main15, HEAD 0873192c at the time of the runs) PROOF.md is the same file (git blob dc509359 in both). Since 0aba650b only RESULT.md changed in the folder (one line).

**Verdict.**

- **Theorem A (Conjecture 3, literal reading, fails for r >= 3): HOLDS.**
- **Theorem B (Conjecture 2 holds, with a standard boundary): HOLDS.**

I found no false or unproved step that either theorem needs. The points below are wording points.

**Sources opened by me.**

- arXiv:2410.19570v1, the TeX source and the figure files of the e-print, and the PDF for page numbers. Read: Introduction, Section 2 (Definitions), Lemmas 4.1 to 4.4 with proofs, Section 6. I rendered Figure 1.1 (`tilesaispace.pdf`) and looked at it. The folder's authors had not seen this figure.
- arXiv:1804.09860 (Even-Zohar, Hass, Linial, Nowik), TeX source: the paragraph that defines a subcurve and the remark after it. Nothing else of that paper.
- Not opened: the published Kobe J. Math. version, Alexander 1923, arXiv:1912.03697v2, Bush et al. 2020.

**Statement against the source.**

- Conjectures 2 and 3 in STATEMENT.md are the source's words, letter for letter (p. 23).
- r-mosaic, boundary tiles (the (r-1)st corona), interior, penultimate corona, connection point, suitably connected: as in the source.
- Figure 1.1, as I read it. Tile 2: one arc on adjacent edges. Tile 3: one arc that skips an edge. Tile 4: a diameter. Tile 5: two adjacent-edge arcs on four consecutive edges. Tile 6: a diameter and a cap on one side of it. Tile 17: three adjacent-edge arcs (N1). Tile 18: a diameter and a cap on each side (N2). So the folder's guess for Tiles 5 and 6, and its N1 and N2, are right.
- Tiles 24 to 27 are each three "diameters" that cross in pairs and bound a small triangle. Crossing patterns read from the picture: 24 and 25 are the two rotation classes of the transitive patterns (one strand on top, one in the middle, one below); 26 and 27 are the two cyclic patterns. A rotation by 60 degrees turns the triangle over. So with rotations all eight patterns occur in both orientations, as STATEMENT.md says.
- Standard in the source: boundary tiles are Tiles 1 to 5. Lemma 4.3 and its proof are quoted correctly (r - 1; at least ceil(r/2); r + 1 for the saturated enhanced mosaic).

**What I re-derived, place by place.**

| Place in the proof | By hand | By program (own, from the definitions) |
| --- | --- | --- |
| F1 to F4 | re-derived (all cases of F4 listed) | all 15 matchings; F4 in its 18 cases, and that the other re-pairing is never an N tile |
| Lemma A1 (parity, which ring edges) | re-derived: edge counts of corner and edge tiles, alternation of sides | all sets of ring edges for r = 2, 3, 4; rank over GF(2) gives exactly two solutions for r = 2..14; they are P1 and P2; shapes of the two-point and four-point tiles |
| Lemma A2 (i) ends of L0(c) | re-derived | r = 3..14, both patterns |
| Lemma A2 (ii) the cap at (R, c) | re-derived | same |
| Lemma A2 (iii) the rotation rho | re-derived (rho on edges, sides and lines) | same |
| Lemma A2 (iv) the count | re-derived (followed the six lines round) | closed curves fixed by the interior: exactly floor((r-1)/2); they are exactly the lines of S; one curve per pair of depths d, m+1-d |
| Theorem A | re-derived | least number over all boundaries: exhaustive for r = 3..6 (pattern P1; P2 for r <= 4), equal to ceil(r/2); 300 random boundaries each for r = 7..12 |
| Source Lemma 4.3 as used | read | reproduced: all Tile 5 gives r - 1 (r = 2..12); semi-enhanced minimum ceil(r/2) (exhaustive, r = 3..7); all crossing tiles gives r + 1 (r = 3..12) |
| Corollary, r = 2 | re-derived | one curve; over 8 patterns and 2 orientations only the unknot and the two trefoils occur (Jones polynomial) |
| (a) Alexander's theorem | read (cited, not opened) | no |
| Lemma B1, items 1 and 2 | re-derived: every turn, every hexagon of a gadget, the bounds on the triangle sides | 326 words (6 recorded, 11 more, 309 random on 2 to 6 strands, up to 14 letters) |
| Lemma B1, item 3 | re-derived | D with the letters' crossings has the Jones polynomial of the closed braid, for all 326 words, with one fixed convention |
| (c) filling | re-derived | 23 boards: suitably connected, boundary tiles among the source's Tiles 1 to 5, interior tiles among Tiles 17, 18, 24 to 27; random N tiles and both ring patterns included |
| Lemma B2 (merging) | re-derived, steps 1 to 4 and the band sum | every board for r = 3, P1 (216 875 boards with non-adjacent 3-crossing tiles): a merge vertex exists whenever there are two components; 150 random boards, r = 3..8, both patterns, 3-crossing tiles also in the penultimate corona; the 23 boards above merged in random order, merges = components - 1 each time |
| Lemma B3 (knot type) | re-derived by a direct argument, see point 7 | the 23 merged mosaics, all 3n crossings, random triangle orientations: Jones polynomial equal to the closed braid's (3_1, 4_1, 5_1, 5_2, 6_3, 7_7, four small words, seven random words) |

**What I only read.** verify.py (in full). check_lemmas.py and search.py: I ran them and looked at the list of functions, not line by line. Alexander's theorem is taken as cited.

**What I did not check.** That the mosaic is the knot itself is by the written argument; my program compares the Jones polynomial and determinant only. Lemma B1 for all words rests on my hand check plus 326 words. Theorem A by program stops at r = 14 (lemmas) and r = 6 (exact minimum); beyond that it is the written proof. The Jones polynomials of 3_1, 4_1, 5_1, 5_2 in my program are written from memory; they agree with the closed braids computed there. I did not run `make check` or the full `conjecture-lab check`. I did not check the Literature record or any search.

**Own program.** `hexagonal_mosaic_three_crossing_tiles_fable_own.py`: 826 checks, 0 failures, 35 s. It imports nothing from problems/. It builds the drawing, the filling and the merging from PROOF.md's text with its own code, and computes the Kauffman bracket of the whole diagram exactly. 42 planted wrong statements, all noticed. Among them: all ring edges used; one fixed closed curve; the line s = 0 in S; the bound r - 1 for every boundary; Tile 5 taken as the diameter-and-cap tile; Lemma B2 on an all-3-crossing interior; letters 6 apart; one of D's crossings flipped; random crossings at the filler (changed the polynomial in 10 of 12 trials on 4_1); no merging; re-pairing inside one component; Tile 6 on the boundary; a 3-crossing tile moved.

**Wrong records tried on verify.py** (`make_records_fable.py`, folder `records/`, log `records_run.log`).

- Accepted, as they should be: three mosaics built by my own code (3_1 with pattern P1, 3_1 with P2, 4_1), with random N tiles and random merge order.
- Refused, all 22: filler over D at one tile; filler between D's strands at one tile; an N tile re-paired into two components; the crossing matching on a boundary tile; Tile 6 on one boundary tile; the board turned by a half turn; standard = 3 at r = 3; semi-enhanced = 2 at r = 5; any boundary = 1 at r = 4; determinant as a string; r = true; a trailing zero in the Alexander polynomial; the 3-crossing tile under another legend letter; an interior tile with two arcs; an interior three-arc tile with one crossing; the trefoil word on three strands; the name 5_1 on the trefoil; two crossings of opposite sign exchanged on 4_1; a doubled row; r one more; an extra 3-crossing tile away from the drawing; the trefoil word on three strands again, with a board of the right size (`make_record_three_strands_fable.py`, see point 9).
- No wrong record was accepted. Two probes (true mosaics) are in points 1 and 6.

**Errors, gaps and wording points.**

No error and no gap in the proofs. Wording points:

1. verify.py asks for max dist(D) <= r - 4. PROOF.md (c) asks only for m >= max dist(D) + 1, that is r - 3. A true mosaic built with the smallest m that (c) allows is refused ("the drawing reaches the penultimate corona", which it does not). This is harmless, but the program and the proof differ by one ring.
2. "Standard boundary tile" in STATEMENT.md and PROOF.md (no crossing, every arc on adjacent edges) is narrower than the source's Tiles 1 to 5, which also hold Tile 3 and Tile 4. This costs nothing. A suitably connected boundary tile with only adjacent-edge arcs is Tile 1, 2 or 5 (checked), so Theorem B's boundary is standard in the source's sense.
3. The identification of Tile 5 by the count of Lemma 4.3 decides only for odd r. With Tile 6 at every four-point tile the count is r - 1 for even r and r for odd r. STATEMENT.md's example r = 3 is right. The figure now settles it. The sentences "the figure was not seen" can be replaced by this reading.
4. The orientation of the small triangle matters for the two cyclic patterns. On the 2-mosaic they give the two trefoils in one orientation and the unknot in the other. PROOF.md uses "orientation does not matter" only for the transitive pattern of step (e), where it is true.
5. "Filler over D at every tile" also gives K, by the mirror of the argument (checked on 3_1). verify.py refuses such a record. That is stricter than needed, not wrong.
6. verify.py accepts the mirror trefoil (word s1^-1 s1^-1 s1^-1) under the name 3_1. STATEMENT.md says that the check does not see mirror images. My Jones check fixes the side: the mosaic of w is the closure of w with positive letters as positive crossings, in the plane where DIRS run counterclockwise.
7. Lemma B3 needs less than the citation. The part merged into X has no self-crossing and passes under the rest, so it is a trivial arc below the diagram; replacing it by the old arc of the N tile, which crosses nothing, keeps the knot. Even-Zohar, Hass, Linial and Nowik state the subcurve fact as an observation, without a proof. PROOF.md uses it inside its hypotheses (two cut points on one face, a shortcut through that face).
8. Theorem A refutes Conjecture 3 as literally written. STATEMENT.md already says so, and says that the standard and semi-enhanced cases are the source's own Lemma 4.3.
9. verify.py has no test that the braid word closes to one curve (that its permutation is a k-cycle). Such words are still refused, but indirectly. If a letter joins two components, the drawn curve passes its hexagon once and the double-hexagon test fails. If the other strands are split off (my record: s1 s1 s1 on three strands), the Burau polynomial is zero and the refusal is the message "min() iterable argument is empty", an exception from normalising the zero polynomial. An explicit test would be clearer.

**Commands, from main15.**

| Command | Outcome | Time |
| --- | --- | --- |
| `uv run --no-sync python <out>/hexagonal_mosaic_three_crossing_tiles_fable_own.py` | 826 checks, 0 failures, 42 of 42 planted variants noticed, exit 0 | 35 s |
| `uv run --no-sync python <out>/make_records_fable.py <out>/records` and `make_record_three_strands_fable.py` | 27 records written | 10 s |
| `uv run --no-sync python problems/hexagonal_mosaic_three_crossing_tiles/verify.py <record>`, 27 times | 4 OK (3 good, the mirror probe), 23 REFUSED (22 wrong, the margin probe), as listed above | 8 s in all |
| `uv run --no-sync python problems/hexagonal_mosaic_three_crossing_tiles/verify.py` | OK | 6 s |
| `uv run --no-sync python problems/hexagonal_mosaic_three_crossing_tiles/check_lemmas.py` | "all statements hold on the cases tried" | 7 s |
| `... check_lemmas.py --self-test` | 9 wrong variants noticed | 1 s |
| `uv run --no-sync python -m pytest problems/hexagonal_mosaic_three_crossing_tiles -q -p no:cacheprovider` | 47 passed | 36 s |

The first three-strand record (`wrong_three_strands`) was refused by the margin test of point 1, before the word was looked at; the second one has a board of the right size.

**How this review was run.** The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when this round of reviews was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself before it began, worked alone from the files and wrote everything above; it changed nothing in the repository. The coordinating session ran the reviewer's program again (exit code 0, the same count of checks), copied the reviewer's program to `docs/review-d/hexagonal_mosaic_three_crossing_tiles_fable_own.py` (the programs that make the wrong records are not in the repository), changed the words "not yet reviewed" in the records, and set `reviewed_commit` to 0aba650b0eb5f40e791fd7f1b4939349255070fa, the last commit that changed PROOF.md. Paths in the text above that name the reviewer's output folder mean that program.

## Dead ends

- The literal all-3-crossing Conjecture 3 cannot hold for r >= 3 (Theorem A); the reading "3-crossing tiles as the only crossing tiles, any crossing-free tiles" would be weaker than Conjecture 2 and follows from Theorem B, so it does not fit the source's label "Harder".
- The merging lemma fails without the non-adjacency of the 3-crossing tiles: an all-3-crossing interior has no N tile to re-pair (Theorem A), and the earlier work's greedy merging got stuck on 1 of 60 random boards with dense, adjacent 3-crossing tiles.
- No attempt was made to make the boards small (r is about 9|w| + 6k); a bound on the least r for a given knot is left open, as is the source's Question 2 (p. 23).
