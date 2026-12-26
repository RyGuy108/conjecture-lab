# Changes since the version of 21 December 2026

Two results changed, both of 24 December and both checked by a second AI model: R(C4,C4,K4,K4) >= 97
(was 90) and t_3(4) = 91 exactly (was <= 91). The main correction is the source of the five Turán bounds. Section, table and theorem
numbers are those of the version of 23 December, except where the first section below says otherwise. Entry ids are
those of the fix list of 22 December 2026.

## The two results of 24 December (25 December 2026)

- **R(C4,C4,K4,K4) >= 97** (abstract, Tables 1 to 3 and 6, Theorem 3.1, Sections 3 and 7): was 90, from a colouring of K_89. Now a
  colouring of K_96, with a new Section 3.4 that describes it and proves why it has no K_4 in colours 2 and 3 (Proposition 3.3). The
  colouring of K_89 stays, as an earlier one, and its file is now controls/verify/good/n89.json.
- **t_3(4) = 91** (abstract, Tables 1, 2 and 6, Theorem 4.1, Sections 4 and 7): was 36 <= t_3(4) <= 91. New: the lower bound, by a complete list of
  142,879 classes of families, and that the assignment on K_{7,91} is unique. Section 4 describes the list and what the script checks.
- **Credit for t_3(4) <= 91** (abstract, Sections 1 and 4): was presented as a result of ours with no earlier source. Now says that Theorem 4.2 with
  Lemma 4.3 of Allagan et al. gives it in one step.
- The abstract and Sections 2.6, 3, 4 and 7 say that a second AI model has checked the two new results with its own programs. Section 4 describes that
  check of t_3(4) = 91.
- Sections 2.4 and 7 (26 December 2026): two sentences said that only one script checks t_3(4) >= 91, with no second one in the repository. They now
  say, as Sections 2.6 and 4 do, that a second AI model repeated the enumeration with separate programs, run by hand.
- Section 3.4 credits Xu, Xie, Exoo and Radziszowski (2004) with adding a vertex to each of several blocks, and says that bounds up to 92 also
  come out of Boza's method with a SAT solver.
- Sections 3.10 and 7: "Attempts at n = 90 failed", the open question about K_90, the open question whether t_3(4) = 91, and the suggestion to search with blocks
  of six vertices are replaced, since the new results answer them.
- Sections 1 and 2: two results now rest on a proof that something does not exist, not one. The lower bound on t_3(4) has one checker in the
  repository, not two, and the paper says so.
- The cited commit is now one that holds these results, and the control counts are those of that commit (19 good, 89 bad).
- The numbers that were typed by hand because "the problem has no claim file" now come from the claim files, and the check fails when a paper and the
  records differ.

- "Use of AI and computational resources" (26 December 2026) says that the author reviewed the paper.

## Turán numbers (Section 5)

- **A-01** (abstract, Table 1, Section 1, Theorem 5.1, Definition 5.2, Theorem 5.3, Section 7): said T(16,7,4) <= 107
  improves the known 108 and gave the doubled quadruple system without a source. Now says that all five bounds
  follow, by deleting points, from Lemma 4.2 of V. Linek, "The spectrum of equitable, 4-chromatic Steiner quadruple
  systems" (J. Combin. Des. 15 (2007)). The definition and the case ε ≡ 0 of Theorem 5.3 are credited to that paper.
  What we add is the condition for other ε, a different proof, and the searched families; the one for n = 16 is now
  called a second witness.
- **A-05** (abstract, Table 1, Sections 1 and 5): said "first explicit upper bounds" and "none found" for n = 17 to 20.
  Now gives 146, 192, 247 and 312, obtained by restricting a graph in Sidorenko's 2021 paper, and says the 108 at
  n = 16 is such a restriction too.
- **A-03** (abstract, Table 1, Sections 1 and 5): T(16,7,4) <= 108 was credited to Sidorenko's 2021 paper. It is already
  in his 1995 survey, Construction 9, p. 195, which we read on 23 December 2026. That construction gives 150, 200, 260
  and 328 for n = 17 to 20 by our count, weaker than 146, 192, 247 and 312.
- **A-32** (Sections 1 and 5): the failure of Turán's conjecture for r = 4 is now dated to 1981 (k = 13), as reported in
  the 1995 survey, p. 186. We have not opened the 1981 paper.
- **A-14** (Sections 2.5 and 5): "Sidorenko's upper bounds" for n <= 15 now reads "the upper bounds in Sidorenko's
  table"; the bound for T(15,7,4) is credited to the La Jolla tables.
- **A-30** (Section 5): "and independently Schönheim" now reads "as well as Schönheim".
- **A-31** (Section 5): the lower bounds 77 and 103 now say "as noted in" Perkinson's preprint.
- **A-33** (Section 5): said 18 near misses and five families. Now 21 near misses and nine families (four of them for
  k = 6, not used here), as at the commit now cited.
- Section 5, Verification: the claim that the block counts were confirmed for every deleted set of size up to 7 is now
  size up to 4, which is what the scripts in the repository do.

## Title, date and claims of novelty

- The statement on tools is now "Use of AI and computational resources". It says that AI agents wrote and ran the code,
  searched the literature, and drafted and corrected the text, under the author's direction, and that no independent novelty review has passed yet. "Arranged independent novelty checks" is
  removed.
- The two other papers of the project are cited with the titles of their corrected versions.
- Title: "New bounds for ..." is now "Bounds for ...". The date line adds "corrected 23 December 2026".
- "Improved", "new", "first" and "previously" are removed as claims. Section 1 says once that no earlier source was
  found, with the dates of the searches and what was not searched or not opened.
- **A-02** (Sections 1 and 4): the history of t_3(4) gave only 122. Now also gives 125 (Eaton, see Tuza; Chia and Chia)
  and 123 (Gazit).
- **A-11** (Sections 2.6 and 4): said every problem was searched in the same places, last on 19 December. Now says what
  was searched between 17 and 22 December, that the queries differ, and that the searches had missed Linek's lemma.
  Cites T. Correia's preprint.
- Section 2.6: said no result had been reviewed. Now describes the review of 22 December 2026 by a second AI agent and
  says that no result has the repository's signed receipt.

## Data and checks

- **A-04, A-12** (Sections 2.4, 2.5, 3 to 7, Data availability): said that checkers and witnesses were in ancillary
  files. Those files were never public. The paper now points to files in the repository, and the counts and
  times of the ancillary checkers are gone.
- Cited commit: was efb611de; the new one is printed under Data availability. Control counts: were 12 good and 53 bad, now 14 good and 56 bad.
- **A-15** (Table 2, Sections 2.1, 2.3 and 6.5): times not recorded in the repository (143, 9.9, 5.3 and 93 seconds)
  are replaced by the recorded ones (120, 5.7, 4.4 and 79 seconds). Check times were measured again on 23 December
  2026. "Labelled support pattern" is defined. The text says which scripts are not archived.
- Sections 2.3, 6.5 and 7: said no formally verified checker had been run. Now says that cake_lpr accepts a second,
  stored proof of the same formula, and that CI repeats this check weekly and when a stored proof changes.
- Section 6.5: said verify_unsat.py rejects a wrong byte count. It rejects a byte count that is not an integer. The
  text now says that it rebuilds the formula and does not check a proof.
- Sections 2 to 6 now say which scripts CI runs and which were run by hand.

## R(C4,C4,K4,K4) (Section 3)

- Theorem 3.1: now says that the upper bound 173 is Boza's.
- **A-16** (F4): said "to vertices outside B'_0" for the 80 pairs. Now "to the vertices of {0,...,84} outside B_0".
- **A-17** (Table 3): the upper bound 179 of Xu, Shao and Radziszowski was missing. Added.
- **A-18** (Section 3.8): a sentence about a "second colouring" that was never described now names the control file.
- **A-19** (F1): said Lemma 3.2(3) requires exactly one such pair. It requires at least one.
- **A-20** (F2): said "five-vertex blocks" for the 17 original blocks. Corrected, and the extra vertex is named.
- **A-21** (Section 3.6): said the 312 pairs are there to destroy triangles. Now: 59 are; the other 253 can be returned
  to their product colour at once, which leaves a good colouring at distance 128 from the product.
- **A-22, A-23** (Sections 3.1 and 3.7): section of the survey and "up to six redraws" corrected.
- **A-24** (Section 3.7, Table 2): 40 CPU seconds is now marked as the original run and 86 seconds as the rerun.

## Choice number (Section 4)

- **A-25**: title said "third" threshold; the word is removed.
- **A-26**: t_2(3) = 13 was credited to Hoffman, Johnson and Wantland. Now to Füredi and to Shende and Tesman.
- **A-27**: the sources of t_5(2) = 2 and t_4(3) = 7 are given; they are not in the preprint of Allagan et al.
- **A-28**: three pointers into that preprint corrected, also in Table 6.
- **A-29** (Lemma 4.2): the missing step about two stars centred on the same side is added.
- Theorem 4.1: now says that the value 5 for n <= 1450 rests on a theorem of an unrefereed preprint whose proof we did
  not check.
- Section 4, Verification: now says that verify.py accepts any record with at most 91 large-side lists.
- Section 4, How it was found: "proves" is now "finds" for the integer program. The next values 96, 96, 96 and 97 are
  marked as the solver's; the minimum 91 does not depend on it. The search times "about 2 seconds" and "about ten
  minutes" are replaced by "in seconds" and by the recorded rerun, which was stopped after 19 minutes.

## Ordered Ramsey numbers (Section 6)

- **A-13**: the clause count now says that one clause has length 1.
- **A-34**: said Brosch et al. determine the values for four-vertex ordered graphs. Now: they give matching bounds, and
  the values were known earlier.
- **A-35**: the notation for the maps that define the two graphs can no longer be read as cycles.
- **A-36**: one sentence on earlier uses of SAT solvers for small ordered Ramsey numbers.
- Section 6.7: said the colour swap is "the only obvious symmetry" for G_6. Now states the computed symmetries at
  n = 26, checked by a stored script, and mentions the longer runs of 21 December.

## Introduction and bibliography

- **A-06, A-07, A-08** (Section 1): what Kudriashov and Lidický et al. do is stated more exactly, and Kudriashov's
  sentences are in quotation marks.
- **A-09, A-10** (Section 1): the 3-graph of Lidický and Pfender is named; "only exact values" is now "only nontrivial
  exact values".
- **A-37, A-38, A-39**: arXiv numbers and DOIs are printed, one wrong note is removed, and out-of-date entries are
  corrected. The two companion papers are cited.
- Fonts: the PDF now uses scalable fonts (lmodern).

## Not changed

- **A-39**, two items: the year of Turán's Calgary paper (1969 or 1970) and the last page of his 1941 paper (452 or
  453). The sources disagree, and we have not seen the originals.
- **A-11**, last item: the literature searches are to be repeated on the day of the next submission.
- **A-15**, one item: the scripts of the symmetric integer programs are not archived. The paper says so. (The count
  568,965,183 was repeated by a new program, which is stored.)
