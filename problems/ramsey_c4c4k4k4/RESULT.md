# Result: Multicolour Ramsey number R(C4, C4, K4, K4), lower bound

## Outcome

**R(C4, C4, K4, K4) >= 97** (2026-12-24). result.json holds a colouring of K_96 with no monochromatic
4-cycle in colours 0 and 1 and no monochromatic K4 in colours 2 and 3. Best earlier lower bound found: 88
(L. Boza, Zenodo preprint, 4 Nov 2026); the survey (rev. 18, April 2026) has 87. The previous version of this
record had 90. No upper bound is claimed.

**The construction (LEMMA.md).** Start from the 85-vertex product: 17 blocks of 5 vertices, blocks joined in
colour 2 or 3 as in the Paley graph of order 17, colours 0 and 1 inside the blocks. Give 11 of the blocks a sixth vertex w.
In such a block x one pair {u, w} gets a colour c in {2, 3}. A K4 in colour 2 or 3 must then contain a pair u, w. To
kill these, colour c joins x to 8 blocks; three of them, pairwise joined in the other colour, stay as they
are, and in the other five each vertex p has pu or pw recoloured to 0 or 1. LEMMA.md proves that, with one
more condition on pairs of split blocks, no K4 in colour 2 or 3 is left, whatever the choices. What remains is a
search for choices without a 4-cycle in colours 0 and 1. Edges per colour: 255, 258, 2117, 1930.

The lemma explains the search; the bound does not rest on it. The bound rests on result.json and verify.py.

**How it was checked.**
- verify.py (common neighbourhoods; integers and sets): about 0.1 s.
- Off-CI, 2026-12-24: three more programs written by different helpers of account B, two of them from the
  definition over all 3,321,960 4-subsets. All report 0 forbidden copies and reject perturbed colourings.
- docs/review-d/ramsey_c4c4k4k4_check.py (account D, written for K_89) reads the new record as well: brute force
  over 4-subsets, 0 forbidden copies.
- data/n95.txt is a 95-vertex colouring from another design, found by another program.

**How close is it to earlier work?** The start is the product of Xu, Shao and Radziszowski and of Boza, and
recolouring cross pairs with 0 and 1 is their idea too. They add one and two vertices that are joined to all
17 blocks; here each added vertex is a near copy of a vertex in one block. Neither of their colourings is a
split-block colouring (checked by computer from the published descriptions). Bounds up to 92 come out of Boza's
template with a SAT solver in about a minute (STATEMENT.md), so only the range above that took a new idea.

**Limits of the scheme** (computer checks outside the repo, not claimed): at most 15 blocks can be split, so it
cannot pass 100 vertices. For 12 split blocks (97 vertices) about 1,900 designs were scored and the best three
stopped at 13 or more 4-cycles; not excluded.

## How to reproduce

```sh
uv run python problems/ramsey_c4c4k4k4/verify.py            # re-check result.json
uv run python problems/ramsey_c4c4k4k4/search.py build      # result.json from data/n96.txt
uv run python problems/ramsey_c4c4k4k4/search.py rerun96    # recompute it from data/design96.txt, ~30 s
uv run pytest problems/ramsey_c4c4k4k4
```

`rerun96` compiles split_search.c (gcc -O3, one core) and gave the recorded colouring byte for byte on 2026-12-24.
The step that made it work: at few violations, pick a 4-cycle that is present and change one of its edges.

## Earlier record

### The 89-vertex colouring of 2026-12-18 (kept in data/n89.txt)

**R(C4, C4, K4, K4) >= 90**, two above Boza's 88 (Zenodo, Nov 2026). data/n89.txt holds an explicit colouring of K_89 with no
monochromatic 4-cycle in colours 0 and 1 and no monochromatic K4 in colours 2 and 3.

How it was checked:
- verify.py (pairwise common neighbourhoods for C4, edges inside common neighbourhoods for K4;
  integers and sets only): OK in under a second.
- Two further checkers outside the repo, written by different helpers: a brute force over all
  C(89, 4) 4-subsets in all three cyclic orders and for K4 (Python), and a C brute force.
  Both report 0 violations, and both flag randomly perturbed colourings.
- The 88-vertex colouring found first (data/n88_first.txt) and the classical 85-vertex blow-up
  are good controls.

Structure, as far as it was analysed: no non-trivial automorphism (colour refinement splits
every vertex). On the first 85 vertices the colour-2 and colour-3 edges agree with the
Paley(17) blow-up, so colours 2 and 3 there sit inside Paley(17)[5 independent vertices], whose
clique number is 3. Inside each 5-vertex block colours 0 and 1 form two pentagons or two "bulls"
(a triangle with two pendant edges). After reverting every edge that can go back to its
blow-up colour without creating a forbidden copy, about 50 to 60 cross-block pairs still need
colour 0 or 1, and the 4 added vertices see 8 to 10 of the 17 blocks in a single colour. So
the colouring is the blow-up, repaired, plus four vertices; it is not a closed-form rule.

### How to reproduce it

```sh
uv run python problems/ramsey_c4c4k4k4/verify.py problems/ramsey_c4c4k4k4/controls/verify/good/n89.json
uv run python problems/ramsey_c4c4k4k4/search.py rerun89    # recompute the 89-colouring, ~90 s
```

`rerun89` runs `REINIT=1 gsa 89 1 89 0 0,0,4,4 600 22 data/init89c.txt 0.5 0.08 3000000`
(gcc -O2, one core); it reproduced data/n89.txt byte for byte on 2026-12-18 (restart 36, 86 s).
data/init89c.txt is an 88-colouring found by gsa from the 85-vertex blow-up plus three random
vertices, with one random vertex added. The chain was: blow-up (85) -> 86 -> 87 -> 88 (seconds
to minutes each), then a fresh 88 (about 150 CPU s) -> 89 (about 40 CPU s on a loaded machine).

## Dead ends

- 2026-12-24: plain annealing on all edges at n = 90 (20 times faster than gsa.c) never got below 2 violations;
  n = 97 with 12 split blocks, as above. Two split blocks that are both thin for each other always force a 4-cycle
  (two solvers, no proof kept), so designs with such a pair can be dropped.
- n = 90: two annealing chains from the 89-colouring plus one vertex (about 400 restarts,
  roughly 13 CPU minutes) reached 2 violations at best. Many independent chains grown from
  fresh colourings look more useful than long single chains.
- n = 89 from the blow-up plus 4 random vertices: 4 violations at best.
- A tabu search on violation count stalled near 20 violations even at n = 88; annealing
  restricted to the Paley skeleton got 2 violations at n = 88 where plain annealing succeeded.
- Z_17-symmetric colourings did badly (hundreds of violations at 85 vertices in an early run).
- Side target R(C4, K4, K4) >= 53 (published 52 = 3*17 + 1): seeded annealing and
  drop-r-add-(r+1) moves at n = 52 hit a floor of exactly 3 violations; C4-free polarity graph
  ER_7 as colour 0 was hopeless. Not recorded as a claim.

## Review

The 96-vertex record was reviewed by account D on 2026-12-24 (first review below). The older reviews are of the 89-vertex record.

### Review by account D, 2026-12-24 (the 96-vertex colouring)

Model: `claude-fable-5-2`, for all of it (the id the session reports; no helper). Author: account B (Claude Opus), so this is a review
by a different model for correctness. It is not a novelty review: a Claude model cannot sign one (METHOD.md section 10), no prior-art
search was repeated, and nothing here says the bound is new.

Commit reviewed: 15338140f6c4ad66b87aa6d20d6d37139d30932d (main). No receipt: the status stays `partial`.

**Verdict: R(C4, C4, K4, K4) >= 97 holds.** The colouring of K_96 in result.json has no 4-cycle in colour 0 or in colour 1 and no K4 in
colour 2 or in colour 3.

| Item | Verdict |
|---|---|
| result.json is a symmetric colouring of all 4560 edges of K_96 with colours 0..3 | holds |
| no monochromatic C4 in colours 0, 1; no monochromatic K4 in colours 2, 3 | holds, three ways (below) |
| edges per colour 255, 258, 2117, 1930 | holds |
| 17 blocks, 11 of them with a sixth vertex and one split pair each; 3 full and 5 thin blocks for each | holds, read off the matrix |
| LEMMA.md, Theorem and Converse | proofs read line by line, correct; the bound does not rest on them |
| "Best earlier lower bound found: 88", "no earlier source above 88" | not checked in this review |

**My own checks** (`docs/review-d/ramsey_c4c4k4k4_fable_check.py`, written from STATEMENT.md, standard library, imports nothing from
`problems/`; about 3 s):

1. From the definition: all 3,321,960 four-subsets, the three 4-cycles on each (colours 0, 1) and its K4 (colours 2, 3): 0 forbidden copies.
2. A second way: for colours 0 and 1, no two vertices have two common neighbours; for colours 2 and 3, no triangle has a common
   neighbour of its three vertices: 0.
3. With `--lemma`: the blocks are found from the matrix alone (two vertices go together if their colours 2 and 3 towards third vertices
   never differ), not from data/design96.txt. This gives 17 blocks, six of 5 vertices and eleven of 6. Between two blocks only one of the
   colours 2, 3 occurs, and that colouring of the 17 blocks has no monochromatic K4 (all 2380 four-subsets). Inside a block all pairs have
   colour 0 or 1 except one pair in each 6-vertex block (colour 2 in two blocks, colour 3 in nine). Each split block has 3 full and 5 thin
   blocks, and conditions (A) and (B) of LEMMA.md hold. So the theorem of LEMMA.md applies and is a second proof, by hand, that colours 2
   and 3 have no K4. (LEMMA.md takes the block colouring to be Paley(17); I checked only what the theorem uses, that it has no monochromatic K4.)
4. `docs/review-d/ramsey_c4c4k4k4_check.py` (the brute force of the review of 2026-12-22): 0 forbidden copies on the new record.

The same program refuses all 23 bad controls (it counts 2 to 439 forbidden copies in the nine that hold a full colouring of K_89, K_96 or K_97 with a correct `lower_bound`; `n96_bound_98.json` it refuses on reading) and accepts the six good ones.

**LEMMA.md.** Theorem: the first step (vertices of a K4 of colour c in different blocks force T = c between those blocks, so at most three blocks
are met), the use of condition 1 to identify the split pair, the use of condition 3 to put the two other blocks in I_x, and the two cases
are all correct. Converse: correct; the pairs it needs unrecoloured are never demanded by condition 3. Neither is needed for the bound.

**Re-run.** `verify.py`: exit 0, 0.1 s, prints `CLAIM: R(C4, C4, K4, K4) >= 97`. Controls: 6 good accepted, 23 bad rejected.
`uv run pytest -q problems/ramsey_c4c4k4k4`: 35 passed. verify.py read line by line: the two tests (a pair of vertices with two common
neighbours; an edge inside a common neighbourhood) are equivalent to the definition.

**Near misses of my own** (not added to controls), all rejected by verify.py: colours 1 and 2 exchanged; an Arabic-Indic digit for a colour;
`lower_bound` 96 and 98; `n` as 96.0; one entry changed on one side of the diagonal only; `forbidden` in another order; the last row dropped
with `n` kept. Forty random single-edge recolourings: verify.py's answer equals my own test each time.

**Not checked.** `search.py rerun96` and split_search.c (how the colouring was found does not matter for the bound); the three off-CI
programs of account B's helpers (not in the repository); the statements under "How close is it to earlier work?" and "Limits of the scheme";
Boza's preprint and every other source; any prior-art search. The novelty level in claims.toml is the author's and was not reviewed.

**Stale wording, not changed here.** `status.toml` still ends "the 96-vertex one is not reviewed". Claim texts are frozen while another
session changes the claim rules (Ryan, 2026-12-24), so this is reported to Ryan and left as it is.

### Review by account D, 2026-12-22

Models: first pass by a `claude-sonnet-5-6` subagent of account D (the text below); then
claude-fable-5-2 re-ran verify.py and the checker in docs/review-d (both exit 0).

Model note: the account D brief names Claude Fable (`claude-fable-5-2`), but the agent that did
this review was told by its own system prompt that it is `claude-sonnet-5-6`. That id is recorded
here. It differs from the author's model (account A, Claude Opus).

Commit reviewed: 72e5187ead204ca091b300c2d2e7262bb5c8db93.

**Verdict.**

| Item | Verdict |
|---|---|
| R(C4,C4,K4,K4) >= 90 (the K_89 colouring) | holds |
| Better than every earlier bound found (88, Boza; 87, XSR) | holds, as far as the searches below go |
| "two brute-force checkers outside the repo" | not enough: not in the repo, not re-checked |

**Re-run.**
- `verify.py`: exit 0, about 0.1 s. Controls: 4 good accepted (exit 0), 12 bad rejected (exit 1).
- `pytest problems/ramsey_c4c4k4k4`: 22 passed.
- `search.py rerun`: exit 0, result byte-identical to result.json (52 s CPU, 3 min wall on a
  loaded machine).
- `review-prep` refuses the shared working tree (other reviewers' changes), so it was run in a
  fresh clone at the commit above. No receipt (status is `partial`).
- `make check` (Lean build, other problems) was not run.

**Own checker:** `docs/review-d/ramsey_c4c4k4k4_check.py [PATH] [--paper]`. From the definition:
every 4-subset of the 89 vertices, its three 4-cycles in colours 0, 1 and its six edges for a
colour-2 or colour-3 K4. 0 forbidden copies. `--paper` also recomputes the structural numbers
below. The same brute force accepts Boza's K87 (CSV from Zenodo 23959832).

**Near-misses** (all rejected by verify.py): edge (0,5) to colour 0 (creates a C4); edge (65,79)
to colour 2 (creates a K4); '-' off the diagonal; colour 7; last row one character short;
lower_bound 91; n = 90 with 89 rows; a duplicated row; vertex 0 cloned to make 90. Note that the
colouring is not edge-critical: some single recolourings, e.g. (0,43) to 0 or (0,19) to 3, give
another valid colouring.

**Statement check.** STATEMENT.md, verify.py and the bound agree (subgraph C4, colour order,
R >= n + 1). Problems with the text, none affecting the bound:
- The claim ends "Not reviewed" and cites checkers outside the repo.
- "Outcome" above still says the bound beats "the published 87"; it should name Boza's 88.
- STATEMENT.md "Verdict" still says K_88 would be new; since Boza it takes K_89.
- Proposed claim: "R(C4, C4, K4, K4) >= 90, new as far as searched on 2026-12-22. Best earlier
  lower bound found: 88 (L. Boza, unrefereed Zenodo preprint doi:10.5281/zenodo.23961944,
  4 Nov 2026, which also gives the upper bound 173); before that 87 (Xu, Shao, Radziszowski
  2009; DS1 rev. 18 lists 87 <= R <= 177). Explicit 4-colouring of K_89 with no C4 in colours
  0, 1 and no K4 in colours 2, 3, found by simulated annealing from the Paley(17) blow-up and
  checked exactly by verify.py and docs/review-d/ramsey_c4c4k4k4_check.py."

**Submitted paper's section on this result.** Confirmed by computation: colour classes
283/278/1647/1708; colour refinement separates all 89 vertices; the block map and F1, F2, F3;
F4's counts 67, 61, 62, 65 and the maximum 37; 381 changed pairs (312 + 63); the K5 and K6
lemma (72 = 12 pentagon + 60 bull, none on K6); Paley(17) facts; all six rows of the table of
exceptional pairs and the K4 proof that uses it; 190/185 cross pairs; 59 single recolourings
create a K4, each through an added vertex; 515 and 67 copies when all 312 are recoloured; the
three recolourings of edge (0,1) are rejected; Boza's 16 recoloured edges, two added vertices
and the maximum 21; DS1 rev. 18 entries; XSR's K86 construction and Boza's description of it;
the upper-bound formula (173 at r = 73, 120 at r = 49); the gsa.c description and the rerun.

Mismatches to fix in the paper:
1. F4 says 67 of "80 pairs to vertices outside B'_0". There are 83 vertices outside B'_0 (70
   regular). The 80 are the vertices among 0..84 outside B_0. The same for 86, 87, 88.
2. The table of previous bounds leaves XSR's upper bound blank. XSR 2009 states
   87 <= R <= 179 (abstract and Theorem 5(6)).
3. "The second colouring of the previous subsection" (end of the verification subsection): no
   second colouring is described there. Not checkable.
4. The text relies on `expand/sec_ramsey_checks.py` and ancillary files
   (`c4c4k4k4/colouring_K89.txt`, a standalone checker) that are not in this repository; they
   were not checked. The section header pins commit 051deaf7, refs.bib pins efb611de
   (result.json is the same in both).
5. Wording: "the pairs in colours 0 and 1 ... are there to destroy triangles" holds for the
   needed ones only; 253 of the 312 can be reverted (checked one at a time, and also together
   greedily in index order, which keeps 59).

**Prior art, 2026-12-22.**
- DS1 rev. 18 (24 Apr 2026, PDF read): 87 <= R <= 177, [XSR1], [BoRa].
- XSR, Ars Combin. 90 (PDF from combinatorialpress.com, read): 87 <= R <= 179.
- Boza, Zenodo 23961944 and 23959832 (PDF and data read): 88 <= R <= 173, one version only.
- OpenAlex, works citing XSR (8 results): only Boza's preprint improves the lower bound.
- Zenodo API: `"C4,C4,K4,K4"` (0 hits), `description:"C4" AND description:"Ramsey"`, recent
  `title:Ramsey`; nothing at 89 or above. Record 25526813 (today) is R(C4,C4,C4,K4) >= 36, a
  different number.
- DataCite: `"R(C4,C4,K4,K4)"` (4 hits, all Boza), `titles.title:(Ramsey AND C4)`,
  descriptions with Ramsey, C4, K4; nothing further.
- arXiv API (`ti:Ramsey AND abs:quadrilateral`, and all: Ramsey, C4, K4) and alphaXiv search:
  nothing on this number.
- Web search (two engines, `R(C4,C4,K4,K4) lower bound`): only DS1, XSR, Boza-Radziszowski, Boza.
- leapsinbounds.org and zerothesis.com front pages: no entry for it. OEIS "Ramsey C4 K4": none.

**Not verified.** The two outside checkers; the history of the search chain before init89c.txt;
the dead-end figures (n = 90, tabu, Z_17 runs, C4,K4,K4); the paper's ancillary files; anything
not indexed by the searches above (Google Scholar was not used; MathSciNet/zbMATH not searched).
