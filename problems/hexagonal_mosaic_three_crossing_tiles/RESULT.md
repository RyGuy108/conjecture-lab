# Result: Hexagonal knot mosaics with few interior tiles: Conjecture 2 of Howards, Li and Liu holds, Conjecture 3 fails

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md), on Conjectures 2 and 3 of Howards, Li, Liu, arXiv:2410.19570, Section 6, p. 23:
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

In /home/claude/scratch6-K, a detached copy of main at 4e51985, with this folder in problems/ and its entry appended to status.toml, on 2026-12-31:

- `uv run conjecture-lab status --write`: README tables, docs/results.md and the COLLAB.md board updated.
- `uv run pytest problems/hexagonal_mosaic_three_crossing_tiles -q`: 47 passed in 31 s.
- `uv run python problems/hexagonal_mosaic_three_crossing_tiles/check_lemmas.py --self-test`: all nine wrong variants noticed.
- `uv run conjecture-lab time-checks hexagonal_mosaic_three_crossing_tiles`: verify.py 6.7 s (papers/runs.json).
- `uv run conjecture-lab check --part 139/139` (all structural, claim-file, probe and control checks for every problem; the verify scripts of this problem only, which is the 139th): "checked 139 problem(s), 0 settled: ok". The full `check` was not run.
- A first run of the check refused the record because rows of the letters a to f read as hashes of refuted CNFs; the legend now uses no hex digits. It also asked for a shorter summary and the source written as arXiv:2410.19570.

## Review

None yet by a different model.

## Dead ends

- The literal all-3-crossing Conjecture 3 cannot hold for r >= 3 (Theorem A); the reading "3-crossing tiles as the only crossing tiles, any crossing-free tiles" would be weaker than Conjecture 2 and follows from Theorem B, so it does not fit the source's label "Harder".
- The merging lemma fails without the non-adjacency of the 3-crossing tiles: an all-3-crossing interior has no N tile to re-pair (Theorem A), and the earlier work's greedy merging got stuck on 1 of 60 random boards with dense, adjacent 3-crossing tiles.
- No attempt was made to make the boards small (r is about 9|w| + 6k); a bound on the least r for a given knot is left open, as is the source's Question 2 (p. 23).
