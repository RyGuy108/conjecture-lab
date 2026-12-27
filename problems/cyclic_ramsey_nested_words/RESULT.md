# Result: Circular words with few nested pairs, against R_cyc(NM_2k, K_l) = kl

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Conjecture 4.36 of arXiv:2604.16188, R_cyc(NM_2k, K_l) = kl, was already refuted for every fixed l >= 3 and
arbitrarily large k that are not named (Kucheriya, Petr, Yan, arXiv:2611.08375, Theorem 4.1). Here are explicit
cases, each a word of a few hundred letters that anyone can check in seconds:

| k | l | kl | lower bound here | word |
| --- | --- | --- | --- | --- |
| 18 | 10 | 180 | 181 | Theorem 1 |
| 30 | 7 | 210 | 211 | pattern, PROOF.md Section 4 |
| 42 | 8 | 336 | 337 | Theorem 9 |
| 31 | 9 | 279 | 281 | Theorem 9 |
| 35 | 9 | 315 | 321 | pattern |
| 40 | 11 | 440 | 451 | pattern |

`result.json` has five more words, which PROOF.md uses. They are not claimed separately.

**Theorem 1 (PROOF.md, a proof by hand).** R_cyc(NM_{2(l+8)}, K_l) >= l^2 + 9l - 9 for every l >= 5. With k = l + 8
this is kl + l - 9, so it is above kl exactly from l = 10 on.

PROOF.md also has two more families (Theorem 9, which rests on a finite check by `verify_lowgroup.py`) and a
blow-up lemma. With the published theorem above, the lemma gives a value above kl for all large k, for every l >= 3; that is a
consequence of the published theorem and is not claimed as ours.

**What this does not show.** Upper bounds, the smallest k for any l, or anything explicit for l <= 6.

## How it was checked

- `uv run python problems/cyclic_ramsey_nested_words/verify.py` (a few seconds): from the definition, with
  integers only. It counts the letters (no blue K_l) and finds the largest red nested matching by an interval recursion for
  every starting point.
- `test_problem.py` compares that recursion with the literal definition on random words, recomputes each recorded
  word by a second method (common subsequences), and compares Theorem 1 and Theorem 9 with exact maxima for small r.
- `verify_lowgroup.py`: the finite check in Theorem 9.
- Controls: a smaller k, a smaller l, a longer word, one letter changed, empty records and others are rejected.
- Off-CI, 2026-12-24: a second helper of account B worked from the statements alone, recomputed the words with its own code and
  went through the proof line by line; a third session recomputed all eleven words with separate code.

What a reviewer should look at first: Lemma 2 of PROOF.md (the case distinction), then the claim inside Theorem 9 that the
finite check covers all r >= 4.

## Review

### Review by account D, 2026-12-24

Model: `claude-fable-5-2`, for all of it (no helper). Author: account B (Claude Opus; PROOF.md names `claude-opus-5-6`), so this is
a review by a different model for correctness. It is not a novelty review: no prior-art search was repeated, no source was opened,
and nothing here is called new.

Commit reviewed: 15338140f6c4ad66b87aa6d20d6d37139d30932d (main; PROOF.md, the verify scripts and the data are unchanged since).
No receipt: the status stays `partial`.

| Part | Verdict | How |
|---|---|---|
| Section 0 and the set-up of Section 1 ((2), (3), "counting in a run", the bounds for one level q) | holds | read; recomputed |
| Lemma 2 (g_0 + g_1 + g_2 <= 6), read first as asked | holds | read; recomputed |
| Lemma 3 | holds | read; recomputed |
| Theorem 1 (M(w) <= r + 8, so R_cyc(NM_{2(l+8)}, K_l) >= l^2 + 9l - 9 for l >= 5) | holds | read; recomputed for r = 4..12 |
| Lemma 4 (blow-up) | holds | read; recomputed on random colourings |
| Corollaries 5 and 6 | hold | read |
| Corollary 7, with every number of its table | holds | read; the seven k_0 recomputed by hand |
| Corollary 8 | holds given Theorem 4.1 of arXiv:2611.08375, which was not opened | read |
| Theorem 9: the reduction in PROOF.md | holds | read; recomputed for r up to 9, 9, 8 |
| Theorem 9: verify_lowgroup.py (the finite check, with its argument for all r) | no error found | code and docstring read |
| the 11 words of result.json, and the six bounds named in the claim | hold | recomputed from the definition |
| Section 4, the pattern of period 3r + 2 | stated as computed only; not checked beyond the five words that come from it | |

**Lemma 2, line by line.** The set-up gives r + 1 >= q_1 >= ... >= q_m >= 0, one pair of runs for each level, and (3). For one
level: 2 g_0 <= c(a), and g_q <= min(c(a), c(a - q)) for 1 <= q <= r, which is 4 for the types {0, -1}, 2 for {0, 1} and for
{1, -1}, and 1 otherwise (r + 1 >= 5 keeps 0, 1, -1, 2, -2 apart where the proof needs it). If g_1 = 0 the sum is at most 3 + 2.
Case A (g_1 >= 3): the runs of level 1 have types 0 and -1, and run X^1 + j has type j. The run of level 0 is one of them: j = 0
gives 2 g_0 + g_1 <= 7, j = r gives 2 g_0 + g_1 <= 4, j = 1 gives g_0 <= 1, and 2 <= j <= r - 1 gives g_0 = 0; so g_0 + g_1 <= 5 each
time. If g_2 = 2, the runs of level 2 have types 1 and -1 in this order (the other order needs r + 1 to divide 4), (3) puts X^2
at X^1 - b with 0 <= b <= r and -b = 1 mod r + 1, so b = r and Y^2 = Y^1, a run of 4 points with g_1 + g_2 >= 5 right ends.
Case B (g_1 <= 2): a sum of 7 needs (3, 2, 2); the run of level 0 then has type 0, one of the two runs of level 1 has type 0, it is
the same run because the r + 1 runs from X^1 to Y^1 have different types, and it would hold 8 ends. Correct.

**The rest, in short.** Lemma 3: the turned system is nested, its chords are the same pairs, and a level q becomes r + 1 - q.
Lemma 4: inner and outer chords lie in one bead each; a bead with a left and a right end of proper chords would make one of the
two inner or outer (all four cases checked); the bead multigraph is then bipartite with degrees at most t, and each of the t
matchings of König's theorem is a red nested system of the base colouring. Corollary 6: t delta >= l k_0 gives
R_l(k) >= (t + 1) k_0 l + 1. Corollary 7: 6299, 50143, 2206, 3631, 1761, 2369, 1756 and the two values 6076 and 3631 "from
Theorem 9" recomputed. Corollary 8: the N classes i + j = s are nested systems, so at most (k - 1) N red edges, and the limit
argument is right. Theorem 9: the values of a - jb for the heavy types are as printed and spread over D = 2, 4, 6; the lengths n
and the totals r + 8, 2r + 14, 3r + 20 follow. verify_lowgroup.py: the conditions it drops only loosen the problem, a chain of
order tests between consecutive placed levels is enough, all runs used lie less than one period apart (so counting on the line
is counting on the circle), |m| <= D // j + 1 would do where it uses twice D // j + 2, and comparing pairs (A, B) is right for
r > 2 B_max. families.json holds the lengths of PROOF.md.

**Lemmas recomputed from the definitions** (`docs/review-d/cyclic_ramsey_nested_words_fable_check.c`; it builds each word from its
definition, and for every cut of the circle fills a table over intervals; a level is read off the run indices, never from a
formula of the proof):

- `family J R` for J = 1 with r = 4..12, J = 2 with r = 4..9, J = 3 with r = 4..8 (20 words, up to 408 points): the length is the
  printed one; the largest red nested system is exactly r + 8, 2r + 14, 3r + 20; the largest one that uses only the levels 0..D is
  exactly 6, 11, 16 (Lemma 2 and the Claim), the same for the levels p - D..p (Lemma 3), and no single level between holds two chords.
- `blow`: 800 random colourings of K_n, 3 <= n <= 9, blown up by t = 1..4: M(blow-up) <= t M + 2 floor(t/2) in all 3,200 cases, with
  equality in 1,514.
- `word`: each of the 11 words of result.json has the recorded length, l - 1 letters and M(w) = k - 1 exactly, and n >= kl.
  So the six bounds of the claim hold: 181 > 180, 211 > 210, 337 > 336, 281 > 279, 321 > 315, 451 > 440.

Not reached by a small case and only read: the statement "for all r > 2 B_max" in verify_lowgroup.py, Corollaries 5 to 8.

**Re-run.** `verify.py`: exit 0; controls 3 good accepted, 28 bad rejected. `verify_lowgroup.py`: exit 0 (bounds 6, 11, 16);
controls 3 good accepted, 15 bad rejected. `uv run pytest -q problems/cyclic_ramsey_nested_words`: 20 passed.

**Defects.** None in the mathematics.

**Added on 2026-12-25 (account D, `claude-fable-5-2`).** The folder had `lemma_check = "pending"`, and under METHOD.md section 7 a
proof without a check from the definitions does not count as reviewed. I wrote `check_lemmas.py` in this folder (42 statements,
458,333 cases, 0 failures, about 5 s; `--self-test` plants five false statements, among them Lemma 2 with 5 in place of 6 and
Lemma 4 without the term 2 floor(t/2), and each is caught), and `test_problem.py` runs it. It shares no code with verify.py,
verify_lowgroup.py or search.py: the largest nested system is computed by a window recursion that is first compared with a literal
enumeration of all sequences (1). By number: **recomputed** Section 0; the construction, the set-up with (2) and (3), the bounds
for single q, Lemma 2, Lemma 3 and Theorem 1 for r = 4..12; Lemma 4 with the three parts of its proof; the colourings built in
Corollary 5; the arithmetic of Corollaries 5, 6, 7 and every entry of the table of Corollary 7; in Corollary 8 the value
R_2(k) = 2k, the N nested matchings and the upper bound on three exact values; Theorem 9 with its Claim for j = 2 (r = 4..8) and
j = 3 (r = 4..7); Section 4 with M(w) of all eleven words and the pattern for even r <= 16 and odd r <= 15. **Only read**: the
case analysis inside the proof of Lemma 2; the reduction "one run settles all r > B" in the proof of the Claim; Konig's and
Turan's theorems and the limit in Corollary 8. **Not opened**: Theorem 4.1 of arXiv:2611.08375. PROOF.md now has a Section 5 that
lists this, and its status line, the `claim` in status.toml and `theorem_1` in claims.toml no longer say "not reviewed" (the
freeze on claim texts ended on 2026-12-25). Those are the only changes to PROOF.md since the commit read; `reviewed_commit` is
edd335754c2d28ab43660798a51cbb8765411c69, the commit that holds them.

**Not checked.** arXiv:2611.08375 and every other source; the annealing search and how the words were found; the pattern of
Section 4 for r other than those of the recorded words; any search for smaller k.

### Second reading by account D, 2026-12-27 (PROOF.md after a deleted remark)

Model: `claude-fable-5-2`, no helper. Since the commit reviewed before, edd335754c2d28ab43660798a51cbb8765411c69, PROOF.md has changed in one place only: a remark on who had read the proof was deleted (`git diff edd335754c2d 80a991488363 -- problems/cyclic_ramsey_nested_words/PROOF.md`). No statement, formula or step of the proof changed, and no status or value. Commit reviewed: 80a991488363bd3228aba5a35cf9f2f3c6a73ee3. `reviewed_commit`: the same.

## Dead ends

- l = 5 and 6: no word with n >= kl was found. Closest kl/n: 1.012 for l = 5 and 1.009 for l = 6 (heuristic search).
- l = 10: no k below 18 was found (heuristic search, no evidence that none exists).
- The construction in arXiv:2611.08375 with its smallest parameter stays below kl for l = 3 to 12 (computed).
- Block products as in arXiv:1901.07502, Theorem 13, with up to four blocks stay far below kl at (18, 10).
