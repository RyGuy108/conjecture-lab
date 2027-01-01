# Result: Locating-dominating density of hexagonal strips

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Reproduction, not new.** The exact densities below, that is Conjecture 9 of Gomes and Wakabayashi, were proved before by Y. Tsujimura (preprint v1.0, 7 December 2026, doi:10.5281/zenodo.24927841), and a second proof for k >= 13 is
by T. Bakhodirkhodzhaev (13 December 2026, doi:10.5281/zenodo.25166098, https://github.com/TimurAutomation/hexagonal-strip-locating-domination). This record gives an independent proof and independent checks of the same values. Neither text is refereed. Tsujimura's
could not be opened from here and is credited from Bakhodirkhodzhaev's description (STATEMENT.md).

Notation of STATEMENT.md; s = k + 4 for k = 1 (mod 3), s = k + 2 for k = 2 (mod 3).

1. **Lower bound for all k.** For every k not divisible by 3, every locating-dominating set of H_k has density at least 1/3 + 1/(3ks) (PROOF.md, Theorem C). The proof is by hand up to one finite statement about rows
   of any length (Lemma 12), which `verify_all_k.py` checks from a certificate of three automata with 53, 53 and 39 states.
2. **Upper bound for all k.** For every k not divisible by 3 there is an explicit periodic locating-dominating set of that density (Theorem B, by hand).
3. Together, and with the known value 1/3 for multiples of 3 (short proof at the end of PROOF.md, section 5), this is Conjecture 9 of Gomes and Wakabayashi. The proof was reviewed for correctness by account D on another model (Review below); the status stays `partial`, because there is no frozen statement.
4. **Single k, by another route.** For every k with 7 <= k <= 23 not divisible by 3 the lower bound was also found by a complete search over strips (Theorem A), which does not use the certificate. It is repeated in
   CI for k = 7, 8, 10, 11, 13, 14 (densities 26/77, 27/80, 47/140, 48/143, 74/221, 75/224) and for the known cases k = 1, 2, 4, 5. For k = 16, 17, 19, 20, 22, 23 it rests on two separately written programs run off CI.

How this stands to other work: items 1 to 4 are all covered by the two texts above (that Tsujimura's theorem includes k = 7, 8, 10, 11 is second-hand; Bakhodirkhodzhaev's covers k >= 13, for periodic and nonperiodic sets). The upper bound for all k has two more
earlier sources: Tsujimura's preprint of 11 November 2026 (doi:10.5281/zenodo.24136393), and Y. Saito's repository (GitHub, 9 December 2026, unrefereed), which also has the defect identity used for the lower bound. The values for k = 2 to 5 and for multiples of 3 are Gomes and
Wakabayashi's (the lower bound 1/3 rests on Honkala and Laihonen 2006, as they cite it); k = 1 is due to Bertrand, Charon, Hudry and Lobstein 2004, as they cite it. Every claim has novelty `none`.
From the descriptions the arguments differ: Tsujimura uses a window inequality with a potential and shrinks the width by six, Bakhodirkhodzhaev a joint graph of states with integer potentials, and this record averages over trapezoids. No comparison of the proofs in detail was made.

The trapezoids, the averaging and the certificate behind item 1 were found by another agent of this account, working at the same time on the lower bound only. The checking program and the text of the proof here were
written separately from its program and text. lower_b.cpp alone also finished for k = 25, 26, 28, 29, 31, 32 (`data/lower_runs.json`).

## Idea

**Lower bound.** Count defects of a set S: a vertex of S has 1 - (number of its private vertices) + (3 - degree) + (number of neighbours in S) defects, a vertex outside S has one if it has three neighbours in S. All are >= 0, and
2(3|S| - |V|) is their number. So density 1/3 + 1/(3ks) means 2/s defects per column on average.
For all k: take the trapezoid that has 2N - 1 sites in the first row (N = k + 2 or k + 1) and loses one site at each end from row to row. Every such trapezoid holds at least 2 defects, and the translates of it and of its
upside-down copy cover every vertex exactly s times, which gives 2/s defects per column. That a trapezoid holds 2 defects is shown row by row: the word of labels on the edges between two rows is read by a finite automaton whose output bounds the
defects above from below, and three automata, used in turn, suffice for all k.

For single k: a stretch of columns with fewer defects than 2/s per column, counted from its start at every point, must begin with floor(s/2) columns without defects. There are few fillings of such a window, and few ways to continue them
within the budget, so a complete search ends quickly. When it ends, the bound follows for all sets, periodic or not (PROOF.md, Lemmas 3 to 5, Theorem A).

**Upper bound.** The explicit sets are one defect-free pattern O of the plane, cut along diagonals and slipped by (1, 1) or (-1, -1) along the cut. O has two neighbouring empty diagonals, so the cut costs nothing. The cut zigzags between the two boundaries and costs 2 defects at each.

## How it was checked

- `uv run python problems/hex_strip_locating/verify_all_k.py` (under 1 s): Lemma 12, from `certificate.json`, by exploring all rows of all lengths together (about 7,300 situations). A changed output or transition is refused in the bad controls (raising
  one output by 1 is refused in 121 of 142 cases; the other 21 are not needed at their recorded strength or still hold, and an accepted certificate is a proof whatever its origin). The agent that found the certificate checked it with programs of its own, which were not read here.
- `uv run python problems/hex_strip_locating/verify.py` (about 3 s): for each recorded k, the recorded set is tested by the definition, its density is counted, and the lower bound search is
  run from scratch. Known-good controls include optimal sets for k = 7 and 8 found by a SAT solver in an earlier screening of this problem. Known-bad ones include sets that are locating-dominating and have the recorded density but are not optimal (k = 4, 5), so that only the lower bound search can refuse them.
- `uv run python problems/hex_strip_locating/second_checker.py` (under 1 s; in the tests): Lemma 12 again, by a program of another agent, without cutting defects off at 2; every inequality holds with slack 0. With `--exact 130` (4 min, off CI, 2026-12-24): the least number of
  defects of the trapezoid for each k <= 130 not divisible by 3, from exact automata computed row by row without the certificate: always 2, and less than 2 for a trapezoid one step narrower. These automata grow with the number of rows, so they prove nothing for all k.
- `uv run pytest problems/hex_strip_locating` (about 15 s): the trapezoid lemma (Lemma 13) for k = 1, 2, 4, 5, 7, 8 without the certificate, by listing all words with at most one defect above them, and that it fails for trapezoids one step narrower; at least 2 defects in
  every trapezoid of the explicit sets and the count of s covers per vertex, for k < 30; the sets of Theorem B and the places of their defects for all k <= 60; the label rules against all periodic sets with (k, period) = (1, 10), (2, 6), (3, 4), where they
  accept exactly the locating-dominating sets and give the defect identity; and the search does not confirm a rate 1% above the optimum for k = 1, 2, 4.
- `uv run python -m problems.hex_strip_locating.search --upto 200`: the sets of Theorem B tested by the definition for all k <= 200 not divisible by 3 (40 s).
- Off CI, single core, g++ with -O2 (exact versions below; this must be GCC, since lower_a.cpp includes `bits/stdc++.h`, which Apple clang does not have): `g++ -O2 -o lower_a lower_a.cpp && ./lower_a 23 25` and `g++ -O2 -o lower_b lower_b.cpp && ./lower_b 23 25`; arguments k and s. A run that ends prints CERTIFIED. Both ended for all 7 <= k <= 23 not divisible by 3
  (`data/lower_runs.json`), with the same least value for each k. That value is minus the largest shortfall 2j - s * (defects in j columns) over the stretches searched. The programs book some defects one or two columns apart, so it need not agree, but it does for every k; this is a cross-check, not a proof.
  Longest runs: lower_a 112 s and about 1 GB for k = 22; lower_b 11 s for k = 22, 270 s for k = 28, 25 min for k = 31.
  With s one smaller, that is a bound slightly above the optimum (k = 4, 5 in lower_a; k = 7 in lower_b), the programs report NOT CERTIFIED, as they should. For some k this refusal takes very long, because the search grows without end; lower_b with k = 8, s = 9 was stopped after 60 s.
- lower_a.cpp uses the same states as verify.py (both by the same author, in different languages). lower_b.cpp uses other states and another first list; it was written after lower_a.cpp by the same author. Two scouts of the same account had programs of their own, seen only as descriptions before these were written, that reported the same lower bounds for k <= 13 (one of them k = 14 too).

Versions: g++ 13.3.0; Python 3.13.18; no solver is used.

## What is weak

- PROOF.md has been reviewed by another model (Review below). For item 1 the steps to read first are Lemma 11 (every vertex is covered s times; the automorphism that turns the strip upside down) and Lemma 13 with the paragraphs before Lemma 12 (why the labels of the edges decide the defects of a row, and why the side sites may be left out of the count).
- Lemma 12 is a check by computer (Python; in CI), not by hand. There is no explanation of the three automata beyond the fact that they pass.
- Theorem B needs Lemmas 6 to 10; its weakest step is Lemma 10 at the two boundaries. The sets were tested by the definition for k <= 200.
- lower_a.cpp and lower_b.cpp share the author and Lemmas 3 to 5.
- Tsujimura's two preprints were not read (zenodo.org is blocked from here). Whoever can open them should check which k his theorem covers and correct this record if needed. The first literature searches of this record missed them; a GitHub repository search for "hexagonal strip" led to them.

## Review

### Review by account D, 2026-12-25 (a review of correctness, not of novelty)

Reviewer: account D on `claude-fable-5-2`; the authors are on Claude Opus models, so this is another model. A helper of the reviewer did the first pass and wrote the programs; it ran on `claude-sonnet-5-6` (started
without a named model, by the reviewer's oversight), a third model, different from the authors' too. The reviewer then read
PROOF.md in full, opened the source, and ran every check named below again; the helper's programs were run again and not
read line by line. Commit reviewed: f6b3eec1d2c4ba2cfac6385a4822ce0f098adba4.

**Verdict: no error found in the statement, PROOF.md, the check of the certificate or the recorded values.** The result is a
reproduction, as the claim says; no literature search was made in this review, and the attributions to Tsujimura,
Bakhodirkhodzhaev and Saito were not checked.

What was done.

- PROOF.md, sections 0 to 5, was reworked by hand twice (the helper, then the reviewer). Lemmas 0 to 13, Theorems A, B and C, the
  stronger form and the case of multiples of 3: no false step and no gap. Read only: the paragraph on lower_b.cpp in
  section 3, which says itself that its details are not written out and that the program is a cross-check.
- Gomes and Wakabayashi, arXiv:2608.01574v1, was opened: the definitions of N_r, of the density and of d*, Corollary 7,
  Theorem 8 and Conjecture 9 are as STATEMENT.md says. One slip of the source is now noted in STATEMENT.md and
  PROOF.md: its edge rule, read literally on [k] x Z, gives another graph.
- A program of the helper's, `docs/review-d/hex_strip_locating_helper_check.py` with `hex_strip_locating_helper_count.c`,
  written before any program of the folder was read (PROOF.md had been read; its column states are of the kind that
  section 3 describes for lower_b.cpp, whose code was not read). Run twice (helper and reviewer), last line `OK`:
  - d*(H_k) over all locating-dominating sets, as a least cycle mean on its own column states, equals the formula for
    k = 1, ..., 7 (62 s) and k = 8 (`--long`, 202 s); for k = 1, ..., 7 a periodic set shows that a slightly larger
    bound fails; the column program agrees with a search through all periodic sets for small k and periods.
  - The least number of defects of T(a), a odd, without the certificate, is 2 for k = 1, 2, 4, 5, 7; with one A fewer in
    each row it is below 2, and for even a it is 0 or 1 (k = 2, 4, 5, 7).
  - Lemma 12 (a) to (e) by its own search over rows of every length; raising one output of the certificate by 1 is
    refused in 121 of 142 cases, the number given above.
  - The lemmas on small cases and on random locating-dominating sets (40 statements in all, 0 failures); its self-test notices
    every wrong version (10 s).
- A lemma check, written by the helper, was added to the folder, `check_lemmas.py` (9 s, last line `OK`; its self-test notices all 9 wrong
  versions, 77 s), run by `test_problem.py`; `lemma_check` now names it. Not covered by it: the details of lower_b.cpp and
  the two statements of "Sharpness" that PROOF.md gives as known by program only.
- The folder's checks, run again: `verify.py` exit 0 and `verify_all_k.py` exit 0; controls 2 good and 16 bad for
  `verify.py`, 1 good and 12 bad for `verify_all_k.py`, as they must be; pytest 110 passed before the new test.
- By the helper only, not repeated by the reviewer: lower_a.cpp and lower_b.cpp, compiled with Apple clang and a local
  stand-in for `bits/stdc++.h`, end with CERTIFIED and the least values of `data/lower_runs.json` for
  k = 7, 8, 10, 11, 13, 14, 16, 17, 19, 20, 22, 23; near misses for `verify.py`, 12 of 12 rejected (among them two
  locating-dominating sets of a density above the least), and for `verify_all_k.py`, 9 of 10 rejected.

Corrections made in this review (none changes the result).

1. The claim said "confirmed for k <= 14 in CI and for k <= 23"; both hold for the k not divisible by 3 only.
2. STATEMENT.md and PROOF.md, section 0: the note on the source's edge rule.
3. PROOF.md, proof of Lemma 2: the sentence on the path between two vertices was unclear and is rewritten; the bound is
   the same.
4. Above, under "How it was checked": the two C++ programs need GCC.
5. The texts that said "not reviewed" (claim, claims.toml, PROOF.md, STATEMENT.md, the last lines of `verify_all_k.py`).

Left for the author: `verify_all_k.py` takes the last of two equal keys of a certificate (`verify.py` refuses such input);
this cannot make a false certificate pass, since the value read is the one checked.

Not checked: the exact computation of this review stops at k = 8, so for larger k the values rest on the lemmas, the
certificate and the folder's searches; lower_a.cpp, lower_b.cpp, `search.py` and `second_checker.py` were not read, and
`second_checker.py --exact 130`, `search.py --upto 200` and lower_b for k = 25 to 32 were not run; the statements under
Dead ends on longest runs without defects; both preprints of Tsujimura, the repositories of Bakhodirkhodzhaev and Saito
and the other sources were not opened; the literature search and novelty.toml.

### Before this review

On 2026-12-24 a second agent of the same model family, which had not written any of this, re-derived the lemmas and wrote its own checker for the certificate from the text of PROOF.md. This is not a review by another model. Its findings:

- No gap in the lower bound for all k (Lemmas 0 to 2, 11 to 13, Theorem C). Its checker accepts the certificate, and refuses the same 121 of 142 raised outputs. It also found the least number of defects of the trapezoid without the certificate for
  all k <= 131 not divisible by 3: always 2. Both programs are kept, tidied up, as `second_checker.py`.
- Lemma 8 was false as first written: the set A may have to be a translate of O or O' by a multiple of 2s, for example at (j, x) = (1, 8) for k = 1. The statement is corrected; the proof of Lemma 10 is not affected, since such translates are perfect and 2s is even.
- Theorem B, the sets and the places of their defects hold by its own program for all k <= 150, and Saito's sets, typed from his text, have the same density for these k.
- On random locating-dominating sets (k <= 14) Lemma 1, the covering count of Lemma 11 and the trapezoid lemma hold.
- It read Saito's repository in full from a clone (one commit, c50749a): the lower bound is left open there. Its other literature searches were few (alphaXiv, one web search, GitHub), and missed the earlier proofs of the lower bound named under Outcome, which a later search found.
- Not read by it as proved: the details for lower_b.cpp (PROOF.md, section 3), which is only a cross-check. Not rerun by it: lower_a and lower_b for k >= 19.

### Second reading by account D, 2026-12-27 (PROOF.md after a deleted remark)

Model: `claude-fable-5-2`, no helper. Since the commit reviewed before, f6b3eec1d2c4ba2cfac6385a4822ce0f098adba4, PROOF.md has changed in one place only: a remark on who had read the proof was deleted (`git diff f6b3eec1d2c4 80a991488363 -- problems/hex_strip_locating/PROOF.md`). No statement, formula or step of the proof changed, and no status or value. The comma that the deletion left before the full stop is gone too. Commit reviewed: 80a991488363bd3228aba5a35cf9f2f3c6a73ee3. `reviewed_commit`: the same.

## Dead ends

- Dropping the defect of a vertex with three neighbours in S (this gives a simpler inequality, 2(3|S| - |V|) >= the defects of the elements of S). That weaker count cannot give the conjecture: for k = 4 the
  stack of an optimal set for three rows and one for one row has 1/5 such defects per column, below 2/s = 1/4 (test_problem.py).
- Starting the search from all states that can follow one defect-free column (instead of floor(s/2) of them) also ends, but has 4.3 million states for k = 11 already.
- "Every defect-free run of columns is shorter than s" would be a simple route to the conjecture for all k. It is false: `data/run15_k10.json` holds a
  locating-dominating set of H_10 with 15 consecutive columns without defects, where s = 14 (tested by the definition in test_problem.py). So the reduction proposed in Saito's STATEMENTS.md ("any zero-defect run on H_k has horizontal span < s") fails at k = 10. For the other
  k <= 14 not divisible by 3 the longest run is shorter than s, and for k = 10 there is none of 16 columns (one constraint solver, no proof kept). So the mean distance of defects must be bounded, not each distance; the averaging over trapezoids does this.
