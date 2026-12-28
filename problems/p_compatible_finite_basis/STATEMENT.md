# Finite bases for P-compatible identities

- **Field:** universal algebra (equational logic)
- **Source:** J. Płonka, "P-compatible identities and their applications to classical algebras", Math. Slovaca 40 (1990) 21-30, http://dml.cz/dmlcz/130378, last lines, p. 29:
  "Problem. Does there exist a variety K of a finite type such that K is finitely based but for some partition P of F, K_P is not finitely based."
- **Added:** 2026-12-27
- **Other AI projects on this source:** none of the 27 repositories of prior-repos.toml names it (1,043,130 files, 2026-12-27; 15,470 files above 256 kB were not read).

## Statement

A type is a set F of operation symbols, each with an arity >= 0; here F is finite. P is a partition of F. An identity s = t is P-compatible if it is x = x for a variable x, or if neither s nor t is a variable and the outermost symbols of s and t lie in the same block of P. For a variety K of type F, K_P is the variety of the same type defined by all P-compatible identities that hold in K. A variety is finitely based if it can be defined by finitely many identities.

If P has one block, the P-compatible identities are called normal (the source says non-trivializing). If all blocks have one element, they are called externally compatible, and the source writes K_Ex.

**Target.** Decide whether there are a finite type, a finitely based variety K and a partition P for which K_P is not finitely based; and find the pairs of type and partition for which this happens.

For verify.py: a word over {f, g} stands for a term in one variable with the unary operations f and g, first letter outermost. The variety K of the record is defined by the five pairs of words under "identities". The nine pairs under "consequences" are the identities I_0, ..., I_8 of PROOF.md. "Other than itself" is meant up to the name of the variable and the order of the two sides.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - `conjecture-lab new` and `conjecture-lab prior` in the 27 repositories of prior-repos.toml: the source, "P-compatible", "externally compatible", "nonfinitely based", "finitely based", "Plonka". No work on it. (The second run read 1,043,606 files.)
  - GitHub code search: `"P-compatible identities"`, `"externally compatible" identities variety`, `Plonka "finitely based"`, `"P-compatible" "finitely based"`: nothing on the subject except a bibliography file. GitHub repository search: `P-compatible identities`, `externally compatible identities`, `Plonka variety identities`, `finitely based variety`, `finite basis problem universal algebra`, `normal identities variety`: nothing on the subject.
  - OpenAlex: the 16 works that cite the source, by title; the 30 works for `"P-compatible identities" OR "externally compatible identities" OR "P-compatible varieties"`, by title; 7 works for these words together with "finitely based", "finite basis" or "equational base", by title. No title announces an answer.
  - alphaXiv, one search with the words of the problem: papers on finite bases of semirings, and arXiv:2612.22149 (14 December 2026) on a sister question, whether taking only the regular identities keeps a finite basis. Two web search engines, with the words of the problem and with "Zenodo 2026": the source, Penner and Wismath, nothing else on it.
  - Again on 2026-12-28, the day this folder was added: `conjecture-lab prior` with "P-compatible", "externally compatible", "nonfinitely based" and "Plonka" (1,049,411 files, two repositories in an older copy); the same GitHub searches; OpenAlex for works since 2024 (seven wordings, 5 hits, none on the subject); alphaXiv; two web searches. hexagonmath.org: OpenAlex restricted to it (seven wordings, the first 200 of 219 titles read) and its own list for MSC 08B05 (11 works). Its works on finite bases, for example 2612.01838 (Park's conjecture), are about other questions. Nothing on this problem.
  - Not searched: Google Scholar, MathSciNet, zbMATH. Zenodo was searched only through web search.
- **Sources:**
  - The source, read in full on 2026-12-27 (text of the scan).
  - P. Penner, S. L. Wismath, "Equational bases for P-compatible identities", Demonstratio Math. 43 (2010) 511-518, doi:10.1515/dema-2010-0304, read in full on 2026-12-27.
  - W. Chromik, "Externally compatible identities of algebras", Demonstratio Math. 23 (1990) 345-355, read on 2026-12-27 in an earlier search: sufficient conditions only. Through the answers of a page reader and not word for word: K. Mruczek-Nasieniewska's book in Polish of 2013 (section 3.5: Płonka's theorem on bases, no counterexample) and Chajda, Cheng, Wismath, Czech. Math. J. 58 (2008) (nothing on the question).
  - **Not read:** K. Hałkowska's papers of 1989 to 1999, for example "Equational theories of varieties defined by P-compatible identities" (1995); I. Chajda, K. Denecke, S. L. Wismath, "A characterization of P-compatible varieties", Algebra Colloq. 14 (2007) 191-206; Płonka's later papers; I. I. Mel'nik, "Nilpotent shifts of varieties", Mat. Zametki 14 (1973), on normal identities. Any of these may have an answer. They have to be read before anything here is called new.
- **What is known:** K_P is finitely based if K is and K has suitable unary terms (Corollaries 1 to 4 of the source; Penner and Wismath, Corollary 1, for types without constants and with a term equal to x for each block). Penner and Wismath do not mention the problem. Both examples of this folder are outside their Theorem 1 and Corollary 1 (p. 515): these need for each block A of P a term t_A(x) with outermost symbol in A such that t_A(x) = x holds in K, and here no term other than x is equal to x (PROOF.md, end of section 3 and section 4).
- **Verdict:** open in the source; no solution found in the places above. This folder adds a written proof of the answer and of the exact condition on the type and the partition.

## Target screen

- **Why this target:** the general question behind some thirty papers on normal and externally compatible identities, posed in plain words, with no answer found.
- **Best known and the gap:** sufficient conditions on K only; no example in either direction for a K without such terms.
- **What would count:** one example, or a proof that there is none; the full condition on the type and the partition; an example generated by a finite algebra.
- **First attack:** unary symbols. Identities are then pairs of words, and K_P forgets the derivations that pass through a word with a first letter in another block. So one looks for a finite system of rules where infinitely many pairs of words are joined only through words that begin with the other letter.

## Plan

search.py writes the five identities and nine of their consequences. verify.py computes the classes of words from scratch and checks that none of the nine follows from anything shorter. check_lemmas.py tests every lemma of PROOF.md on small cases from the definitions. The general statements are the written proof.
