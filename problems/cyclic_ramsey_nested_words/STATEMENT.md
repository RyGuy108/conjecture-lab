# Circular words with few nested pairs, against R_cyc(NM_2k, K_l) = kl

- **Field:** math (Ramsey theory, cyclically ordered graphs)
- **Source:** Conjecture 4.36 of N. Bašić, I. Damnjanović, D. Stevanović, I. Stošić, arXiv:2604.16188
  (Apr 2026). It was refuted by G. Kucheriya, J. Petr, J. Yan, arXiv:2611.08375 (Nov 2026), Theorem 4.1.
- **Added:** 2026-12-24

**Read this first.** The conjecture was already refuted before this work: for every fixed l >= 3,
Theorem 4.1 of arXiv:2611.08375 gives arbitrarily large k with R_cyc(NM_2k, K_l) > kl. That theorem names no
k. What this folder adds is explicit small cases and explicit families.

## Statement

The points 0, 1, ..., n-1 stand on a circle in this order, and K_n is the complete graph on them.

- A *cyclic NM_2k* is a set of k chords {x_i, y_i} with 2k different ends such that, reading the circle once
  around from x_1, the ends come in the order x_1, x_2, ..., x_k, y_k, ..., y_2, y_1.
- K_l is any set of l points with all pairs between them.
- R_cyc(NM_2k, K_l) is the least N such that every red/blue colouring of the edges of K_N has a red cyclic
  NM_2k or a blue K_l. Here k >= 1 and l >= 2. If a colouring of K_n has neither, then
  R_cyc(NM_2k, K_l) >= n + 1.
- A *circular word* w of length n gives each point a letter. It colours {i, j} red iff w(i) = w(j). With r
  letters there is no blue K_{r+1}. M(w) is the largest k for which there is a red cyclic NM_2k. So
  R_cyc(NM_2k, K_l) >= n + 1 for k = M(w) + 1 and l = r + 1.

Conjecture 4.36 says R_cyc(NM_2k, K_l) = kl for all k >= 1 and l >= 2. A colouring of K_n with n >= kl and
neither structure is a counterexample at (k, l).

**Question:** for which explicit k and l does R_cyc(NM_2k, K_l) > kl hold, and how small can they be?

There is no Lean statement.

## Literature check

- **Searches (2026-12-24, by agents of account B; the exact queries are in `novelty.toml`).** alphaXiv (papers since
  2026-11-01, and topic searches); Zenodo's own search in a real browser; DataCite titles; GitHub code and
  repository search; the Leaps in Bounds table; House of Graphs (text "Ramsey"; it stores no colourings);
  hexagonmath.org; lists of papers citing arXiv:2005.12603 and arXiv:1901.07502. Found: the sources below, and
  no colouring or word with an explicit k where R_cyc(NM_2k, K_l) > kl.
  The titles in the math.CO listings of November and December 2026 were searched by keyword, not all read.
  **Could not be read:** Google Scholar and zbMATH (human checks, left alone), the OEIS search page (refused).
  MathSciNet was not tried. Nothing is known about these places.
- **Sources (read on 2026-12-24 as text from arXiv through a reading tool, unless noted).**
  - G. Kucheriya, J. Petr, J. Yan, "New results on cyclic and ordered Ramsey numbers", arXiv:2611.08375 (6 Nov
    2026). Section 4 in full, Table 1, concluding remarks.
  - N. Bašić, I. Damnjanović, D. Stevanović, I. Stošić, "Some results on small ordered and cyclic Ramsey
    numbers", arXiv:2604.16188 (2026). Conjecture 4.36, Table 28.
  - E. Csóka, Z. L. Blázsik, Z. Király, D. Lenger, arXiv:2005.12603; journal version JCTB 157 (2022) 123-143,
    doi:10.1016/j.jctb.2022.05.012 (seen through a page summary only). Theorem 3, Remark 4.
  - C. Müllner, A. Ryzhikov, arXiv:1901.07502 (2019). Theorem 13.
  - W. Mulzer, P. Valtr, arXiv:2003.13291. Two colours only.
  - I. Damnjanović and others, arXiv:2611.26896 and arXiv:2607.06817 (2026). Nothing on NM_2k against K_l.
  - D. Stephen, Zenodo doi:10.5281/zenodo.24954490 (record description). l = 3 only.
  - T. B. Hughes, Zenodo 25324743 (Dec 2026): a linear binary word of 36 letters, not circular.
  - Cited by others and not opened: papers of G. Mészáros on separated matchings (2011), Lyngsø and Pedersen
    (1999), Kynčl, Pach and Tóth. They are cited as being about two colours.
- **What is known.**
  - Conjecture 4.36 is false for every fixed l >= 3 and arbitrarily large k: R_cyc(NM_2k, K_l) >=
    (l - 1 + sqrt(l - 1) + o(1))k (arXiv:2611.08375, Theorem 4.1). The paper names no k and says of the true values
    "we do not have a good guess". Its construction with the smallest parameter (s = 2), computed on 2026-12-24
    for l = 3 to 12, has 4,096 to 22,528 points and stays below kl. With s = 3, k is at least 21,523,361.
  - Together with blow-ups of circular words (arXiv:2005.12603, Remark 4) the theorem gives R_cyc(NM_2k, K_l) > kl for
    **all** large k, for every l >= 3. This is Corollary 8 of PROOF.md. It is a consequence of their theorem.
  - Words over more than two letters are in arXiv:1901.07502: Theorem 13 has r letters and n/k close to r + 1 = l
    from below.
  - R_cyc(NM_2k, K_l) >= kl for all k and l is elementary (../cyclic_ramsey_nested_matching/RESULT.md).
  - In small cells the value is kl: Table 28 of arXiv:2604.16188, Stephen's record for l = 3 and k <= 10, and
    ../cyclic_ramsey_nested_matching.
- **Verdict:** the conjecture is settled (false). Open, as far as we found: the smallest k for each l, and the true
  values. This folder adds explicit k. No earlier source with an explicit k was found, with the gaps listed above.

## Target screen

- **Why this target:** the refutation in print is asymptotic. An explicit small case can be checked by anyone in
  seconds, and it shows where the equality stops at the latest.
- **Best known and the gap:** false for large unnamed k (Theorem 4.1); true in all small cells that have been computed
  (kl <= 30). In between nothing explicit was found.
- **What would count:** a colouring of K_n with n >= kl, no red cyclic NM_2k and no blue K_l, for a named (k, l). More:
  a family with a proof. Not reached here: the smallest k for any l.
- **First attack:** circular words, so that the blue graph has no K_l for free, with long runs of equal letters
  in a periodic pattern; compute M(w) exactly by dynamic programming and search over the run lengths.

## Plan

`search.py` builds the words. `verify.py` checks each one from the definition by a different method, with
integers only. PROOF.md proves the bound on M(w) for the families. `verify_lowgroup.py` does the one finite check in
that proof that is not done by hand.
