# Sibuya's 1988 ratio conjecture for Stirling numbers of the second kind

- **Field:** combinatorics (Stirling numbers, log-concavity)
- **Source:** M. Sibuya, "Log-concavity of Stirling numbers and unimodality of Stirling distributions", Ann. Inst. Statist. Math. 40 (1988) 693-714,
  doi:10.1007/BF00049427, p. 699, (3.5).
- **Added:** 2026-12-26

## Statement

S(n, m) is the number of partitions of an n-element set into m non-empty blocks.

**Target.** For every n >= 3 the sequence

    (m-1)^2/(n-m+1) * S(n, m)/S(n, m-1),    m = 2, 3, ..., n,

is strictly decreasing. Written without fractions: (m-1)^2 (n-m) S(n,m)^2 > m^2 (n-m+1) S(n,m-1) S(n,m+1) for all 2 <= m <= n-1.

Sibuya writes: "Numerically, it is suggested that the sequence" (3.4), a companion for the first kind, "is strictly decreasing [...] and that" (3.5) "is strictly decreasing."
He does not use the word conjecture. The source was read as extracted text, where the square in (3.5) is damaged ("{m~)2"). It is read as (m-1)^2: with m^2 the statement would be weaker than
his own Theorem 3.1, and A. Pluzhnik's repository (below) reads it the same way. There is no Lean statement.
Ryan's browser agent read the scanned page on 2026-12-26 and reports the factor as (m-1)^2 (not checked again here).

## Literature check

- **Searches** (all 2026-12-26):
  - Works citing the source: all 37 in OpenAlex and the list in Semantic Scholar, with the citing sentences where that index has them. By title and citing sentence none treats (3.5). Read in full: Gy (2026), below. Not
    opened: most of the others.
  - Works citing Gy's paper (OpenAlex): one, on coefficients of q-analogues (abstract read).
  - GitHub code search: "Sibuya" Stirling "second kind" "3.5"; "Log-concavity of Stirling numbers and unimodality"; stirlingSecond Sibuya; "(m-1)^2" Stirling "strictly decreasing" second kind;
    Sibuya conjecture Stirling lean; formal-conjectures for Sibuya. Only A. Pluzhnik's repository deals with it. GitHub issues and pull requests "Sibuya Stirling": nothing on it.
  - Zenodo, newest first: Sibuya AND Stirling (none), "Sibuya's 1988 conjecture" (one: Pluzhnik), "Stirling numbers" with ratio, unimodal, concavity or inequality (10 titles). DataCite: titles with Stirling and
    Sibuya, second kind or concavity (the 40 newest of 224), descriptions with Sibuya and Stirling (one). Nothing on (3.5).
  - arXiv API: Sibuya AND Stirling (one), "Stirling numbers of the second kind" with concavity (20). alphaXiv discover_papers on the exact statement, newest first (13): nothing on (3.5).
  - OEIS: "sibuya stirling" (no match); A008277 page searched for Sibuya, concavity, Canfield. zbMATH: "Sibuya Stirling" (first page). MathOverflow: "sibuya stirling" (one, unrelated).
    zerothesis.com front page: 97 challenges, none on Stirling numbers. Web search on the title and the statement: the source and papers citing it.
  - By Ryan's browser agent in his own browser, 2026-12-26 (its report, not checked again here): all 47 works citing the source in Google Scholar, screened; the records in MathSciNet and zbMATH; Pluzhnik's repository; Gy's Integers paper. Nothing that settles (3.5). It read p. 699 of the scanned original:
    the factor in (3.5) is (m-1)^2, as used here.
  - Not searched: the full arXiv listing of the last twelve months, and the trackers of machine-found results (the two addresses tried for ai-math-results do not exist; the others were not opened).
- **Sources:**
  - Sibuya (1988), the paper itself (extracted text from ism.ac.jp), opened 2026-12-26. Theorem 3.1 proves (3.2): (m-1)(n-m) S(n,m)^2 > (m+1)(n-m+1) S(n,m-1) S(n,m+1).
  - R. Gy, "On certain products of three Stirling numbers", Integers 26 (2026) A108, doi:10.5281/zenodo.22082106, opened 2026-12-26, read in full. Conjecture 2.1 (triple products); its case (2.4) is the
    inequality (5) of PROOF.md. He shows that (2.4) implies Sibuya's (3.2). He does not mention (3.5).
  - R. Gy, "Bijective proofs of inequalities between triple products of Stirling numbers", preprint of 25 Sep 2026, doi:10.5281/zenodo.22960306, opened 2026-12-26, read in full (the bijection was not checked here).
    Corollary 1.1 proves Conjecture 2.1. Read again on 2026-12-26 for (3.5) only: it names neither Sibuya nor (3.5), and what it says of rows is their log-concavity. Not refereed as far as we know.
  - GitHub EvanDashRust/Conjecture-Killers, `notes/gy-stirling-proof.md`, read 2026-12-26: another proof of Gy's inequality, by ratios of prefix sums. Lemma 1 of PROOF.md is its special case.
  - A. Pluzhnik, GitHub AndreiPLK/newton-excess (last commit 7 Sep 2026) and andreiplk.github.io/works/sibuya, opened 2026-12-26: a proof of the companion (3.4) for the first kind (not checked here, not refereed). On (3.5): "It has been
    left alone just as long. It is true for every row we have checked. That one is next." His account was looked through on GitHub on 2026-12-26: nothing later on it.
  - E. R. Canfield, C. Pomerance, "On the problem of uniqueness for the maximum Stirling number(s) of the second kind", Integers 2 (2002) A1, author's copy opened 2026-12-26: (2) says S(n,k)^2 >= (1+3/k) S(n,k-1) S(n,k+1).
    That gives (3.5) for each fixed m >= 5 and large n (m = 5 from n = 47, m = 6 from n = 30, m = 7 from n = 28), and nothing for m = 2, 3, 4 or for n close to m. That these cases follow was noted before in Pluzhnik's repository.
  - arXiv:2610.29893v2 (Dong, Liu, Mao, Nov 2026), the parts on Whitney numbers of the second kind read: only the points-lines-planes case, which is n-m = 2 here, with a smaller constant.
  - Not read: E. H. Lieb, J. Combin. Theory 5 (1968) 203-206 (its result is (3.5) with m in place of (m-1)^2, by Sibuya, p. 699); E. Neuman, Zastos. Mat. 18 (1985) 645-656.
- **What is known:** (3.2), a slightly weaker inequality, since 1988; (3.5) for m >= 5 and large n from Canfield and Pomerance. No proof or counterexample for (3.5) in general was found in the places listed.
- **Verdict:** suggested by numerical evidence in 1988, and named as still unproved in September 2026. This problem adds a written proof for all n, reviewed for correctness by account D on another model (RESULT.md, Review) and not yet read by a person. It is not claimed as new: the
  search is incomplete, and most of the work is in Gy's inequality.

## Target screen

- **Why this target:** a precise 38-year-old statement on classical numbers, small enough for a page; the companion statement for the first kind was settled in September 2026.
- **Best known and the gap:** (3.2) has the factor (m+1)/(m-1) where (3.5) has m^2/(m-1)^2. The two differ by m^2/(m^2-1) only, and the left and right sides of (3.5) for m = n-1 differ by a factor 1 + O(1/n), so there is little room.
- **What would count:** a proof for all n, or a counterexample. A larger checked range alone would not be worth much.
- **First attack:** Gy's (2.4) has a spare term 2 S(n,m) S(n,m-1). Turn it into a lower bound for S(n,m-1)/S(n,m) and prove that bound by induction on n-m.

## Plan

PROOF.md for the written proof, check_lemmas.py to test each formula in it on Stirling numbers counted from set partitions, search.py and verify.py (two different ways to compute the numbers) for n <= 300 and the finite cases left over in the proof.
