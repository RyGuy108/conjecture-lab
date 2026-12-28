# The largest Hall exponent of the line digraph of a strong tournament

- **Field:** matrices and graph theory
- **Source:** R. A. Brualdi, K. P. Kiernan, "Hall exponents of matrices, tournaments and their line digraphs", Czechoslovak Math. J. 61 (2011) 461-481, https://dml.cz/bitstream/handle/10338.dmlcz/141546/CzechMathJ_61-2011-2_13.pdf, doi:10.1007/s10587-011-0066-2, question 1 on p. 480:
  "1. In view of Theorems 4.6 and 4.7, does LD(T*_n) have the largest Hall exponent among all strongly connected tournaments of order n?"
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml.

## Statement

The Hall exponent of an n x n matrix A with entries 0 and 1 is the least k >= 1 for which the permanent of A^k is not 0. The line digraph LD(T) of a tournament T has the arcs of T as vertices and an arc from a to b if b starts where a ends. The Hall exponent of a digraph is that of its adjacency matrix. T*_n is the tournament on v_1, ..., v_n with v_i -> v_(i+1), and v_b -> v_a for b >= a + 2.

**Target.** Is the Hall exponent of LD(T) at most that of LD(T*_n) for every strongly connected tournament T of order n? The question of the source leaves out the words "line digraphs of" before "all strongly connected tournaments"; Theorems 4.6 and 4.7, to which it refers, are about line digraphs.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: the source: nothing; "Hall exponent": three files on other subjects.
  - OpenAlex: no work is listed as citing the source; 10 works have "Hall exponent" in title or abstract, six of them on matrices, from 1990 to 2011, none on this question; 27 works since 2008 on "Hall exponent" or "Hall matrix" were seen by title: only the source and one paper of 2009 are on the subject. A web search engine, GitHub code search: nothing.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources:**
  - The source, opened and read in full 2026-12-27.
  - Not read: K. P. Kiernan's thesis, University of Wisconsin, about 2010, which may say more.
- **What is known** (source): the Hall exponent of LD(T) is at most about 0.414 n (Theorem 4.6), and that of LD(T*_n) is at least 2 - n + (2n^2 - 2n - 7)^(1/2) (Theorem 4.7).
- **Verdict:** open in the source; no answer found in the places above. This folder adds a written proof that the answer is yes.

## Target screen

- **Why this target:** a precise question of two known authors at the end of a paper that no listed work cites.
- **Best known and the gap:** upper and lower bounds that agree in the leading term, not exactly.
- **What would count:** a proof for all n, or a tournament with a larger exponent.
- **First attack:** Hall's theorem turns the exponent into inequalities for the sets reached after j steps; find the smallest such sets.

## Plan

A written proof for all n >= 8, with exact values. verify.py computes the exponents of all tournaments with 3 to 7 vertices and of T*_n for n up to 20 from the definition; check_lemmas.py tests the steps of the proof on examples.
